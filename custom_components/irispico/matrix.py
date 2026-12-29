"""Iris: Zuordnungen, Anzeigeprofile und Anzeige von Lichtwerten."""

from collections import defaultdict
from copy import deepcopy
from hashlib import sha256
import json
import logging
import re
from unicodedata import category

import probatio

from homeassistant.components import websocket_api
from homeassistant.const import ATTR_FRIENDLY_NAME, CONF_NAME
from homeassistant.core import HomeAssistant, callback, valid_entity_id
from homeassistant.helpers import area_registry, device_registry, entity_registry

from . import display_rows, totals
from .const import CONF_DISPLAY_ID, DOMAIN

_LOGGER = logging.getLogger(__name__)
DOMAINS = ('light', 'sensor', 'switch')
DEFAULT_PAGE = 'Übersicht'
MAX_PAGES, MAX_ITEMS = 64, 1024
MAX_TAGS, MAX_RULES, MAX_MEMBERS = 512, 32768, 32768
SCOPES = {'iot', 'display', 'both'}
TAG_ID = re.compile(r'[a-zA-Z0-9_-]{1,64}')
FUNCTIONS = ('ein_aus', 'helligkeit', 'weisslicht', 'rgb')
LIGHT_FIELDS = ('anzeigen', 'pruefen')
DIM_MODES = frozenset(('brightness', 'color_temp', 'hs', 'xy', 'rgb',
                       'rgbw', 'rgbww', 'white'))
RGB_MODES = frozenset(('rgb', 'rgbw', 'rgbww'))
MIN_K, MAX_K = 2700, 6500


class MatrixError(ValueError):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def _check(ok, message='Ungültige Konfiguration.', code='invalid_change'):
    if not ok:
        raise MatrixError(code, message)


def _name(value):
    return (isinstance(value, str) and 1 <= len(value) <= 100
            and value == value.strip()
            and not any(category(c) in ('Cc', 'Cs') for c in value))


def _allowed(eid):
    return (isinstance(eid, str) and valid_entity_id(eid)
            and eid.partition('.')[0] in DOMAINS)


def output(ent):
    return bool(ent and ent.platform == 'shelly' and not ent.entity_category
                and ent.device_id and re.fullmatch(r'.+-switch:[0-9]+', ent.unique_id or ''))


def _selectable(state):
    return (state is not None and not state.entity_id.startswith('sensor.backup_')
            and state.state != 'unavailable'
            and not (state.entity_id.startswith('light.') and state.state == 'unknown'))


def _entries(hass):
    return sorted(hass.config_entries.async_entries(DOMAIN),
                  key=lambda e: e.data[CONF_DISPLAY_ID])


def _revision(entries, rows):
    data = [(e.entry_id, e.unique_id, dict(e.data), dict(e.options)) for e in entries]
    data.append([(r['id'], r['device'], r['missing'], r.get('light'), r.get('area_id'), r.get('area'), r.get('name'),
                  r.get('row_id'), r.get('row_name'), r.get('row_kind')) for r in rows])
    return sha256(json.dumps(data, sort_keys=True, separators=(',', ':'),
                             ensure_ascii=True).encode()).hexdigest()


def _capabilities(state):
    result = {'functions': []}
    if not _selectable(state) or not state.entity_id.startswith('light.'):
        return result
    attrs = state.attributes
    modes = attrs.get('supported_color_modes')
    if not isinstance(modes, (list, tuple, set, frozenset)):
        return result
    modes = {v for v in modes if isinstance(v, str)}
    if not modes.intersection(DIM_MODES | {'onoff'}):
        return result
    functions = result['functions']
    functions.append('ein_aus')
    if modes & DIM_MODES:
        functions.append('helligkeit')
    if 'color_temp' in modes:
        low = attrs.get('min_color_temp_kelvin')
        high = attrs.get('max_color_temp_kelvin')
        if type(low) is int and type(high) is int and 0 < low <= high:
            low, high = max(MIN_K, low), min(MAX_K, high)
            if low <= high:
                functions.append('weisslicht')
                result['min_kelvin'] = low
                result['max_kelvin'] = high
    if modes & RGB_MODES:
        functions.append('rgb')
    return result


