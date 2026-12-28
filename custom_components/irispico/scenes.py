"""Server-timed, device-bound routines for paired Iris clients."""
import asyncio
from copy import deepcopy
from dataclasses import dataclass, field
import secrets
from time import monotonic

import probatio
from homeassistant.components import websocket_api
from homeassistant.const import EVENT_HOMEASSISTANT_STOP
from homeassistant.core import callback

from . import pairing as p, control, scenedef

_KEY='irispico.scenes'


@dataclass
class Run:
    scene: dict
    revision: str
    scale: int
    run_id: str = field(default_factory=lambda:secrets.token_hex(16))
    start: float = field(default_factory=monotonic)
    done: int = 0
    status: str = 'running'
    timer: object = None
    stamps: dict = field(default_factory=dict)

    def finish(self, status):
        if self.timer is not None:
            self.timer.cancel()
            self.timer=None
        self.status=status

    def summary(self):
        return dict(run_id=self.run_id,slot=self.scene['slot'],status=self.status,
                    completed=self.done,total=len(self.scene['steps']),fast=self.scale!=1)


def _options(targets):
    return {eid: [f for f in ('ein_aus', 'helligkeit') if f in row['allow']]
            for eid, row in targets.items() if row['scene'] and not row['missing']}


def _allowed(scene,options):
    return all(s['function'] in options.get(s['entity_id'],()) for s in scene['steps'])


def _stamp(hass,eid):
    state=hass.states.get(eid)
    if not state or state.state not in ('on','off'):
        raise p._forbidden()
    return (state.state, state.attributes.get('brightness'), state.attributes.get('color_mode'),
            state.attributes.get('color_temp_kelvin'), state.attributes.get('rgb_color'))


def _bindings(scene,targets):
    return {s['entity_id']: [targets[s['entity_id']]['identity'], targets[s['entity_id']]['area_id']]
            for s in scene['steps']}


