"""IrisPico – lokale Gerätezuordnung mit einmaligem Gerätecode."""

import asyncio
from collections import deque
from contextlib import asynccontextmanager
from dataclasses import dataclass
import hashlib
import hmac
import json
import re
import secrets
from time import monotonic
from unicodedata import category, normalize

from aiohttp import web
import probatio

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.http import HomeAssistantView
from homeassistant.helpers.storage import Store

from . import catalog
from .const import DOMAIN

_DATA = 'irispico.pairing'
_STORAGE = 'irispico.readonly_devices'
_BASE = '/api/irispico/device'
_PORTS = frozenset((80, 8123))
_HOST = '127.0.0.1'
_ALPHABET = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
_USER = re.compile(r'[ABCDEFGHJKLMNPQRSTUVWXYZ23456789]{4}-[ABCDEFGHJKLMNPQRSTUVWXYZ23456789]{4}')
_TOKEN = re.compile(r'[A-Za-z0-9_-]{43}')
_PUBLIC_ID = re.compile(r'[0-9a-f]{32}')
_HASH = re.compile(r'[0-9a-f]{64}')
_TTL = 300
_INTERVAL = 3
_MAX_PENDING = 16
_MAX_DEVICES = 16
_MAX_BODY = 256
_MAX_HTTP = 12
_MAX_OPERATIONS = 16
_PROXY_HEADERS = frozenset((
    'forwarded', 'via', 'x-real-ip', 'x-original-url', 'x-rewrite-url',
    'x-original-host', 'x-original-proto', 'true-client-ip',
    'cf-connecting-ip', 'client-ip', 'proxy-connection', 'proxy-authorization',
))
_HEADERS = {
    'Cache-Control': 'no-store',
    'Pragma': 'no-cache',
    'X-Content-Type-Options': 'nosniff',
    'Referrer-Policy': 'no-referrer',
}


class _Failure(Exception):
    """Fehler mit ausschließlich fest vorgegebenen öffentlichen Texten."""

    def __init__(self, code, message, status=400):
        super().__init__(message)
        self.code = code
        self.status = status


def _invalid():
    return _Failure('invalid_request', 'Ungültige Anfragedaten.')


def _forbidden():
    return _Failure('access_denied', 'Zugriff verweigert.', 403)


def _busy():
    return _Failure('slow_down', 'Zu viele Anfragen. Bitte später erneut versuchen.', 429)


def _storage_error():
    return _Failure('storage_failed', 'Gerätezuordnung konnte nicht sicher gespeichert oder geladen werden.', 503)


def _digest(value):
    return hashlib.sha256(value.encode('ascii')).hexdigest()


def _credential_hash(value, https):
    # Keep local credentials compatible and require fresh pairing for HTTPS.
    return _digest('https:' + value if https else value)


def _label(value):
    if not isinstance(value, str) or not 1 <= len(value) <= 64:
        raise _invalid()
    value = normalize('NFC', value).strip()
    if not value or len(value) > 40 or any(category(c).startswith('C') or category(c) in ('Zl', 'Zp') for c in value):
        raise _invalid()
    return value


def _label_key(value):
    return normalize('NFKC', value).casefold()


def _entry_id(value):
    return isinstance(value, str) and 1 <= len(value) <= 128 and value.isascii() and value.isprintable() and value == value.strip()


def _json_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError
        result[key] = value
    return result


def _reply(data, status=200):
    return web.json_response(data, status=status, headers=_HEADERS)


class _Window:
    """Begrenztes gleitendes Zeitfenster im HA-Ereignisloop."""

    def __init__(self, limit, seconds):
        self.limit = limit
        self.seconds = seconds
        self.events = deque()

    def full(self, now):
        while self.events and self.events[0] <= now - self.seconds:
            self.events.popleft()
        return len(self.events) >= self.limit

    def take(self, now):
        if self.full(now):
            raise _busy()
        self.events.append(now)


@dataclass(slots=True)
class _Pending:
    device_hash: str
    user_hash: str
    expires: float
    next_poll: float
    interval: int = _INTERVAL
    entry_id: str | None = None
    label: str | None = None
    denied: bool = False