def _empty_light():
    return {'anzeigen': [], 'pruefen': []}


def _light_record(value):
    _check(isinstance(value, dict) and set(value) == set(LIGHT_FIELDS),
           'Ungültiges Format der Lichtfreigaben.', 'invalid_light')
    result = {}
    for key in LIGHT_FIELDS:
        values = value[key]
        _check(isinstance(values, list) and len(values) <= len(FUNCTIONS)
               and all(isinstance(v, str) and v in FUNCTIONS for v in values)
               and len(set(values)) == len(values),
               'Unbekannte oder doppelte Lichtfunktion.', 'invalid_light')
        result[key] = [v for v in FUNCTIONS if v in values]
    _check(not result['pruefen'], 'Diese Version ist rein lesend.', 'invalid_light')
    return result


def _light_shape(lights):
    _check(isinstance(lights, dict) and len(lights) <= MAX_RULES,
           'Ungültige Lichtfreigaben.', 'invalid_light')
    count = 0
    for did, items in lights.items():
        _check(isinstance(did, str) and isinstance(items, dict),
               'Ungültiges Display in Lichtfreigaben.', 'invalid_light')
        count += len(items)
        _check(count <= 262144, 'Zu viele Lichtfreigaben.', 'invalid_light')
        for eid, value in items.items():
            _check(_allowed(eid) and eid.startswith('light.'),
                   'Freigaben sind nur für Lampen zulässig.', 'invalid_light')
            _light_record(value)


def _put_light(lights, did, eid, value):
    if value['anzeigen'] or value['pruefen']:
        lights.setdefault(did, {})[eid] = value


def _read_lights(raw, displays, actual, origins, rows, legacy):
    stored = raw.get('lights', {})
    _light_shape(stored)
    by_id = {r['id']: r for r in rows}
    result = {}
    for display in displays:
        did = display['id']
        for eid in actual[did]:
            if not eid.startswith('light.') or (did, eid) not in origins:
                continue
            row = by_id[eid]
            caps = row['light']['functions']
            value = _light_record(stored.get(did, {}).get(eid, _empty_light()))
            if legacy and display['display_id'] == 'a' and 'weisslicht' in caps:
                value['anzeigen'] = ['weisslicht']
            if not row['missing']:
                value = {k: [v for v in value[k] if v in caps] for k in LIGHT_FIELDS}
            _put_light(result, did, eid, value)
    raw['lights'] = result


def _save_lights(raw, data, origins):
    lights = raw['lights']
    _light_shape(lights)
    rows = {r['id']: r for r in data['entities']}
    dids = {d['id'] for d in data['displays']}
    old = data['iris']['lights']
    result = {}
    for did, items in lights.items():
        _check(did in dids, 'Unbekanntes Display.', 'invalid_display')
        for eid, item in items.items():
            _check((did, eid) in origins and eid in rows,
                   'Die Lampe ist diesem Display nicht zugewiesen.', 'not_assigned')
            row = rows[eid]
            value = _light_record(item)
            if row['missing']:
                _check(value == old.get(did, {}).get(eid, _empty_light()),
                       'Freigaben fehlender Lampen sind geschützt.', 'missing_entity')
            else:
                caps = row['light']['functions']
                _check(all(v in caps for k in LIGHT_FIELDS for v in value[k]),
                       'Die Lampe unterstützt diese Funktion nicht.', 'unsupported')
            _put_light(result, did, eid, value)
    for did, items in old.items():
        for eid, value in items.items():
            if rows[eid]['missing']:
                _check(result.get(did, {}).get(eid) == value,
                       'Freigaben fehlender Lampen sind geschützt.', 'missing_entity')
    return result