class Scenes:
    def __init__(self,pair):
        self.pair=pair
        self.hass=pair.hass
        self.runs={}
        self.closed=False

    @callback
    def close(self,event):
        self.closed=True
        for run in self.runs.values():
            run.finish('stopped')
        self.runs.clear()

    def active(self,did):
        run=self.runs.get(did)
        return run if run and run.status=='running' else None

    def interrupt(self,devices):
        for run in self.runs.values():
            if run.status=='running' and devices.intersection(run.stamps):
                run.finish('manual')

    def cancel(self, did, reason='changed'):
        run = self.active(did)
        if run:
            run.finish(reason)

    def check(self,device):
        entry, rev, targets = control._scope(self.hass, device)
        stored = entry.options.get('scenes', {}).get(device['id'], {})
        slots = stored.get('slots', [])
        bindings = stored.get('bindings', {})
        options = _options(targets)
        valid = [s for s in slots if _allowed(s, options) and
                 bindings.get(str(s['slot'])) == _bindings(s, targets)]
        return entry, rev, options, targets, slots, valid

    def inspect(self,device,admin=False):
        entry,revision,options,targets,slots,valid=self.check(device)
        did=device['id']
        run=self.runs.get(did)
        if run and run.status=='running' and revision!=run.revision:
            run.finish('changed')
        response=dict(ok=True,version=1,revision=revision,
                      slots=[dict(slot=s['slot'],name=s['name'],label=scenedef.label(s['name']))
                             for s in valid],
                      run=run.summary() if run else None)
        if admin:
            problems = {}
            for scene in slots:
                if scene in valid:
                    continue
                reasons = []
                for step in scene['steps']:
                    eid = step['entity_id']
                    target = targets.get(eid)
                    if not target:
                        reason = 'Gerät fehlt oder ist im Display ausgeblendet'
                    elif target['missing']:
                        reason = 'Gerät vorübergehend nicht verfügbar'
                    elif not target['scene']:
                        reason = 'Ein/Aus oder Szene fehlt unter Schreibrechte'
                    elif step['function'] not in options.get(eid, []):
                        reason = 'Helligkeit fehlt in Anzeige oder Schreibrechten'
                    else:
                        continue
                    message = f'{eid} · {reason}'
                    if message not in reasons:
                        reasons.append(message)
                problems[str(scene['slot'])] = reasons or [
                    'Gerät oder HA-Bereich geändert. Ziele prüfen und die Zuordnung erneut speichern.']
            response.update(options=options,scenes=deepcopy(slots),problems=problems)
        return response

    async def dispatch(self,raw,*,token=None,admin_id=None):
        pair=self.pair
        admin=admin_id is not None
        action=raw.get('action')
        if type(action) is not str:
            raise p._invalid()
        keys={'get':set(),'start':{'revision','slot','fast' if admin else 'ticket'},
              'stop':{'run_id'}}
        if admin:
            keys['save']={'revision','scenes'}
        if action not in keys or set(raw)!=keys[action]|{'action'}:
            raise p._invalid()
        if action=='start' and pair.lock.locked():
            raise p._Failure('busy','Steuerung belegt.',409)
        async with pair._operation():
            if self.closed:
                raise p._busy()
            if admin:
                pair.admin_requests.take(monotonic())
                device=(await pair._load()).get(admin_id)
                if not device or admin_id in pair.blocked or not pair._display(device['entry_id']):
                    raise p._forbidden()
            else:
                pair.reads.take(monotonic())
                device=await pair.authenticate(token, https=True)
            did=device['id']
            if action=='get':
                return self.inspect(device,admin)
            if action=='stop':
                run=self.active(did)
                if not run or raw['run_id']!=run.run_id:
                    raise p._Failure('not_running','Dieser Ablauf ist nicht mehr aktiv.',409)
                run.finish('stopped')
                return self.inspect(device,admin)
            entry,revision,options,targets,_,valid=self.check(device)
            if revision!=raw['revision'] or self.active(did):
                raise p._Failure('conflict','Stand geändert oder Szene aktiv. Neu laden.',409)
            if action=='save':
                slots=raw['scenes']
                if not scenedef.valid(slots):
                    raise p._Failure('invalid_scene','Name, Ziel und Minutenfolge prüfen.',422)
                if any(not _allowed(s,options) for s in slots):
                    raise p._forbidden()
                saved = {k:v for k,v in entry.options.get('scenes',{}).items() if k in pair.devices}
                saved[did] = dict(slots=deepcopy(sorted(slots,key=lambda s:s['slot'])),
                                  bindings={str(s['slot']):_bindings(s, targets) for s in slots})
                pair.tickets.pop(did,None)
                self.hass.config_entries.async_update_entry(entry, options={**entry.options,'scenes':saved})
                if entry.options.get('scenes') != saved:
                    raise p._storage_error()
                self.runs.pop(did,None)
                return self.inspect(device,True)
            pair.writes.take(monotonic())
            if type(raw['slot']) is not int or type(raw.get('fast',False)) is not bool:
                raise p._invalid()
            if not admin:
                saved=pair.tickets.pop(did,None)
                ticket=raw['ticket']
                if (type(ticket) is not str or not ticket.isascii() or not saved
                        or not secrets.compare_digest(ticket,saved[0])
                        or saved[2]<=monotonic() or saved[1]!=revision):
                    raise p._Failure('stale_ticket','Einmalfreigabe neu abrufen.',409)
            scene=next((s for s in valid if s['slot']==raw['slot']),None)
            if not scene or not _allowed(scene,options):
                raise p._forbidden()
            members={s['entity_id'] for s in scene['steps']}
            if any(r.status=='running' and members.intersection(r.stamps) for r in self.runs.values()):
                raise p._Failure('busy','Gerät bereits in einer laufenden Szene.',409)
            run=Run(deepcopy(scene),revision,180 if admin and raw['fast'] else 1)
            run.stamps={eid:_stamp(self.hass,eid) for eid in members}
            self.runs[did]=run
            self.schedule(did,run)
            return self.inspect(device,admin)

    def schedule(self,did,run):
        when=run.start+run.scene['steps'][run.done]['minute']*60/run.scale
        def wake():
            run.timer=None
            if not self.closed and self.active(did) is run:
                self.hass.async_create_task(self.step(did,run,when))
        run.timer=asyncio.get_running_loop().call_later(max(0,when-monotonic()),wake)

    async def step(self,did,run,when):
        if self.closed or self.active(did) is not run:
            return
        try:
            async with self.pair._operation():
                if self.active(did) is not run:
                    return
                device=(await self.pair._load()).get(did)
                if not device or did in self.pair.blocked or not self.pair._display(device['entry_id']):
                    run.finish('revoked')
                    return
                step=run.scene['steps'][run.done]
                eid,fn,value=step['entity_id'],step['function'],step['value']
                _,rev,options,_,_,valid=self.check(device)
                if (self.closed or self.active(did) is not run or rev!=run.revision
                        or run.scene not in valid or monotonic()-when>5):
                    run.finish('changed')
                    return
                if any(_stamp(self.hass,e)!=stamp for e,stamp in run.stamps.items()):
                    run.finish('manual')
                    return
                if not control._confirmed(self.hass,eid,fn,value):
                    service, params = control._params({'min':1, 'max':100},fn,value)
                    if not await control.apply(self.hass,eid,fn,value,service,params):
                        run.finish('unconfirmed')
                        return
                if self.closed or self.active(did) is not run:
                    return
                run.stamps[eid]=_stamp(self.hass,eid)
                run.done+=1
                if run.done==len(run.scene['steps']):
                    run.finish('completed')
                elif self.active(did) is run:
                    self.schedule(did,run)
        except Exception:
            run.finish('unconfirmed')


@websocket_api.websocket_command({
    probatio.Required('type'):'irispico/pair/scenes',
    probatio.Required('device_id'):str,
    probatio.Required('request'):dict,
})
@websocket_api.require_admin
@websocket_api.async_response
async def _admin(hass,connection,msg):
    try:
        result=await hass.data[_KEY].dispatch(msg['request'],admin_id=msg['device_id'])
    except p._Failure as err:
        connection.send_error(msg['id'],err.code,str(err))
    except Exception:
        connection.send_error(msg['id'],'unknown','Szenenstand nicht bestätigt.')
    else:
        connection.send_result(msg['id'],result)


@callback
def register(hass):
    if _KEY in hass.data:
        return
    pair=hass.data[p._DATA]
    state=hass.data[_KEY]=Scenes(pair)
    hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP,state.close)
    pair.scenes=state
    websocket_api.async_register_command(hass,_admin)
