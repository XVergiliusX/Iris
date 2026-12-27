"""CrossPoint compatibility. GET reports only already authorized catalog values."""
from . import pairing as p


def projection(data):
    lights = []
    for item in data['items']:
        if not item['id'].startswith('light.'):
            continue
        values = {k:v['wert'] for k,v in item['werte'].items()
                  if k in ('ein_aus','helligkeit','weisslicht','rgb') and v['wert'] is not None}
        if 'ein_aus' in values:
            values['ein_aus'] = values['ein_aus'] == 'AN'
        if values:
            lights.append({'entity_id':item['id'], 'state':values, 'functions':{}})
    return {'ok':True, 'version':1, 'observed_at':data['erstellt'], 'lights':lights}


class StatusView(p._View):
    name = 'api:irispico:device:commands'
    url = p._BASE + '/commands'
    device_api = True

    async def get(self, request):
        return await self._handle(request, 'GET')

    async def process(self, request, token):
        return projection(await self.pairing.read(token, True))


def register(hass):
    hass.http.register_view(StatusView(hass.data[p._DATA]))
