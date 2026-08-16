import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json,re
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep/tier1_rescore.json")))
def walk(o,path=""):
    if isinstance(o,dict):
        for k,v in o.items(): yield from walk(v,path+"/"+k)
    elif isinstance(o,list):
        for i,v in enumerate(o): yield from walk(v,path+"/[%d]"%i)
    else:
        yield path,o
for p,v in walk(d):
    if isinstance(v,str) and ("AWILOS" in v or "AWIROS" in v):
        print(p,"->",repr(v)[:400])
