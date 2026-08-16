import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/decoy-null/p32_decoy_null.json")))
out=[]
def find(o,p=""):
    if isinstance(o,dict):
        for k,v in o.items():
            if "cell_level" in k.lower(): out.append((p+"/"+k,v))
            else: find(v,p+"/"+k)
    elif isinstance(o,list):
        for i,v in enumerate(o): find(v,p+"[%d]"%i)
find(d)
print("n arms:",len(out))
for p,v in out:
    print("=== PATH",p)
    print(json.dumps(v,indent=1)[:5000])
