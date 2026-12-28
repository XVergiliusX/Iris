"""IrisPico – lesende Zustandsprojektion für genau ein Display."""

from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation
from math import isfinite
import re
from unicodedata import category

import probatio

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback

from . import matrix

PROJECTION_VERSION = '0.1'
MAX_ROWS = 1024
MAX_BYTES = 65536
MAX_TEXT = 512
_ID = re.compile(r'(?:sensor|light|switch)\.[a-z0-9_]{1,121}')
_NUMBER = re.compile(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?')
_UNITS = {'ein_aus': None, 'helligkeit': '%', 'weisslicht': 'K', 'rgb': None}


def _check(ok, message, code='invalid_catalog'):
    if not ok:
        raise matrix.MatrixError(code, message)


def _text(value):
    _check(isinstance(value, str) and not any(category(ch) in ('Cc', 'Cs') for ch in value),
           'Ungültiger Katalogtext.')
    return value.strip()


def _stamp(value):
    return value.isoformat(timespec='seconds').replace('+00:00', 'Z')


def _reported(state, now):
    for key in ('last_reported', 'last_updated'):
        value = getattr(state, key, None)
        if isinstance(value, datetime) and value.utcoffset() is not None:
            value = value.astimezone(UTC)
            if value <= now:
                return value
    return None


def _measurement(value, unit, reported, now):
    if value is None or reported is None:
        return {'wert': None, 'einheit': unit, 'status': 'unbekannt',
                'zeit': None, 'alter_s': None}
    return {'wert': value, 'einheit': unit, 'status': 'aktuell',
            'zeit': _stamp(reported), 'alter_s': int((now - reported).total_seconds())}


def _number(raw):
    if not isinstance(raw, str) or not _NUMBER.fullmatch(raw.strip()):
        return None
    try:
        number = Decimal(raw.strip())
        value = float(number)
        if not isfinite(value) or (value == 0 and number != 0):
            return None
        if number == number.to_integral_value() and abs(number) <= 9007199254740991:
            return int(number)
        return value
    except (InvalidOperation, ValueError, OverflowError):
        return None


def _decimal(value):
    if value == 0:
        return '0'
    text = format(Decimal(str(value)), 'f')
    if '.' in text:
        text = text.rstrip('0').rstrip('.')
    return text.replace('.', ',')


def _sensor(state, reported, now):
    attrs = state.attributes if state is not None else {}
    unit = attrs.get('unit_of_measurement')
    unit = _text(unit) if isinstance(unit, str) else None
    device_class = attrs.get('device_class')
    if device_class == 'energy' or (not device_class and unit in ('Wh', 'kWh', 'MWh', 'J', 'kJ', 'MJ', 'GJ')):
        key = 'energie'
    elif device_class == 'power' or (not device_class and unit in ('mW', 'W', 'kW', 'MW')):
        key = 'leistung'
    else:
        key = 'messwert'
    value = _number(state.state) if state is not None and unit else None
    return {key: _measurement(value, unit or None, reported, now)}


def _light(state, visible, reported, now):
    attrs = state.attributes if state is not None else {}
    raw = state.state if state is not None else None
    on = raw == 'on'
    mode = attrs.get('color_mode')
    values = {}
    for key in matrix.FUNCTIONS:
        if key not in visible:
            continue
        value = None
        if key == 'ein_aus' and raw in ('on', 'off'):
            value = 'AN' if on else 'AUS'
        elif on and key == 'helligkeit':
            brightness = attrs.get('brightness')
            if type(brightness) is int and 0 <= brightness <= 255:
                value = round(brightness * 100 / 255)
        elif on and key == 'weisslicht' and mode in (None, 'color_temp'):
            kelvin = attrs.get('color_temp_kelvin')
            if type(kelvin) is int and kelvin > 0:
                value = kelvin
        elif on and key == 'rgb' and mode in matrix.RGB_MODES:
            rgb = attrs.get('rgb_color')
            if (isinstance(rgb, (tuple, list)) and len(rgb) == 3
                    and all(type(v) is int and 0 <= v <= 255 for v in rgb)):
                value = list(rgb)
        values[key] = _measurement(value, _UNITS[key], reported, now)
    return values


def _format(key, measurement):
    prefix = {'weisslicht': 'Weißlicht ', 'rgb': 'RGB ', 'energie': 'Energie '}.get(key, '')
    value = measurement['wert']
    if measurement['status'] == 'unbekannt':
        return prefix + 'unbekannt'
    if key == 'ein_aus':
        text = value
    elif key == 'rgb':
        text = ','.join(map(str, value))
    else:
        text = _decimal(value) + ' ' + measurement['einheit']
    return prefix + text + (' (veraltet)' if measurement['status'] == 'veraltet' else '')


def _project(hass, item, row, grants, now):
    eid = item['entity_id']
    name = _text(row['name'])
    area = _text(row['area'])
    _check(name and len(area) <= 100, 'Ungültiger Name oder Ort.')
    state = hass.states.get(eid)
    reported = _reported(state, now)
    if eid.startswith('light.'):
        visible = grants.get(eid, {}).get('anzeigen', [])
        _check(isinstance(visible, list) and all(k in matrix.FUNCTIONS for k in visible)
               and len(set(visible)) == len(visible), 'Ungültige Lichtanzeige.')
        values = _light(state, visible, reported, now)
    elif eid.startswith('switch.'):
        values = _light(state, ['ein_aus'], reported, now)
    else:
        values = _sensor(state, reported, now)
    parts = [_format(key, value) for key, value in values.items()]
    text = (name + (' ' + ' · '.join(parts) if parts else ''))[:MAX_TEXT].rstrip()
    line = {'id': eid, 'anzeige': text, 'ort': area}
    status = 'aktuell' if any(v['status'] == 'aktuell' for v in values.values()) else 'unbekannt'
    detail = {**line, 'seite': area or 'Ohne Raum', 'zustand': status, 'werte': values}
    if 'ein_aus' in values:
        detail['lichtstatus'] = values['ein_aus']['wert']
    return line, detail


def _validate(lines):
    _check(len(lines) <= MAX_ROWS, 'Mehr als 1024 Katalogzeilen.', 'catalog_overflow')
    seen = set()
    size = 0
    for line in lines:
        _check(set(line) == {'id', 'anzeige', 'ort'}, 'Ungültige Katalogfelder.')
        eid = line['id']
        _check(isinstance(eid, str) and len(eid) <= 128 and _ID.fullmatch(eid)
               and eid not in seen, 'Ungültige oder doppelte Katalog-ID.')
        seen.add(eid)
        _check(1 <= len(_text(line['anzeige'])) <= MAX_TEXT and len(_text(line['ort'])) <= 100,
               'Ungültiger Anzeigetext oder Ort.')
        size += sum(len(value.encode('utf-8')) for value in line.values())
        _check(size <= MAX_BYTES, 'Katalog überschreitet 65536 UTF-8-Byte.', 'catalog_overflow')


@callback
def build(hass: HomeAssistant, entry_id: str) -> dict:
    """Gespeichertes Profil synchron und ohne Nebenwirkungen projizieren."""
    data = matrix._snapshot(hass)
    matches = [d for d in data['displays'] if d['id'] == entry_id]
    _check(isinstance(entry_id, str) and bool(entry_id) and len(matches) == 1,
           'Unbekanntes Display.', 'invalid_display')
    pages = matches[0]['pages']
    assigned = matrix._pages(pages)
    _check(len(assigned) <= MAX_ROWS, 'Mehr als 1024 Katalogzeilen.', 'catalog_overflow')
    rows = {r['id']: r for r in data['entities'] if r['id'] in assigned}
    grants = data['iris']['lights'].get(entry_id, {})
    now = datetime.now(UTC)
    lines, items = [], []
    for page in pages:
        for item in page['items']:
            eid = item['entity_id']
            _check(eid in rows, 'Zugeordnete Entität fehlt im Profilstand.')
            line, detail = _project(hass, item, rows[eid], grants, now)
            lines.append(line)
            items.append(detail)
    _validate(lines)
    return {'projektionsversion': PROJECTION_VERSION, 'erstellt': _stamp(now),
            'catalog': {'werte': lines}, 'items': items, 'aktionen': []}


@websocket_api.websocket_command({
    probatio.Required('type'): 'irispico/catalog/get',
    probatio.Required('entry_id'): str,
})
@websocket_api.require_admin
@callback
def _get_command(hass, connection, msg):
    try:
        _check(set(msg) == {'id', 'type', 'entry_id'}, 'Unerwartete Anfragedaten.')
        result = build(hass, msg['entry_id'])
    except matrix.MatrixError as err:
        connection.send_error(msg['id'], err.code, str(err))
        return
    except Exception:
        connection.send_error(msg['id'], 'read_failed', 'Katalog konnte nicht geladen werden.')
        return
    connection.send_result(msg['id'], result)


@callback
def async_register_commands(hass: HomeAssistant) -> None:
    websocket_api.async_register_command(hass, _get_command)
