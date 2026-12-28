"""Explicit, revocable individual controls for paired HTTPS clients."""
import asyncio
from hashlib import sha256
import json
import re
import secrets

import probatio
from homeassistant.components import websocket_api
from homeassistant.helpers import entity_registry

from . import catalog, home, matrix, pairing as p, readonly

MODE = 'individual-v1'


def _identity(hass, eid):
    ent = entity_registry.async_get(hass).async_get(eid)
    if not ent or ent.platform != 'shelly' or ent.entity_category or not ent.device_id:
        return None
    if eid.startswith('switch.'):
        if not matrix.output(ent):
            return None
    elif not (eid.startswith('light.') and re.fullmatch(r'.+-(?:rgbcct|rgb|light|white):[0-9]+', ent.unique_id)):
        return None
    return sha256(repr((ent.id, ent.device_id, ent.unique_id)).encode()).hexdigest()


def _specs(row, visible):
    if row['id'].startswith('switch.'):
        return {'ein_aus': {'type': 'boolean'}}
    caps = row['light']
    specs = {'ein_aus': {'type': 'boolean'},
             'helligkeit': {'type': 'integer', 'min': 1, 'max': 100},
             'rgb': {'type': 'rgb', 'min': 0, 'max': 255, 'length': 3}}
    if 'weisslicht' in caps['functions']:
        specs['weisslicht'] = {'type': 'integer', 'min': caps['min_kelvin'], 'max': caps['max_kelvin']}
    return {f: specs[f] for f in caps['functions'] if f in visible}


def _scope(hass, device, snap=None):
    did = device['entry_id']
    entry = hass.config_entries.async_get_entry(did)
    snap = snap or matrix._snapshot(hass)
    assigned = matrix._pages(entry.options.get('pages', []))
    rights = entry.options.get('control', {}).get(device['id'], {})
    visible = snap['iris']['lights'].get(did, {})
    targets = {}
    for row in snap['entities']:
        eid = row['id']
        if eid not in assigned or not eid.startswith(('light.', 'switch.')):
            continue
        identity = _identity(hass, eid)
        if not identity:
            continue
        specs = _specs(row, visible.get(eid, {}).get('anzeigen', []))
        grant = rights.get(eid, {})
        allowed = [f for f in specs if grant.get('identity') == identity and f in grant['allow']]
        aid = row['area_id']
        switch = 'ein_aus' in allowed
        targets[eid] = dict(identity=identity, name=row['name'], area=row['area'], area_id=aid,
                            room=bool(switch and aid and grant.get('room') == aid),
                            scene=switch and grant.get('scene') is True,
                            specs=specs, allow=allowed, missing=row['missing'])
    context = [device['id'], targets, entry.options.get('areas', {}).get(device['id'], []),
               entry.options.get('scenes', {}).get(device['id'], {})]
    version = sha256(json.dumps(context, sort_keys=True).encode()).hexdigest()
    return entry, version, targets


def _save(hass, entry, devices, key, grants):
    control = {k: v for k, v in entry.options.get('control', {}).items() if k in devices and k != key}
    if grants:
        control[key] = grants
    areas = {k:v for k,v in entry.options.get('areas', {}).items() if k in devices and (k != key or grants)}
    hass.config_entries.async_update_entry(entry, options={**entry.options, 'control': control, 'areas': areas})
    if entry.options.get('control') != control:
        raise p._storage_error()


