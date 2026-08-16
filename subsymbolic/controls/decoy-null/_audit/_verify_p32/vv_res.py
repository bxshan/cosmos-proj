import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/analysis/rescore-all-stages/a_rescore_all_stages.json")))
def top(o,p="",depth=0):
    if depth>1: return
    if isinstance(o,dict):
        for k,v in o.items():
            print(" "*depth+p+"/"+k, type(v).__name__, len(v) if hasattr(v,"__len__") else v)
            top(v,p+"/"+k,depth+1)
top(d)
