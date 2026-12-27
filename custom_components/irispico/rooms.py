"""Iris 12b – rein lesende Raumprojektion für home-v1."""

from datetime import date
from hashlib import sha256
import json
import re


_ROOM_ID = re.compile(r'[a-z0-9_-]{1,64}')
_ENTITY_ID = re.compile(r'[a-z0-9_]+\.[a-z0-9_]+')
_DAY = re.compile(r'[0-9]{4}-[0-9]{2}-[0-9]{2}')
_FEATURES = ('ein_aus', 'helligkeit', 'weisslicht', 'rgb')


def _mapping(value):
    if not isinstance(value, dict):
        raise ValueError('Objekt erwartet')
    return value


def _array(value):
    if not isinstance(value, list):
        raise ValueError('Liste erwartet')
    return value


def _text(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('Nichtleerer Text erwartet')
    return value


def _entity_id(value):
    if not _ENTITY_ID.fullmatch(_text(value)):
        raise ValueError('Ungültige Entitätskennung')
    return value


def _layout(layout, assigned=None):
    room_ids = set()
    targets = set()
    result = []
    if len(_array(layout)) > 128:
        raise ValueError('Zu viele Räume')
    for row in _array(layout):
        row = _mapping(row)
        if set(row) != {'id','name','members'}:
            raise ValueError('Ungültige Raumfelder')
        key = _text(row.get('id'))
        if (not _ROOM_ID.fullmatch(key) or key in ('unassigned', 'home', '__proto__', 'constructor', 'prototype')
                or key in room_ids):
            raise ValueError('Ungültige oder doppelte Raumkennung')
        room_ids.add(key)
        name = _text(row.get('name'))
        if len(name)>60 or not name.isprintable():
            raise ValueError('Ungültiger Raumname')
        members = []
        for item in _array(row.get('members')):
            entity = _entity_id(item)
            if entity in targets:
                raise ValueError('Doppelte Raumzuordnung')
            if assigned is not None and entity not in assigned:
                raise ValueError('Ziel außerhalb des Profils')
            targets.add(entity)
            members.append(entity)
        result.append((key, name, members))
    return result


def validate(layout, assigned) -> None:
    """Prüft eine neue Raumkonfiguration gegen die Profilzuordnung."""
    if not isinstance(assigned, (set, frozenset)):
        raise ValueError('Menge von Entitätskennungen erwartet')
    for entity in assigned:
        _entity_id(entity)
    _layout(layout, assigned)


def _profile(snapshot, entry_id):
    selected = None
    for display in _array(snapshot.get('displays')):
        display = _mapping(display)
        if display.get('id') == entry_id:
            if selected is not None:
                raise ValueError('Mehrdeutige Displaykennung')
            selected = display
    if selected is None:
        raise ValueError('Displayprofil fehlt')

    assigned = {}
    for page in _array(selected.get('pages')):
        for item in _array(_mapping(page).get('items')):
            item = _mapping(item)
            entity = _entity_id(item.get('entity_id'))
            alias = item.get('alias')
            if alias is not None and not isinstance(alias, str):
                raise ValueError('Ungültiger Alias')
            assigned[entity] = None
    return assigned


def _names(snapshot, assigned):
    names = {}
    for row in _array(snapshot.get('entities')):
        row = _mapping(row)
        entity = row.get('id')
        if not isinstance(entity, str) or entity not in assigned:
            continue
        if entity in names:
            raise ValueError('Doppelte Entitätskennung')
        name = row.get('name')
        if name is not None and not isinstance(name, str):
            raise ValueError('Ungültiger Entitätsname')
        names[entity] = name if name and name.strip() else entity
    return names


def _features(values):
    values = _array(values)
    if any(not isinstance(value, str) for value in values):
        raise ValueError('Ungültige Lampenfunktion')
    return [feature for feature in _FEATURES if feature in values]


def _rights(value):
    """Kopiert JSON-Rechte ohne geheime Token-Hashes."""
    if isinstance(value, dict):
        result = {}
        for key, item in value.items():
            if not isinstance(key, str):
                raise ValueError('Ungültiger Rechteschlüssel')
            if key != 'token_hash':
                result[key] = _rights(item)
        return result
    if isinstance(value, list):
        return [_rights(item) for item in value]
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    raise ValueError('Ungültiger Rechtewert')


def _unknown():
    return {'value': None, 'status': 'unbekannt', 'at': None}


def _metrics():
    return {'power_w': _unknown(), 'today_kwh': _unknown()}


def _room(key, name, devices):
    return {
        'id': key,
        'name': name,
        **_metrics(),
        'devices': devices,
        'room_switch': {'allowed': False, 'on': 0, 'off': 0, 'unknown': 0},
    }


def _revision(config):
    data = json.dumps(config, sort_keys=True, ensure_ascii=True,
                      separators=(',', ':'), allow_nan=False)
    return sha256(data.encode('ascii')).hexdigest()


def build(snapshot, device, layout, day) -> dict:
    """Erzeugt home-v1 ohne Zustandsabfragen, Messungen oder Aktionen."""
    snapshot = _mapping(snapshot)
    device = _mapping(device)
    if not _DAY.fullmatch(_text(day)):
        raise ValueError('Datum muss YYYY-MM-DD sein')
    date.fromisoformat(day)
    pairing = _text(device.get('id'))
    entry_id = _text(device.get('entry_id'))
    grants = _rights(_mapping(device.get('grants', {})))
    configured = _layout(layout)
    assigned = _profile(snapshot, entry_id)
    names = _names(snapshot, assigned)
    iris = _mapping(snapshot.get('iris', {}))
    lights = _mapping(iris.get('lights', {}))
    profile_lights = _mapping(lights.get(entry_id, {}))

    devices = {}
    profile = []
    for entity in assigned:
        visible = []
        check = []
        if entity.startswith('light.'):
            settings = _mapping(profile_lights.get(entity, {}))
            visible = _features(settings.get('anzeigen', []))
            check = _features(settings.get('pruefen', []))
        name = names.get(entity, entity)
        devices[entity] = {
            'entity_id': entity, 'name': name, 'visible': visible,
        }
        profile.append([entity, name, visible, check])

    rooms = []
    placement = []
    remaining = dict(devices)
    for key, name, members in configured:
        rows = [remaining.pop(entity) for entity in members
                if entity in remaining]
        if rows:
            rooms.append(_room(key, name, rows))
            placement.append([key, name, [row['entity_id'] for row in rows]])
    if remaining:
        rooms.append(_room('unassigned', 'Ohne Raum', list(remaining.values())))
        placement.append(['unassigned', 'Ohne Raum', list(remaining)])

    revision = _revision({
        'version': 1,
        'pairing': pairing,
        'entry_id': entry_id,
        'grants': grants,
        'profile': profile,
        'rooms': placement,
    })
    return {
        'version': 1,
        'revision': revision,
        'timezone': 'Europe/Berlin',
        'day': day,
        'home': _metrics(),
        'rooms': rooms,
    }