class _Pairing:
    """Eine Instanz je HA-Prozess. Alle Änderungen laufen im Ereignisloop."""

    def __init__(self, hass):
        self.hass = hass
        self.pending = []
        self.recent_codes = {}
        self.devices = None
        self.blocked = set()
        self.lock = asyncio.Lock()
        self.operations = 0
        self.http_active = 0
        self.starts = _Window(6, 60)
        self.polls = _Window(480, 60)
        self.tickets = {}
        self.writes = _Window(30, 60)
        self.reads = _Window(240, 60)
        self.requests = _Window(900, 60)
        self.misses = _Window(5, _TTL)
        self.admin_requests = _Window(120, 60)
        self.cleanup_handle = None

    def _store(self):
        return Store(self.hass, 1, _STORAGE, private=True, atomic_writes=True)

    @asynccontextmanager
    async def _operation(self):
        if self.operations >= _MAX_OPERATIONS:
            raise _busy()
        self.operations += 1
        try:
            async with self.lock:
                self._prune(monotonic())
                yield
        finally:
            self.operations -= 1

    def _prune(self, now):
        self.pending[:] = [item for item in self.pending if item.expires > now]
        self.recent_codes = {key: end for key, end in self.recent_codes.items() if end > now}

    @callback
    def _cleanup(self):
        self.cleanup_handle = None
        self._prune(monotonic())
        self._schedule_cleanup()

    def _schedule_cleanup(self):
        if self.cleanup_handle is None and self.recent_codes:
            delay = max(0.01, min(self.recent_codes.values()) - monotonic())
            self.cleanup_handle = asyncio.get_running_loop().call_later(delay, self._cleanup)

    def _display(self, entry_id):
        if not _entry_id(entry_id):
            return False
        entry = self.hass.config_entries.async_get_entry(entry_id)
        return (entry is not None and entry.domain == DOMAIN
                and entry.entry_id == entry_id and entry.unique_id is not None
                and getattr(entry, 'disabled_by', None) is None)

    @staticmethod
    def _validate_store(data):
        if data is None:
            return {}
        if type(data) is not dict or set(data) != {'devices'} or type(data['devices']) is not list:
            raise _storage_error()
        devices = {}
        hashes = set()
        names = set()
        counts = {}
        for row in data['devices']:
            required = {'id', 'entry_id', 'label', 'token_hash'}
            if type(row) is not dict or set(row) != required:
                raise _storage_error()
            if not all(isinstance(row[k], str) for k in required):
                raise _storage_error()
            device_id = row['id']
            entry_id = row['entry_id']
            digest = row['token_hash']
            if (not _PUBLIC_ID.fullmatch(device_id) or not _HASH.fullmatch(digest)
                    or not _entry_id(entry_id) or _label(row['label']) != row['label']):
                raise _storage_error()
            name = (entry_id, _label_key(row['label']))
            counts[entry_id] = counts.get(entry_id, 0) + 1
            if (device_id in devices or digest in hashes or name in names
                    or counts[entry_id] > _MAX_DEVICES):
                raise _storage_error()
            devices[device_id] = dict(row)
            hashes.add(digest)
            names.add(name)
        return devices

    async def _load(self):
        if self.devices is None:
            try:
                data = await self._store().async_load()
                self.devices = self._validate_store(data)
            except Exception:
                raise _storage_error() from None
        return self.devices

    async def _write(self, candidate):
        try:
            payload = {'devices': [dict(row) for row in candidate.values()]}
            await self._store().async_save(payload)
            # Auch Speicherimplementierungen erkennen, die Schreibfehler intern behandeln.
            loaded = await self._store().async_load()
            if loaded is None or self._validate_store(loaded) != candidate:
                return False
            return True
        except Exception:
            return False

    async def _commit(self, candidate):
        # Die Sperre bleibt auch bei einem abgebrochenen HTTP-Aufruf bis zum
        # Abschluss des atomaren Schreibvorgangs und der Rückleseprüfung erhalten.
        task = asyncio.create_task(self._write(candidate))
        cancelled = False
        while not task.done():
            try:
                await asyncio.shield(task)
            except asyncio.CancelledError:
                cancelled = True
        ok = not task.cancelled() and task.result()
        self.devices = candidate if ok else None
        if cancelled or task.cancelled():
            raise asyncio.CancelledError
        if not ok:
            raise _storage_error()

    def _available(self, entry_id, label, skip=None):
        rows = [r for r in self.devices.values() if r['entry_id'] == entry_id]
        reservations = [item for item in self.pending if item is not skip
                        and not item.denied and item.entry_id == entry_id]
        if len(rows) + len(reservations) >= _MAX_DEVICES:
            raise _Failure('device_limit', 'Für dieses Display sind bereits 16 Geräteplätze belegt.')
        key = _label_key(label)
        if (any(_label_key(r['label']) == key for r in rows)
                or any(_label_key(item.label) == key for item in reservations)):
            raise _Failure('duplicate_label', 'Dieser Gerätename ist für das Display bereits vergeben.')

    async def start(self, port, *, https=False):
        if (port is not None if https else port not in _PORTS):
            raise _forbidden()
        async with self._operation():
            now = monotonic()
            self.starts.take(now)
            if len(self.pending) >= _MAX_PENDING:
                raise _busy()
            for _ in range(16):
                raw = ''.join(secrets.choice(_ALPHABET) for _ in range(8))
                user_code = raw[:4] + '-' + raw[4:]
                user_hash = _digest(user_code)
                if user_hash not in self.recent_codes:
                    break
            else:
                raise _busy()
            for _ in range(8):
                device_code = secrets.token_urlsafe(32)
                device_hash = _credential_hash(device_code, https)
                if not any(hmac.compare_digest(device_hash, item.device_hash) for item in self.pending):
                    break
            else:
                raise _busy()
            self.pending.append(_Pending(device_hash, user_hash, now + _TTL, now + _INTERVAL))
            self.recent_codes[user_hash] = now + _TTL
            self._schedule_cleanup()
            return {
                'user_code': user_code,
                'device_code': device_code,
                **({} if https else {'verification_uri': f'http://{_HOST}:{port}/iris-zuordnung?koppeln=1'}),
                'expires_in': _TTL,
                'interval': _INTERVAL,
            }

    def _find_user(self, value):
        now = monotonic()
        if self.misses.full(now):
            raise _busy()
        if isinstance(value, str) and len(value) == 9 and value.isascii():
            value = value.upper()
            if _USER.fullmatch(value):
                digest = _digest(value)
                for item in self.pending:
                    if hmac.compare_digest(item.user_hash, digest) and not item.denied and item.expires > now:
                        return item
        self.misses.take(now)
        raise _Failure('invalid_code', 'Benutzercode ungültig oder abgelaufen.')

    async def approve(self, user_code, entry_id, label):
        async with self._operation():
            self.admin_requests.take(monotonic())
            item = self._find_user(user_code)
            if item.entry_id is not None:
                raise _Failure('already_decided', 'Die Kopplung wurde bereits bestätigt.')
            label = _label(label)
            if not self._display(entry_id):
                raise _Failure('invalid_display', 'Display nicht verfügbar.')
            await self._load()
            now = monotonic()
            self._prune(now)
            if item.expires <= now:
                raise _Failure('invalid_code', 'Benutzercode ungültig oder abgelaufen.')
            if not self._display(entry_id):
                raise _Failure('invalid_display', 'Display nicht verfügbar.')
            self._available(entry_id, label)
            item.entry_id = entry_id
            item.label = label
            return {}

    async def deny(self, user_code):
        async with self._operation():
            self.admin_requests.take(monotonic())
            item = self._find_user(user_code)
            item.denied = True
            item.entry_id = None
            item.label = None
            return {}

    async def poll(self, device_code, *, https=False):
        if not isinstance(device_code, str) or not _TOKEN.fullmatch(device_code):
            raise _invalid()
        async with self._operation():
            now = monotonic()
            self.polls.take(now)
            digest = _credential_hash(device_code, https)
            item = next((x for x in self.pending if hmac.compare_digest(x.device_hash, digest)), None)
            if item is None:
                raise _Failure('expired_token', 'Gerätecode abgelaufen oder verbraucht.')
            if item.denied:
                self.pending.remove(item)
                raise _Failure('access_denied', 'Kopplung abgelehnt.')
            if now < item.next_poll:
                item.interval += 5
                item.next_poll = now + item.interval
                raise _busy()
            item.next_poll = now + item.interval
            if item.entry_id is None:
                raise _Failure('authorization_pending', 'Bestätigung steht noch aus.')
            await self._load()
            now = monotonic()
            self._prune(now)
            if item.expires <= now:
                raise _Failure('expired_token', 'Gerätecode abgelaufen oder verbraucht.')
            if not self._display(item.entry_id):
                self.pending.remove(item)
                raise _Failure('access_denied', 'Display nicht verfügbar.')
            self._available(item.entry_id, item.label, item)
            for _ in range(8):
                device_id = secrets.token_hex(16)
                token = secrets.token_urlsafe(32)
                token_hash = _credential_hash(token, https)
                if (device_id not in self.devices and device_id not in self.blocked
                        and not any(hmac.compare_digest(token_hash, r['token_hash']) for r in self.devices.values())):
                    break
            else:
                raise _busy()
            candidate = dict(self.devices)
            candidate[device_id] = {'id': device_id, 'entry_id': item.entry_id,
                                    'label': item.label, 'token_hash': token_hash}
            # Vor dem ersten Schreibversuch unwiderruflich verbrauchen.
            self.pending.remove(item)
            await self._commit(candidate)
            if not self._display(item.entry_id) or monotonic() >= item.expires:
                self.blocked.add(device_id)
                rollback = dict(candidate)
                del rollback[device_id]
                await self._commit(rollback)
                self.blocked.discard(device_id)
                if monotonic() >= item.expires:
                    raise _Failure('expired_token', 'Gerätecode abgelaufen oder verbraucht.')
                raise _Failure('access_denied', 'Display nicht verfügbar.')
            return {'access_token': token}

    async def list_devices(self):
        async with self._operation():
            self.admin_requests.take(monotonic())
            devices = await self._load()
            return {'devices': [{key: row[key] for key in ('id', 'entry_id', 'label')}
                                for row in devices.values()]}

    async def revoke(self, device_id):
        if not isinstance(device_id, str) or not _PUBLIC_ID.fullmatch(device_id):
            raise _invalid()
        async with self._operation():
            self.admin_requests.take(monotonic())
            devices = await self._load()
            if device_id not in devices:
                raise _Failure('unknown_device', 'Gerät nicht gefunden.')
            # Bei einem Speicherfehler bleibt der lokale Zugriff gesperrt.
            self.blocked.add(device_id)
            candidate = dict(devices)
            del candidate[device_id]
            await self._commit(candidate)
            self.tickets.pop(device_id, None)
            if hasattr(self, 'scenes'):
                self.scenes.cancel(device_id, 'revoked')
                self.scenes.runs.pop(device_id, None)
            self.blocked.discard(device_id)
            return {}

    async def authenticate(self, token, *, https=False):
        """Called only inside _operation, including for device commands."""
        if not isinstance(token, str) or not _TOKEN.fullmatch(token):
            raise _forbidden()
        devices = await self._load()
        digest = _credential_hash(token, https)
        row = next((r for r in devices.values() if hmac.compare_digest(r['token_hash'], digest)), None)
        if row is None or row['id'] in self.blocked or not self._display(row['entry_id']):
            raise _forbidden()
        return row

    async def read(self, token, whole, *, https=False):
        async with self._operation():
            self.reads.take(monotonic())
            row = await self.authenticate(token, https=https)
            try:
                result = catalog.build(self.hass, row['entry_id'])
                return result if whole else result['catalog']
            except Exception:
                raise _Failure('catalog_unavailable', 'Anzeigedaten nicht verfügbar.', 503) from None


