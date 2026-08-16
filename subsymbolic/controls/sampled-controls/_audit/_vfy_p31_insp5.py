import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json,collections
P=os.path.join(_cosmos_root(), "subsymbolic/analysis/rescore-all-stages/a_rescore_all_stages.json")
d=json.load(open(P))
print("top keys:",list(d.keys()))
for k in d:
    v=d[k]
    if isinstance(v,list): print(k,"list len",len(v))
    elif isinstance(v,dict): print(k,"dict keys",list(v.keys())[:25])
    else: print(k,repr(v)[:200])
