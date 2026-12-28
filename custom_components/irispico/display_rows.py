"""Presentation metadata only. Commands always target the original HA entity."""
from collections import defaultdict
from hashlib import sha256
import re

_CHANNEL = re.compile(
    r'(.+-(switch|pm1|rgbcct|rgb|light|white):([0-9]+))'
    r'(?:-(power|energy|ret_energy)(?:_\2)?)?'
)


def _key(*parts):
    return sha256(repr(parts).encode()).hexdigest()[:24]


def identify(row, ent):
    eid = row['id']
    row['row_id'] = _key('single', eid)
    row['row_name'] = row['name']
    if not ent or ent.platform != 'shelly' or not ent.device_id:
        return
    match = _CHANNEL.fullmatch(ent.unique_id or '')
    if not match:
        return
    qty = match[4]
    domain = eid.partition('.')[0]
    if qty and domain == 'sensor':
        kind = 'energy_returned' if qty == 'ret_energy' else qty
    elif not qty and domain == ('switch' if match[2] == 'switch' else 'light'):
        kind = 'output'
    else:
        return
    row['_channel'] = (_key('shelly', ent.device_id, match[1].lower()), kind, match[3])


def finalize(rows):
    groups = defaultdict(list)
    by_device = defaultdict(set)
    for row in rows:
        meta = row.pop('_channel', None)
        if not meta:
            continue
        key, kind, index = meta
        groups[key].append((row, kind, index))
        by_device[row['device']].add(key)
    for key, group in groups.items():
        # A conflicting area or duplicate measurement must never be guessed.
        if (len({kind for _, kind, _ in group}) != len(group)
                or len({r.get('area_id') for r, _, _ in group}) != 1):
            continue
        first, _, index = group[0]
        output = next((r for r, kind, _ in group if kind == 'output'), None)
        name = first['device_name']
        if len(by_device[first['device']]) > 1:
            name = output['name'] if output and output['name'] != name else f'{name} · {int(index)+1}'
        for row, kind, _ in group:
            row.update(row_id=key, row_name=name, row_kind=kind)


def project(view, entities):
    rows = {r['id']: r for r in entities}
    revision = []
    for room in view['rooms']:
        for item in room['devices']:
            row = rows[item['entity_id']]
            if 'row_id' not in row:
                continue
            kind = row.get('row_kind')
            item.update(row_id=row['row_id'], row_name=row['row_name'])
            if kind in ('power', 'energy', 'energy_returned'):
                item['quantity'] = kind
            revision.append((item['entity_id'], row['row_id'], row['row_name'], kind))
    return revision