def _pages(pages):
    _check(isinstance(pages, list) and len(pages) <= MAX_PAGES,
           'Maximal 64 Seiten je Display.')
    names, items = set(), {}
    for p, page in enumerate(pages):
        _check(isinstance(page, dict) and set(page) == {'name', 'items'}
               and _name(page['name']) and page['name'] not in names,
               'Ungültiger oder doppelter Seitenname.')
        names.add(page['name'])
        group = page['items']
        _check(isinstance(group, list) and 1 <= len(group) <= MAX_ITEMS,
               'Eine Seite benötigt 1 bis 1024 Einträge.')
        for n, item in enumerate(group):
            _check(isinstance(item, dict) and set(item) in (
                {'entity_id'}, {'entity_id', 'alias'}), 'Ungültiger Seiteneintrag.')
            eid = item['entity_id']
            _check(_allowed(eid) and eid not in items,
                   'Ungültige oder doppelte Entität im Profil.')
            _check('alias' not in item or _name(item['alias']), 'Ungültiger Kurzname.')
            items[eid] = (p, n, page['name'], item.get('alias'))
    return items


def _supports(tag, side):
    return tag['scope'] in (side, 'both')


def _model(raw, entities, displays, devices, old_groups=None):
    _check(isinstance(raw, dict) and set(raw) == {'tags', 'rules', 'groups', 'lights'},
           'Ungültige Iris-Metadaten.')
    tags, rules, groups = raw['tags'], raw['rules'], raw['groups']
    _check(isinstance(tags, list) and len(tags) <= MAX_TAGS
           and isinstance(rules, list) and len(rules) <= MAX_RULES
           and isinstance(groups, dict) and len(groups) <= 32768,
           'Zu viele Tags, Regeln oder Gruppierungen.')
    index, names = {}, set()
    count = 0
    for tag in tags:
        _check(isinstance(tag, dict) and set(tag) == {'id', 'name', 'scope', 'members'},
               'Ungültiges Tag-Format.')
        key = tag['id']
        _check(isinstance(key, str) and TAG_ID.fullmatch(key) and key not in index,
               'Ungültige oder doppelte Tag-ID.')
        _check(_name(tag['name']) and tag['name'].casefold() not in names,
               'Tag-Namen müssen gültig und eindeutig sein.')
        names.add(tag['name'].casefold())
        _check(isinstance(tag['scope'], str) and tag['scope'] in SCOPES,
               'Ungültiger Geltungsbereich.')
        members = tag['members']
        _check(isinstance(members, list) and all(isinstance(m, str) for m in members)
               and len(set(members)) == len(members), 'Ungültige oder doppelte Mitglieder.')
        count += len(members)
        _check(count <= MAX_MEMBERS, 'Zu viele Tag-Mitglieder.')
        index[key] = tag

    def sides(ref):
        _check(isinstance(ref, str) and len(ref) >= 3 and ref[1] == ':',
               'Ungültiger Verweis.')
        key = ref[2:]
        if ref.startswith('e:'):
            _check(key in entities, 'Unbekannte Entität.')
            return {'iot'}
        if ref.startswith('d:'):
            _check(key in displays, 'Unbekanntes Display.', 'invalid_display')
            return {'display'}
        _check(ref.startswith('t:') and key in index, 'Unbekanntes Tag.')
        return {s for s in ('iot', 'display') if _supports(index[key], s)}

    expanded, active = {}, set()

    def visit(key, depth=0):
        _check(key not in active, 'Zyklische Metatags sind nicht zulässig.')
        _check(depth <= 64, 'Tag-Verschachtelung zu tief.')
        if key in expanded:
            return expanded[key]
        active.add(key)
        tag = index[key]
        result = {'iot': set(), 'display': set()}
        allowed = sides('t:' + key)
        for ref in tag['members']:
            overlap = allowed & sides(ref)
            _check(overlap, 'Mitglied und Tag haben keinen gemeinsamen Geltungsbereich.')
            if ref.startswith('t:'):
                child = visit(ref[2:], depth + 1)
                for side in overlap:
                    result[side].update(child[side])
            else:
                result[next(iter(overlap))].add(ref[2:])
        active.remove(key)
        expanded[key] = result
        return result

    for key in index:
        visit(key)
    seen, origins = set(), defaultdict(set)
    work = 0
    for rule in rules:
        _check(isinstance(rule, list) and len(rule) == 2
               and all(isinstance(v, str) for v in rule), 'Ungültige Regel.')
        src, dst = rule
        _check('iot' in sides(src) and 'display' in sides(dst),
               'Quelle oder Ziel hat einen falschen Geltungsbereich.')
        pair = (src, dst)
        _check(pair not in seen, 'Doppelte Regel.')
        seen.add(pair)
        left = expanded[src[2:]]['iot'] if src.startswith('t:') else {src[2:]}
        right = expanded[dst[2:]]['display'] if dst.startswith('t:') else {dst[2:]}
        work += len(left) * len(right)
        _check(work <= 262144, 'Zu viele aufgelöste Regelzuordnungen.')
        for did in right:
            for eid in left:
                origins[did, eid].add(pair)
    for key, value in groups.items():
        _check(isinstance(key, str) and _name(value) and (
            key in devices or (old_groups is not None and old_groups.get(key) == value)),
            'Ungültige Geräte-Gruppierung.')
    return origins


