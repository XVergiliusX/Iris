"""Optional, dedicated HTTPS listener for paired Iris clients."""

import asyncio
from ipaddress import IPv4Address, IPv4Network
import json
import logging
from pathlib import Path
import re
import ssl

from aiohttp import web
from homeassistant.const import EVENT_HOMEASSISTANT_STOP

from . import control, home, pairing as p, readonly

_KEY = 'irispico.reader_https'
_LOGGER = logging.getLogger(__name__)
_LAN = tuple(map(IPv4Network, ('10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16')))
_ROUTES = {'start': 'POST', 'poll': 'POST', 'home': 'GET', 'state': 'GET', 'commands': 'GET'}


def _settings(folder):
    try:
        raw = (folder / 'reader.json').read_text(encoding='utf-8')
    except FileNotFoundError:
        return None
    data = json.loads(raw, object_pairs_hook=p._json_object)
    if type(data) is not dict or set(data) != {'bind', 'port', 'host', 'clients'}:
        raise ValueError
    bind, port, host, clients = (data[k] for k in ('bind', 'port', 'host', 'clients'))
    if type(port) is not int or not 1024 <= port <= 65535:
        raise ValueError
    if not isinstance(host, str) or len(host) > 253 or not all(
        re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?', label)
        for label in host.split('.')
    ):
        raise ValueError
    if type(clients) is not list or not 1 <= len(clients) <= 32:
        raise ValueError
    for ip in [bind, *clients]:
        if not isinstance(ip, str) or not (ip == '127.0.0.1' or any(IPv4Address(ip) in net for net in _LAN)):
            raise ValueError
        if (ip == '127.0.0.1') != (bind == '127.0.0.1'):
            raise ValueError
    key = folder / 'server.key'
    if key.stat().st_mode & 0o077:
        raise ValueError
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    ctx.load_cert_chain(folder / 'chain.pem', key, password=lambda: b'')
    return bind, port, host + ':' + str(port), frozenset(clients), ctx


def _check_request(request, host, clients):
    transport = request.transport
    if transport is None or transport.get_extra_info('ssl_object') is None:
        raise p._forbidden()
    peer = transport.get_extra_info('peername')
    if not peer or peer[0] not in clients:
        raise p._forbidden()
    headers = request.headers
    if p._single(headers, 'Host') != host:
        raise p._forbidden()
    for name in headers:
        key = name.lower()
        if (key in p._PROXY_HEADERS or key.startswith('x-forwarded')
                or key in ('origin', 'authorization', 'cookie', 'content-encoding',
                           'transfer-encoding', 'expect', 'upgrade')):
            raise p._forbidden()
    if request.method == 'GET':
        if request.can_read_body or request.content_length not in (None, 0):
            raise p._invalid()
    elif 'X-Iris-Device-Token' in headers and request.raw_path not in {p._BASE + '/' + a for a in ('commands','room','scenes')}:
        raise p._invalid()


def application(hass, host, clients):
    """Use a separate router, without HA views, middleware or any proxying."""
    state = hass.data[p._DATA]

    async def dispatch(request, action):
        if request.raw_path != p._BASE + '/' + action:
            raise p._invalid()
        _check_request(request, host, clients)
        if state.http_active >= p._MAX_HTTP:
            raise p._busy()
        state.requests.take(p.monotonic())
        state.http_active += 1
        try:
            if action == 'start':
                await p._body(request, set())
                return await state.start(None, https=True)
            if action == 'poll':
                body = await p._body(request, {'device_code'})
                return await state.poll(body['device_code'], https=True)
            token = p._single(request.headers, 'X-Iris-Device-Token')
            mode = p._single(request.headers, 'X-Iris-Control')
            if action in ('room', 'scenes') and mode != control.MODE:
                raise p._forbidden()
            if action == 'room':
                fields = {'ticket','revision','room_id','value'}
                return await control.room(state, token, await p._body(
                    request, (fields, fields | {'include_outlets'}), command=True))
            if action == 'scenes':
                body = {'action':'get'}
                if request.method == 'POST':
                    body = await p._body(request, ({'action','ticket','revision','slot'},
                                                  {'action','run_id'}), command=True)
                return await state.scenes.dispatch(body, token=token)
            if action == 'commands':
                if request.method == 'POST':
                    if mode != control.MODE:
                        raise p._forbidden()
                    body = await p._body(request, {'ticket', 'entity_id', 'function', 'value'}, command=True)
                    return await control.execute(state, token, body)
                if mode == control.MODE:
                    return await control.describe(state, token)
            if action == 'home' and mode == control.MODE:
                async with state._operation():
                    state.reads.take(p.monotonic())
                    device = await state.authenticate(token, https=True)
                    snap = control.matrix._snapshot(hass)
                    view = hass.data[home._KEY].project(snap, device)
                    control.room_view(hass, device, snap, view)
                    return view
            if action == 'home':
                return await hass.data[home._KEY].read(token, https=True)
            if action in ('state', 'commands'):
                data = await state.read(token, True, https=True)
                return readonly.projection(data) if action == 'commands' else data
            raise p._forbidden()
        finally:
            state.http_active -= 1

    def endpoint(action):
        async def handler(request):
            try:
                return p._reply(await dispatch(request, action))
            except p._Failure as exc:
                return p._reply({'error': exc.code}, exc.status)
            except Exception:
                return p._reply({'error': 'server_error'}, 503)
        return handler

    app = web.Application(client_max_size=513)
    for action, method in _ROUTES.items():
        app.router.add_route(method, p._BASE + '/' + action, endpoint(action))
    app.router.add_route('POST', p._BASE + '/commands', endpoint('commands'))
    for verb, name in [('POST','room'), ('GET','scenes'), ('POST','scenes')]:
        app.router.add_route(verb, p._BASE + '/' + name, endpoint(name))
    return app


class _Listener:
    def __init__(self):
        self.lock = asyncio.Lock()
        self.entries = set()
        self.runner = None

    async def open(self, hass):
        settings = await hass.async_add_executor_job(_settings, Path(hass.config.path('irispico_https')))
        if settings is None:
            return
        bind, port, host, clients, ctx = settings
        app = application(hass, host, clients)
        runner = web.AppRunner(app, access_log=None, auto_decompress=False, keepalive_timeout=5,
                               max_line_size=1024, max_field_size=1024, shutdown_timeout=4)
        await runner.setup()
        try:
            await web.TCPSite(runner, bind, port, ssl_context=ctx).start()
        except BaseException:
            await runner.cleanup()
            raise
        self.runner = runner

    async def close(self, event=None):
        async with self.lock:
            if self.runner:
                await self.runner.cleanup()
                self.runner = None


async def attach(hass, entry_id):
    if _KEY not in hass.data:
        hass.data[_KEY] = _Listener()
        hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, hass.data[_KEY].close)
    listener = hass.data[_KEY]
    async with listener.lock:
        if not listener.entries:
            try:
                await listener.open(hass)
            except (OSError, ValueError, TypeError, RuntimeError):
                _LOGGER.error('Iris HTTPS inactive. Check reader.json, certificate, key permissions and bind address.')
        listener.entries.add(entry_id)


async def detach(hass, entry_id):
    listener = hass.data.get(_KEY)
    if listener:
        async with listener.lock:
            listener.entries.discard(entry_id)
            if not listener.entries and listener.runner:
                await listener.runner.cleanup()
                listener.runner = None