async def _manage(state, msg):
    async with state._operation():
        state.admin_requests.take(p.monotonic())
        key = msg['device_id']
        devices = await state._load()
        device = devices.get(key)
        if not device or not state._display(device['entry_id']):
            raise p._forbidden()
        hass = state.hass
        action = msg['action']
        if action == 'lock':
            state.tickets.pop(key, None)
            state.scenes.cancel(key)
            _save(hass, hass.config_entries.async_get_entry(device['entry_id']), devices, key, {})
            return {}
        entry, rev, targets = _scope(hass, device)
        areas = entry.options.get('areas', {})
        if action == 'area':
            aid = msg.get('area_id')
            if rev != msg.get('revision') or type(msg.get('enabled')) is not bool:
                raise p._Failure('conflict', 'Stand geändert. Bitte neu öffnen.', 409)
            if not aid or not any(r['area_id'] == aid for r in targets.values()):
                raise p._invalid()
            selected = set(areas.get(key, []))
            (selected.add if msg['enabled'] else selected.discard)(aid)
            updated = {**areas, key:sorted(selected)}
            hass.config_entries.async_update_entry(entry, options={**entry.options, 'areas':updated})
            if entry.options.get('areas') != updated:
                raise p._storage_error()
            state.tickets.pop(key, None)
            state.scenes.cancel(key)
            return {}
        if action == 'get':
            return {'revision': rev, 'areas':areas.get(key, []), 'targets': {eid: {k: v for k, v in row.items() if k != 'identity'}
                                                 for eid, row in targets.items()}}
        if action != 'save' or rev != msg.get('revision') or type(msg.get('grants')) is not dict:
            raise p._Failure('conflict', 'Stand geändert. Bitte neu öffnen.')
        grants = {}
        for field in ('rooms', 'scenes'):
            extra = msg.get(field, [])
            if type(extra) is not list or any(type(e) is not str or e not in msg['grants'] for e in extra):
                raise p._invalid()
        for eid, allow in msg['grants'].items():
            row = targets.get(eid)
            if (not row or row['missing'] or type(allow) is not list or not allow
                    or any(type(f) is not str or f not in row['specs'] for f in allow)
                    or len(set(allow)) != len(allow)):
                raise p._invalid()
            room = eid in msg.get('rooms', [])
            scene = eid in msg.get('scenes', [])
            if ((room or scene) and 'ein_aus' not in allow) or (room and not row['area_id']):
                raise p._invalid()
            grants[eid] = dict(identity=row['identity'], allow=allow, scene=scene,
                               room=row['area_id'] if room else None)
        state.tickets.pop(key, None)
        state.scenes.cancel(key)
        _save(hass, entry, devices, key, grants)
        return {}


@websocket_api.websocket_command({
    probatio.Required('type'): 'irispico/access',
    probatio.Required('device_id'): str,
    probatio.Required('action'): str,
    probatio.Optional('revision'): str,
    probatio.Optional('grants'): dict,
    probatio.Optional('rooms'): list,
    probatio.Optional('scenes'): list,
    probatio.Optional('area_id'): str,
    probatio.Optional('enabled'): bool,
})
@websocket_api.require_admin
@websocket_api.async_response
async def _access(hass, connection, msg):
    try:
        result = await _manage(hass.data[p._DATA], msg)
    except p._Failure as exc:
        connection.send_error(msg['id'], exc.code, str(exc))
    except Exception:
        connection.send_error(msg['id'], 'access_error', 'Schreibrechte konnten nicht verarbeitet werden.')
    else:
        connection.send_result(msg['id'], result)


def register(hass):
    websocket_api.async_register_command(hass, _access)


async def describe(state, token):
    async with state._operation():
        state.reads.take(p.monotonic())
        device = await state.authenticate(token, https=True)
        _, rev, targets = _scope(state.hass, device)
        data = catalog.build(state.hass, device['entry_id'])
        result = readonly.projection(data)
        result.update(control=MODE, outlets=[])
        for item in data['items']:
            if item['id'].startswith('switch.'):
                value = item['werte']['ein_aus']['wert']
                if value in ('AN', 'AUS'):
                    result['outlets'].append(dict(entity_id=item['id'], state={'ein_aus': value == 'AN'}, functions={}))
        key = device['id']
        state.tickets.pop(key, None)
        for obj in result['lights'] + result['outlets']:
            eid = obj['entity_id']
            row = targets.get(eid)
            current = state.hass.states.get(eid)
            if row and not row['missing'] and current and current.state in ('on', 'off'):
                obj['functions'] = {f: row['specs'][f] for f in row['allow']
                                    if f == 'ein_aus' or current.state == 'on'}
        if any(o['functions'] for o in result['lights'] + result['outlets']):
            result['ticket'] = secrets.token_urlsafe(24)
            state.tickets[key] = (result['ticket'], rev, p.monotonic() + 10)
        return result


def _params(spec, func, value):
    if func == 'ein_aus' and type(value) is bool:
        return ('turn_on' if value else 'turn_off'), {}
    if func == 'rgb' and type(value) is list and len(value) == 3 and all(
            type(n) is int and 0 <= n <= 255 for n in value):
        return 'turn_on', {'rgb_color': value}
    if func in ('weisslicht', 'helligkeit') and type(value) is int and spec['min'] <= value <= spec['max']:
        return 'turn_on', {'brightness_pct' if func == 'helligkeit' else 'color_temp_kelvin': value}
    raise p._invalid()


