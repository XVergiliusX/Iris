"""Opt-in aggregates of named, non-overlapping native Shelly channels."""
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from math import isfinite
import re
from time import monotonic

from homeassistant.components.recorder import get_instance

from . import rooms

_PATTERN = re.compile(r'(.+:[0-9]+)-(power|energy)(?:_(?:pm1|rgbcct|light|switch))?')
FLAGS = ('home', 'rooms', 'power', 'today')


def annotate(row, ent):
    if not ent or ent.platform != 'shelly' or not row['area_id'] or not row['id'].startswith('sensor.'):
        return
    m = _PATTERN.fullmatch(ent.unique_id or '')
    if m:
        row['channel'] = sha256(m[1].lower().encode()).hexdigest()[:24]
        row['quantity'] = m[2]


def follow_areas(profiles, rows):
    """Resolve selected channels in the display snapshot, never change HA or grants."""
    areas = {}
    for row in rows:
        if 'channel' in row:
            areas.setdefault(row['channel'], set()).add(row['area_id'])
    for options in profiles.values():
        sources = options.get('sources', {})
        for key in sources:
            current = areas.get(key)
            if current and len(current) == 1:
                sources[key] = next(iter(current))


def validate(options, rows, previous):
    if options == {}:
        return {}
    if (type(options) is not dict or set(options) != {*FLAGS, 'sources'}
            or any(type(options[k]) is not bool for k in FLAGS)
            or type(options['sources']) is not dict or len(options['sources']) > 256):
        raise ValueError
    allowed = {(r['channel'], r['area_id']) for r in rows if 'channel' in r}
    for key, aid in options['sources'].items():
        if (not isinstance(key, str) or not isinstance(aid, str)
                or ((key, aid) not in allowed and previous.get('sources', {}).get(key) != aid)):
            raise ValueError
    return options


def number(state, kind):
    if not state:
        return None
    scale = {'kWh': 1, 'Wh': .001, 'MWh': 1000} if kind == 'energy' else {'W': 1, 'kW': 1000, 'mW': .001}
    try:
        v = float(state.state) * scale[state.attributes.get('unit_of_measurement')]
        return v if isfinite(v) and v >= 0 else None
    except (ValueError, KeyError, TypeError, OverflowError):
        return None


def day_baseline(states, start):
    # A missing midnight reading is unknown, never the meter's lifetime total.
    if not states or states[0].last_updated > start:
        return None
    first = last = number(states[0], 'energy')
    if first is None:
        return None
    for state in states[1:]:
        value = number(state, 'energy')
        if value is None:
            continue
        if value < last:
            if state.attributes.get('state_class') != 'total_increasing':
                return None
            first -= last
        last = value
    return first, last


def _history(hass, ids, start, end):
    from homeassistant.components.recorder.history import get_significant_states
    rows = get_significant_states(hass, start, end, list(ids), include_start_time_state=True)
    return {eid: day_baseline(rows.get(eid), start) for eid in ids}


class Totals:
    def __init__(self, hass):
        self.hass = hass
        self.cache = {}
        self.loading = False

    async def _refresh(self, items):
        try:
            for start, ids in items.items():
                values = {}
                try:
                    values = await get_instance(self.hass).async_add_executor_job(
                        _history, self.hass, ids, start, datetime.now(UTC))
                except Exception:
                    # Recorder may be disabled or still starting.
                    pass
                for eid in ids:
                    self.cache[eid] = (start, monotonic(), values.get(eid))
        finally:
            self.loading = False

    def _value(self, eid, kind, now):
        state = self.hass.states.get(eid)
        v = number(state, kind)
        if v is None:
            return None
        if kind == 'energy':
            start = now.replace(hour=0, minute=0, second=0, microsecond=0).astimezone(UTC)
            day, seen, base = self.cache.get(eid, (None, 0, None))
            if start != day or monotonic() - seen > (300 if base else 60):
                self.pending.setdefault(start, set()).add(eid)
            if day != start or not base or v < base[1] or monotonic() - seen > 360:
                return None
            v -= base[0]
        return v, state.last_reported.astimezone(UTC)

    def project(self, view, rows, options, now, room_id):
        sources = options.get('sources', {})
        if not sources or not (options.get('home') or options.get('rooms')):
            return
        self.pending = {}
        channels, names = {}, {}
        for row in rows:
            key, aid = row.get('channel'), row.get('area_id')
            if key in sources and aid == sources[key]:
                channels.setdefault(key, {}).setdefault(row['quantity'], []).append(row['id'])
                names[aid] = row['area']
        def measure(keys):
            result = rooms._metrics()
            for flag, kind, field in [('power','power','power_w'), ('today','energy','today_kwh')]:
                if not options.get(flag):
                    continue
                values = []
                for key in keys:
                    ids = channels.get(key, {}).get(kind, [])
                    if len(ids) == 1 and (item := self._value(ids[0], kind, now)) is not None:
                        values.append(item)
                if not values:
                    continue
                oldest = min(at for _, at in values)
                total = sum(n for n, _ in values)
                if not isfinite(total):
                    continue
                reading = dict(value=round(total, 6),
                               status='veraltet' if now - oldest > timedelta(minutes=3) else 'aktuell',
                               at=oldest.isoformat(timespec='seconds').replace('+00:00','Z'))
                if len(values) == len(keys):
                    result[field] = reading
                else:
                    # Legacy readers must never display a partial sum as complete.
                    result[field]['partial'] = reading
            return result
        if options.get('home'):
            view['home'] = measure(list(sources))
        if options.get('rooms'):
            existing = {r['id']:r for r in view['rooms']}
            for aid, name in names.items():
                rid = room_id(aid)
                if rid not in existing:
                    existing[rid] = rooms._room(rid, name, [])
                    view['rooms'].append(existing[rid])
                existing[rid].update(measure([k for k, area in sources.items() if area == aid]))
        if self.pending and not self.loading:
            self.loading = True
            self.hass.async_create_task(self._refresh(self.pending))