def _read(hass):
    entries = _entries(hass)
    saved = [e.options['iris'] for e in entries if 'iris' in e.options]
    _check(not saved or all(v == saved[0] for v in saved),
           'Die Iris-Metadaten der Displays weichen voneinander ab. Bitte Profile prüfen.',
           'conflict')
    raw = deepcopy(saved[0]) if saved else {'tags': [], 'rules': [], 'groups': {}}
    _check(isinstance(raw, dict) and set(raw) in (
        {'tags', 'rules', 'groups'}, {'tags', 'rules', 'groups', 'lights'}),
        'Ungültige gespeicherte Iris-Metadaten.')
    legacy = 'lights' not in raw
    raw.setdefault('lights', {})
    displays, actual, known = [], {}, set()
    dids = {e.entry_id for e in entries}

    def retained(ref):
        return not ref.startswith('d:') or ref[2:] in dids

    for tag in raw['tags']:
        tag['members'] = [ref for ref in tag['members'] if retained(ref)]
    raw['rules'] = [rule for rule in raw['rules'] if retained(rule[1])]
    raw['groups'] = {key: value for key, value in raw['groups'].items() if key.startswith('d:') and retained(key)}
    for entry in entries:
        did = entry.entry_id
        _check(entry.unique_id and entry.unique_id == entry.data[CONF_DISPLAY_ID],
               'Ungültige Display-Konfiguration.', 'invalid_display')
        pages = deepcopy(entry.options.get('pages', []))
        assigned = _pages(pages)
        actual[did] = assigned
        known.update(assigned)
        displays.append({'id': did, 'name': entry.data[CONF_NAME],
                         'display_id': entry.data[CONF_DISPLAY_ID],
                         'family': entry.data.get('family') or 'Pico', 'pages': pages})
        if 'iris' not in entry.options:
            for eid in assigned:
                rule = ['e:' + eid, 'd:' + did]
                if rule not in raw['rules']:
                    raw['rules'].append(rule)
    for tag in raw['tags']:
        known.update(v[2:] for v in tag['members'] if v.startswith('e:') and _allowed(v[2:]))
    known.update(s[2:] for s, _ in raw['rules'] if s.startswith('e:') and _allowed(s[2:]))
    er = entity_registry.async_get(hass)
    dr = device_registry.async_get(hass)
    ar = area_registry.async_get(hass)
    states = {s.entity_id: s for s in hass.states.async_all(DOMAINS)}
    known_assigned = known.copy()
    known.update(eid for eid in states if _allowed(eid) and not eid.startswith('sensor.backup_'))
    rows = []
    devices = {'d:' + did for did in dids}
    for eid in sorted(known):
        state = states.get(eid)
        ent = er.async_get(eid)
        if eid.startswith('switch.') and eid not in known_assigned and not output(ent):
            continue
        dev = dr.async_get(ent.device_id) if ent and ent.device_id else None
        aid = entity_registry.async_get_effective_area_id(hass, ent) if ent else None
        area = ar.async_get_area(aid) if aid else None
        name = ent.name if ent else None
        if not name and state:
            name = state.attributes.get(ATTR_FRIENDLY_NAME)
        if not name and ent:
            name = ent.name or ent.original_name
        key = 'v:' + dev.id if dev else 'e:' + eid
        devices.add(key)
        row = {'id': eid, 'name': str(name or eid), 'device': key,
               'device_name': str((dev.name_by_user or dev.name) if dev and
                                  (dev.name_by_user or dev.name) else name or eid),
               'family': str((dev.manufacturer if dev else None) or
                             (ent.platform if ent else None) or eid.partition('.')[0]),
               'area_id': area.id if area else None,
               'area': area.name if area else '', 'missing': not _selectable(state)}
        if eid.startswith('light.'):
            row['light'] = _capabilities(state)
        if ent and ent.platform == 'shelly' and eid.startswith(('light.', 'switch.')):
            row['output'] = True
        display_rows.identify(row, ent)
        totals.annotate(row, ent)
        rows.append(row)
    display_rows.finalize(rows)
    origins = _model(raw, {r["id"] for r in rows}, dids, devices, raw['groups'])
    for did, items in actual.items():
        for eid in items:
            if (did, eid) not in origins:
                raw['rules'].append(['e:' + eid, 'd:' + did])
    origins = _model(raw, {r["id"] for r in rows}, dids, devices, raw['groups'])
    _read_lights(raw, displays, actual, origins, rows, legacy)
    raw['meters'] = {e.entry_id: deepcopy(e.options.get('meters', {})) for e in entries}
    totals.follow_areas(raw['meters'], rows)
    data = {'revision': _revision(entries, rows), 'displays': displays,
            'entities': rows, 'iris': raw}
    return entries, data, actual, origins, devices