def _single(headers, name, default=None):
    values = headers.getall(name, [])
    if len(values) > 1:
        raise _forbidden()
    return values[0] if values else default


def _local(request, path, method, *, device_post=False):
    if request.method != method or request.raw_path != path:
        raise _invalid()
    transport = request.transport
    if transport is None or request.scheme != 'http':
        raise _forbidden()
    peer = transport.get_extra_info('peername')
    local = transport.get_extra_info('sockname')
    if (not isinstance(peer, tuple) or len(peer) != 2 or peer[0] != _HOST
            or not isinstance(local, tuple) or len(local) != 2 or local[0] != _HOST
            or local[1] not in _PORTS or request.remote != _HOST):
        raise _forbidden()
    headers = request.headers
    for name in headers:
        key = name.lower()
        if key in _PROXY_HEADERS or key.startswith('x-forwarded-') or key == 'x-forwarded':
            raise _forbidden()
    host = f'{_HOST}:{local[1]}'
    if local[1] == 80 and _single(headers, 'Host') == _HOST:
        host = _HOST
    if _single(headers, 'Host') != host:
        raise _forbidden()
    origin = _single(headers, 'Origin')
    if origin is not None and origin != 'http://' + host:
        raise _forbidden()
    if any(name in headers for name in ('Authorization', 'Content-Encoding', 'Transfer-Encoding', 'Expect')):
        raise _forbidden()
    if method == 'GET':
        if request.can_read_body or request.content_length not in (None, 0):
            raise _invalid()
    elif not device_post and 'X-Iris-Device-Token' in headers:
        raise _invalid()
    return local[1]