async def execute(state, token, body):
    async with state._operation():
        device = await state.authenticate(token, https=True)
        state.writes.take(p.monotonic())
        eid, func, value = body['entity_id'], body['function'], body['value']
        ticket = state.tickets.pop(device['id'], None)
        if not ticket or ticket[0] != body['ticket'] or p.monotonic() >= ticket[2]:
            raise p._Failure('expired', 'Bitte aktualisieren.', 409)
        hass = state.hass
        _, rev, targets = _scope(hass, device)
        row = targets.get(eid) if type(eid) is str else None
        if not row or rev != ticket[1] or row['missing'] or func not in row['allow']:
            raise p._forbidden()
        before = hass.states.get(eid)
        if not before or before.state not in ('on', 'off') or (func != 'ein_aus' and before.state != 'on'):
            raise p._forbidden()
        service, params = _params(row['specs'][func], func, value)
        state.scenes.interrupt({eid})
        confirmed = await apply(hass, eid, func, value, service, params)
        return dict(ok=True, confirmed=confirmed, entity_id=eid, function=func)


def _confirmed(hass, eid, func, value):
    after = hass.states.get(eid)
    if not after or after.state not in ('on', 'off'):
        return False
    if func == 'ein_aus':
        return (after.state == 'on') == value
    current = catalog._light(after, [func], after.last_updated, after.last_updated)
    return after.state == 'on' and current[func]['wert'] == value


async def apply(hass, eid, func, value, service, params):
    try:
        async with asyncio.timeout(3):
            await hass.services.async_call(eid.split('.')[0], service, {'entity_id': eid, **params}, blocking=True)
            # Some integrations report the resulting state shortly after service completion.
            for _ in range(10):
                if _confirmed(hass, eid, func, value):
                    return True
                await asyncio.sleep(.1)
            return _confirmed(hass, eid, func, value)
    except Exception:
        raise p._Failure('unconfirmed', 'Keine Bestätigung.', 503) from None


def room_view(hass, device, snap, view):
    entry, rev, targets = _scope(hass, device, snap)
    enabled = entry.options.get('areas', {}).get(device['id'], [])
    membership = {}
    for room in view['rooms']:
        counts = room['room_switch']
        ids = []
        for item in room['devices']:
            eid = item['entity_id']
            row = targets.get(eid)
            if not eid.startswith(('light.', 'switch.')):
                continue
            current = hass.states.get(eid)
            on = bool(current and current.state == 'on')
            member = bool(row and row['room'] and row['area_id'] in enabled
                          and room['id'] == 'area-' + home._digest(row['area_id'])[:16]
                          and not row['missing'] and current and current.state in ('on', 'off'))
            item['in_room'] = member
            if member:
                counts['on' if on else 'off'] += 1
                ids.append(eid)
        counts['allowed'] = bool(ids)
        if ids:
            membership[room['id']] = ids
    view['revision'] = home._digest([view['revision'], rev, membership])
    return membership, rev


async def room(state, token, body):
    async with state._operation():
        device = await state.authenticate(token, https=True)
        state.writes.take(p.monotonic())
        ticket = state.tickets.pop(device['id'], None)
        value, rid = body['value'], body['room_id']
        if type(value) is not bool or type(rid) is not str or type(body.get('include_outlets', False)) is not bool:
            raise p._invalid()
        if not ticket or ticket[0] != body['ticket'] or p.monotonic() >= ticket[2]:
            raise p._Failure('expired', 'Bitte aktualisieren.', 409)
        hass = state.hass
        snap = matrix._snapshot(hass)
        view = hass.data[home._KEY].project(snap, device)
        groups, rev = room_view(hass, device, snap, view)
        if rev != ticket[1] or view['revision'] != body['revision']:
            raise p._Failure('conflict', 'Raum geändert.', 409)
        ids = groups.get(rid)
        if not ids:
            raise p._forbidden()
        if any(e.startswith('switch.') for e in ids) != body.get('include_outlets', False):
            raise p._Failure('conflict', 'Steckdosenauswahl geändert.', 409)
        state.scenes.interrupt(set(ids))
        service = 'turn_on' if value else 'turn_off'
        results = await asyncio.gather(*(apply(hass, eid, 'ein_aus', value, service, {}) for eid in ids),
                                       return_exceptions=True)
        confirmed = [e for e, ok in zip(ids, results) if ok is True]
        missing = [e for e, ok in zip(ids, results) if ok is not True]
        reply = dict(room_id=rid, value=value, ok=not missing, confirmed=confirmed, unconfirmed=missing)
        if missing:
            reply['error'] = 'incomplete'
        return reply