def _snapshot(hass):
    return _read(hass)[1]


def _missing_refs(raw, missing):
    return {(tag['id'], ref) for tag in raw['tags'] for ref in tag['members']
            if ref.startswith('e:') and ref[2:] in missing}


def _save(hass, revision, raw, profiles):
    entries, data, actual, previous, devices = _read(hass)
    _check(revision == data['revision'],
           'Profile oder Geräte wurden zwischenzeitlich geändert. Bitte verwerfen und neu laden.',
           'conflict')
    _check(entries, 'Kein Display eingerichtet.', 'invalid_display')
    dids = set(actual)
    _check(isinstance(profiles, dict) and set(profiles) == dids,
           'Die Displayliste stimmt nicht mehr überein.', 'conflict')
    entities = {r['id'] for r in data['entities']}
    missing = {r['id'] for r in data['entities'] if r['missing']}
    _check(isinstance(raw, dict))
    raw = dict(raw)
    meters = raw.pop('meters', data['iris']['meters'])
    _check(isinstance(meters, dict) and set(meters) == dids, 'Ungültige Displayliste für Summen.')
    try:
        for did in dids:
            meters[did] = totals.validate(meters[did], data['entities'], data['iris']['meters'][did])
    except ValueError:
        raise MatrixError('invalid_meter', 'Messquellen haben sich geändert. Bitte neu laden.') from None
    origins = _model(raw, entities, dids, devices, data['iris']['groups'])
    _check(all(key.startswith('d:') for key in raw['groups']),
           'Smart-Home-Geräte folgen den HA-Bereichen.')
    _check(_missing_refs(raw, missing) == _missing_refs(data['iris'], missing),
           'Mitgliedschaft einer fehlenden Entität ist geschützt.', 'missing_entity')
    for pair in previous.keys() | origins.keys():
        if pair[1] in missing:
            _check(previous.get(pair) == origins.get(pair),
                   f'{pair[1]} fehlt. Zuordnung bleibt geschützt.', 'missing_entity')
    clean_lights = _save_lights(raw, data, origins)
    # Keep dormant old list labels for rollback, never expose them as area choices.
    stored = next((e.options['iris'] for e in entries if 'iris' in e.options), {})
    legacy = {key: value for key, value in stored.get('groups', {}).items()
              if not key.startswith('d:')}
    raw = {**raw, 'lights': clean_lights, 'groups': {**legacy, **raw['groups']}}
    wanted = defaultdict(set)
    for did, eid in origins:
        wanted[did].add(eid)
    plan = []
    for entry in entries:
        did = entry.entry_id
        pages = profiles[did]
        proposed = _pages(pages)
        _check(set(proposed) == wanted[did],
               'Seiten und wirksame Zuordnungen stimmen nicht überein.')
        old = actual[did]
        for eid in missing & (old.keys() | proposed.keys()):
            _check(eid in old and eid in proposed and old[eid][2:] == proposed[eid][2:],
                   f'{eid} fehlt. Seite und Kurzname bleiben geschützt.', 'missing_entity')
            before = [x for x in old if x in proposed and old[x][:2] < old[eid][:2]]
            after = [x for x in proposed if x in old and proposed[x][:2] < proposed[eid][:2]]
            _check(set(before) == set(after), f'{eid} fehlt. Position bleibt geschützt.',
                   'missing_entity')
        old_options = deepcopy(dict(entry.options))
        new = {**deepcopy(old_options), 'iris': deepcopy(raw), 'pages': deepcopy(pages)}
        if meters[did] or 'meters' in old_options:
            new['meters'] = deepcopy(meters[did])
        # Dropping an assignment or display feature also removes its write grant.
        for grants in new.get('control', {}).values():
            for eid in list(grants):
                visible = (['ein_aus'] if eid.startswith('switch.') else
                           clean_lights.get(did, {}).get(eid, {}).get('anzeigen', []))
                keep = [f for f in grants[eid]['allow'] if f in visible]
                if eid not in proposed or not keep:
                    del grants[eid]
                else:
                    grants[eid]['allow'] = keep
                    if 'ein_aus' not in keep:
                        grants[eid].pop('room', None)
                        grants[eid].pop('scene', None)
        if old_options != new:
            plan.append((entry, old_options, new))
    _check(plan, 'Keine Änderungen übermittelt.')
    attempted = []
    try:
        for entry, old, new in plan:
            attempted.append((entry, old))
            hass.config_entries.async_update_entry(entry, options=new)
            if entry.options != new:
                raise RuntimeError('ConfigEntry update was not applied')
        return _snapshot(hass)
    except Exception as err:
        _LOGGER.exception('Could not save Iris assignments')
        failed = False
        for entry, old in reversed(attempted):
            try:
                if entry.options != old:
                    hass.config_entries.async_update_entry(entry, options=old)
                if entry.options != old:
                    failed = True
            except Exception:
                failed = True
                _LOGGER.exception('Rollback failed for %s', entry.entry_id)
        if failed:
            raise MatrixError('rollback_failed',
                              'Rücknahme unvollständig. Bitte Profile sofort prüfen und neu laden.') from err
        raise MatrixError('save_failed',
                          'Speichern fehlgeschlagen. Bisherige Profile wiederhergestellt.') from err