async def _body(request, fields, *, command=False):
    content_type = _single(request.headers, 'Content-Type', '')
    if content_type.lower() != 'application/json':
        raise _Failure('invalid_request', 'JSON erforderlich.', 415)
    length = request.content_length
    if length is None or length < 2 or length > (512 if command else _MAX_BODY):
        raise _invalid()
    try:
        async with asyncio.timeout(3):
            raw = await request.content.readexactly(length)
        data = json.loads(raw.decode('utf-8'), object_pairs_hook=_json_object)
    except (ValueError, UnicodeError, TimeoutError, asyncio.IncompleteReadError, RecursionError):
        raise _invalid() from None
    shapes = fields if isinstance(fields, tuple) else (fields,)
    if type(data) is not dict or set(data) not in shapes or (not command and not all(type(v) is str for v in data.values())):
        raise _invalid()
    return data


class _View(HomeAssistantView):
    requires_auth = False
    cors_allowed = False
    device_api = False

    def __init__(self, pairing):
        self.pairing = pairing

    async def _handle(self, request, method):
        state = self.pairing
        try:
            port = _local(request, self.url, method, device_post=self.device_api)
            if state.http_active >= _MAX_HTTP:
                raise _busy()
            state.requests.take(monotonic())
            state.http_active += 1
            try:
                if self.device_api:
                    result = await self.process(request, _single(request.headers, 'X-Iris-Device-Token'))
                elif self.url == _BASE + '/start':
                    await _body(request, set())
                    result = await state.start(port)
                elif self.url == _BASE + '/poll':
                    body = await _body(request, {'device_code'})
                    result = await state.poll(body['device_code'])
                else:
                    token = _single(request.headers, 'X-Iris-Device-Token')
                    result = await state.read(token, self.url == _BASE + '/state')
                return _reply(result)
            finally:
                state.http_active -= 1
        except _Failure as err:
            if self.device_api:
                return _reply({'ok': False, 'error': err.code, 'message': str(err)}, err.status)
            return _reply({'error': err.code}, err.status)
        except Exception:
            if self.device_api:
                return _reply({'ok': False, 'error': 'server_error', 'message': 'Stand erneut abrufen.'}, 503)
            return _reply({'error': 'server_error'}, 503)


