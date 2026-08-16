import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json,math
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/l1c-false-alarm-null/a_leak_null_b1e6.json")))
out=[]
def find(o,p=""):
    if isinstance(o,dict):
        for k,v in o.items():
            if isinstance(v,(int,float)) and not isinstance(v,bool) and abs(v-0.04589375)<1e-9:
                out.append(p+"/"+k)
            find(v,p+"/"+k)
    elif isinstance(o,list):
        for i,v in enumerate(o): find(v,p+"[%d]"%i)
find(d)
print("paths with 0.04589375:",len(out))
for p in out[:6]: print(" ",p)
# top level keys
print("TOP:",list(d.keys()))
for k in d:
    if k in ("provenance","config","meta","params"):
        print("##",k); print(json.dumps(d[k],indent=1)[:2500])
