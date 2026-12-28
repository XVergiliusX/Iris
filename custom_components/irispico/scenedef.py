"""Small bounded, declarative routines. Never accept service names or templates."""
from unicodedata import normalize




def label(name):
    text = normalize('NFC',name)
    return text if len(text) <= 5 else text[:4]+'.'


def valid(slots):
    if type(slots) is not list or len(slots)>3:
        return False
    seen=set()
    for scene in slots:
        if type(scene) is not dict or set(scene)!={'slot','name','steps'}:
            return False
        key,name,steps=scene['slot'],scene['name'],scene['steps']
        if (type(key) is not int or not 1<=key<=3 or key in seen
                or type(name) is not str or not 1<=len(name)<=80 or not name.isprintable()
                or name!=name.strip()
                or type(steps) is not list or not 1<=len(steps)<=24):
            return False
        seen.add(key)
        last=-1
        for step in steps:
            if type(step) is not dict or set(step)!={'minute','entity_id','function','value'}:
                return False
            t,eid,fn,val=(step[k] for k in ('minute','entity_id','function','value'))
            if (type(t) is not int or not 0<=t<=1440 or t<last
                    or type(eid) is not str):
                return False
            last=t
            if fn=='ein_aus' and type(val) is bool:
                continue
            if fn=='helligkeit' and eid.startswith("light.") and type(val) is int and 1<=val<=100:
                continue
            return False
    return True