class _StartView(_View):
    url = _BASE + '/start'
    name = 'api:irispico:device:start'

    async def post(self, request):
        return await self._handle(request, 'POST')


class _PollView(_View):
    url = _BASE + '/poll'
    name = 'api:irispico:device:poll'

    async def post(self, request):
        return await self._handle(request, 'POST')


class _CatalogView(_View):
    url = _BASE + '/catalog'
    name = 'api:irispico:device:catalog'

    async def get(self, request):
        return await self._handle(request, 'GET')


class _StateView(_View):
    url = _BASE + '/state'
    name = 'api:irispico:device:state'

    async def get(self, request):
        return await self._handle(request, 'GET')


async def _admin(hass, connection, msg, action, fields):
    try:
        if set(msg) != {'id', 'type', *fields} or any(type(msg[k]) is not str for k in fields):
            raise _invalid()
        state = hass.data[_DATA]
        result = await getattr(state, action)(**{k: msg[k] for k in fields})
    except _Failure as err:
        connection.send_error(msg['id'], err.code, str(err))
        return
    except Exception:
        connection.send_error(msg['id'], 'pairing_failed', 'Gerätezuordnung konnte nicht verarbeitet werden.')
        return
    connection.send_result(msg['id'], result)


@websocket_api.websocket_command({
    probatio.Required('type'): 'irispico/pair/approve',
    probatio.Required('user_code'): str,
    probatio.Required('entry_id'): str,
    probatio.Required('label'): str,
})
@websocket_api.require_admin
@websocket_api.async_response
async def _approve(hass, connection, msg):
    await _admin(hass, connection, msg, 'approve', ('user_code', 'entry_id', 'label'))


@websocket_api.websocket_command({
    probatio.Required('type'): 'irispico/pair/deny',
    probatio.Required('user_code'): str,
})
@websocket_api.require_admin
@websocket_api.async_response
async def _deny(hass, connection, msg):
    await _admin(hass, connection, msg, 'deny', ('user_code',))


@websocket_api.websocket_command({
    probatio.Required('type'): 'irispico/pair/list',
})
@websocket_api.require_admin
@websocket_api.async_response
async def _list(hass, connection, msg):
    await _admin(hass, connection, msg, 'list_devices', ())


@websocket_api.websocket_command({
    probatio.Required('type'): 'irispico/pair/revoke',
    probatio.Required('device_id'): str,
})
@websocket_api.require_admin
@websocket_api.async_response
async def _revoke(hass, connection, msg):
    await _admin(hass, connection, msg, 'revoke', ('device_id',))


@callback
def async_register_commands(hass: HomeAssistant) -> None:
    """HTTP-Ansichten und vier Admin-Befehle einmal synchron registrieren."""
    if _DATA in hass.data:
        return
    state = _Pairing(hass)
    hass.data[_DATA] = state
    for view in (_StartView, _PollView, _CatalogView, _StateView):
        hass.http.register_view(view(state))
    for command in (_approve, _deny, _list, _revoke):
        websocket_api.async_register_command(hass, command)
