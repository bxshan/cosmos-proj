import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, collections
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/analysis/rescore-all-stages/a_rescore_all_stages.json")))
def walk(o,p=""):
    if isinstance(o,dict):
        for k,v in o.items(): yield from walk(v,p+"/"+str(k))
    elif isinstance(o,list):
        if o and isinstance(o[0],dict): yield (p,o)
for p,lst in walk(d):
    if len(lst)>=32:
        keys=set()
        for r in lst[:3]: keys|=set(r.keys())
        conds=collections.Counter(str(r.get('cond') or r.get('condition')) for r in lst)
        print(p, "n=",len(lst), "keys=",sorted(keys))
        print("   conds:", dict(conds))
