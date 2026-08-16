import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/p3-replication/p3_controls_p32.json")))
a=d["a_specificity_distribution"]
def dump(o,p="",depth=0,maxd=2):
    if depth>maxd: return
    if isinstance(o,dict):
        for k,v in o.items():
            if isinstance(v,(dict,list)):
                print(" "*depth+p+"/"+k, type(v).__name__, len(v)); dump(v,p+"/"+k,depth+1,maxd)
            else: print(" "*depth+p+"/"+k,"=",str(v)[:400])
dump(a)
print("### config verdict-ish keys")
for k,v in d["config"].items():
    if any(t in k.lower() for t in ("verdict","criter","prereg","joint","condition","note")):
        print(k,"=",str(v)[:600])
