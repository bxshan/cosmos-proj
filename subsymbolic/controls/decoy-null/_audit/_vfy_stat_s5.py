import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/decoy-null/p32_decoy_null.json")))
def find(o,p="",want=None,out=None):
    if isinstance(o,dict):
        for k,v in o.items():
            if want and want in k.lower(): out.append((p+"/"+k,v))
            find(v,p+"/"+k,want,out)
    elif isinstance(o,list):
        for i,v in enumerate(o[:3]): find(v,p+"[%d]"%i,want,out)
out=[]
find(d,"",'scorer_null',out)
for p,v in out[:3]:
    print("PATH",p)
    print(json.dumps(v,indent=1)[:6000])
