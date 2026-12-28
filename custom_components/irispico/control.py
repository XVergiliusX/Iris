"""Explicit, revocable individual controls for paired HTTPS clients."""
import asyncio
from hashlib import sha256
import re
import secrets

import probatio
from homeassistant.components import websocket_api
from homeassistant.helpers import entity_registry

from . import catalog, matrix, pairing as p, readonly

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


def _scope(hass, device):
    did = device['entry_id']
    entry = hass.config_entries.async_get_entry(did)
    snap = matrix._snapshot(hass)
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
        targets[eid] = dict(identity=identity, name=row['name'], area=row['area'],
                            specs=specs, allow=allowed, missing=row['missing'])
    version = sha256(repr((snap['revision'], targets)).encode()).hexdigest()
    return entry, version, targets


def _save(hass, entry, devices, key, grants):
    control = {k: v for k, v in entry.options.get('control', {}).items() if k in devices and k != key}
    if grants:
        control[key] = grants
    hass.config_entries.async_update_entry(entry, options={**entry.options, 'control': control})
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
            _save(hass, hass.config_entries.async_get_entry(device['entry_id']), devices, key, {})
            return {}
        entry, rev, targets = _scope(hass, device)
        if action == 'get':
            return {'revision': rev, 'targets': {eid: {k: v for k, v in row.items() if k != 'identity'}
                                                 for eid, row in targets.items()}}
        if action != 'save' or rev != msg.get('revision') or type(msg.get('grants')) is not dict:
            raise p._Failure('conflict', 'Stand geändert. Bitte neu öffnen.')
        grants = {}
        for eid, allow in msg['grants'].items():
            row = targets.get(eid)
            if (not row or row['missing'] or type(allow) is not list or not allow
                    or any(type(f) is not str or f not in row['specs'] for f in allow)
                    or len(set(allow)) != len(allow)):
                raise p._invalid()
            grants[eid] = {'identity': row['identity'], 'allow': allow}
        state.tickets.pop(key, None)
        _save(hass, entry, devices, key, grants)
        return {}


@websocket_api.websocket_command({
    probatio.Required('type'): 'irispico/access',
    probatio.Required('device_id'): str,
    probatio.Required('action'): str,
    probatio.Optional('revision'): str,
    probatio.Optional('grants'): dict,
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
        try:
            async with asyncio.timeout(3):
                await hass.services.async_call(eid.split('.')[0], service, {'entity_id': eid, **params}, blocking=True)
        except Exception:
            raise p._Failure('unconfirmed', 'Keine Bestätigung.', 503) from None
        after = hass.states.get(eid)
        confirmed = False
        if after and after.state in ('on', 'off'):
            if func == 'ein_aus':
                confirmed = (after.state == 'on') == value
            elif after.state == 'on':
                current = catalog._light(after, [func], after.last_updated, after.last_updated)
                confirmed = current[func]['wert'] == value
        return dict(ok=True, confirmed=confirmed, entity_id=eid, function=func)