@websocket_api.websocket_command({
    probatio.Required('type'): 'irispico/matrix/get',
})
@websocket_api.require_admin
@callback
def _get_command(hass, connection, msg):
    try:
        result = _snapshot(hass)
    except MatrixError as err:
        connection.send_error(msg['id'], err.code, str(err))
        return
    except Exception:
        _LOGGER.exception('Could not read Iris profiles')
        connection.send_error(msg['id'], 'read_failed', 'Profile konnten nicht geladen werden.')
        return
    connection.send_result(msg['id'], result)


@websocket_api.websocket_command({
    probatio.Required('type'): 'irispico/matrix/save',
    probatio.Required('revision'): str,
    probatio.Required('iris'): dict,
    probatio.Required('profiles'): dict,
})
@websocket_api.require_admin
@callback
def _save_command(hass, connection, msg):
    try:
        result = _save(hass, msg['revision'], msg['iris'], msg['profiles'])
    except MatrixError as err:
        connection.send_error(msg['id'], err.code, str(err))
        return
    except Exception:
        _LOGGER.exception('Could not prepare Iris assignments')
        connection.send_error(msg['id'], 'invalid_profile', 'Profile konnten nicht geprüft werden.')
        return
    connection.send_result(msg['id'], result)


@callback
def async_register_commands(hass: HomeAssistant) -> None:
    websocket_api.async_register_command(hass, _get_command)
    websocket_api.async_register_command(hass, _save_command)
