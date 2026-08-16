import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/l1c-false-alarm-null/a_leak_null_b1e6.json")))
hits=[]
def walk(o,p=""):
    if isinstance(o,dict):
        if o.get("value")==0.04589375: hits.append((p,o))
        for k,v in o.items(): walk(v,p+"/"+k)
    elif isinstance(o,list):
        for i,v in enumerate(o): walk(v,p+"[%d]"%i)
walk(d)
print("n hits",len(hits))
for p,o in hits[:3]:
    print("PATH",p)
    print(json.dumps(o,indent=1)[:2500])
