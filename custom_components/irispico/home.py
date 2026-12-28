"""Live HA areas for a single authorized display. No parallel room store."""
from datetime import datetime
import hashlib
import json
from zoneinfo import ZoneInfo

from homeassistant.components import websocket_api
from homeassistant.core import callback
import probatio

from . import display_rows, matrix, pairing as p, rooms, totals

_KEY = 'irispico.rooms'
_ZONE = ZoneInfo('Europe/Berlin')


def _digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def _profile(snapshot, did):
    display = next((d for d in snapshot['displays'] if d['id'] == did), None)
    if not display:
        raise p._forbidden()
    return matrix._pages(display['pages'])


def _layout(snapshot, did):
    rows = {r['id']: r for r in snapshot['entities']}
    groups = {}
    for eid in _profile(snapshot, did):
        row = rows[eid]
        aid = row.get('area_id')
        name = ' '.join(row.get('area', '').split())[:60].strip()
        if aid and name and name.isprintable():
            room = groups.setdefault(aid, {'id': 'area-' + _digest(aid)[:16],
                                           'name': name, 'members': []})
            room['members'].append(eid)
    return list(groups.values())


class Homes:
    def __init__(self, hass):
        self.hass = hass
        self.totals = totals.Totals(hass)

    def project(self, snap, device):
        did = device['entry_id']
        now = datetime.now(_ZONE)
        layout = _layout(snap, did)
        view = rooms.build(snap, device, layout, now.date().isoformat())
        opts = snap['iris'].get('meters', {}).get(did, {})
        self.totals.project(view, snap['entities'], opts, now, lambda a: 'area-' + _digest(a)[:16])
        row_revision = display_rows.project(view, snap['entities'])
        view['revision'] = _digest([view['revision'], row_revision, opts, [(r['id'], r['name']) for r in view['rooms']]])
        return view

    async def read(self, token, *, https=False):
        pair = self.hass.data[p._DATA]
        async with pair._operation():
            pair.reads.take(p.monotonic())
            device = await pair.authenticate(token, https=https)
            return self.project(matrix._snapshot(self.hass), device)

    def preview(self, did):
        snap = matrix._snapshot(self.hass)
        view = self.project(snap, {'id': 'preview', 'entry_id': did})
        return {'preview': view, 'revision': view['revision']}


class HomeView(p._View):
    device_api = True
    name = 'api:irispico:device:home'
    url = p._BASE + '/home'

    async def get(self, request):
        return await self._handle(request, 'GET')

    async def process(self, request, token):
        return await self.pairing.hass.data[_KEY].read(token)


@websocket_api.websocket_command({
    probatio.Required('type'): 'irispico/home',
    probatio.Required('entry_id'): str,
})
@websocket_api.require_admin
@websocket_api.async_response
async def _editor(hass, connection, msg):
    try:
        extra = set(msg) - {'id', 'type', 'entry_id'}
        if extra:
            raise p._invalid()
        result = hass.data[_KEY].preview(msg['entry_id'])
    except p._Failure as err:
        connection.send_error(msg['id'], err.code, str(err))
    except ValueError:
        connection.send_error(msg['id'], 'invalid_layout', 'Die HA-Bereiche konnten nicht angezeigt werden.')
    except Exception:
        connection.send_error(msg['id'], 'home_error', 'Raumübersicht nicht verfügbar.')
    else:
        connection.send_result(msg['id'], result)


@callback
def async_register_commands(hass):
    if _KEY in hass.data:
        return
    hass.data[_KEY] = Homes(hass)
    hass.http.register_view(HomeView(hass.data[p._DATA]))
    websocket_api.async_register_command(hass, _editor)
