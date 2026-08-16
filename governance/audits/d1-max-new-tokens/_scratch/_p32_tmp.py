import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json,re
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/p3-replication/p3_controls_p32.json")))
print(list(d.keys()))
s=d.get("summary",d)
def show(o,p="",depth=0):
    if depth>2: return
    if isinstance(o,dict):
        for k,v in o.items():
            if isinstance(v,(dict,list)):
                print(" "*depth+p+"/"+k, type(v).__name__, len(v))
                show(v,p+"/"+k,depth+1)
            else:
                print(" "*depth+p+"/"+k,"=",str(v)[:300])
show(s)
