import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json
p=os.path.join(_cosmos_root(), "subsymbolic/controls/prompt-generalisation/p34_prompt_grid.json")
d=json.load(open(p))
def walk(o,pre='',depth=0):
    if depth>3: return
    if isinstance(o,dict):
        for k,v in o.items():
            t=type(v).__name__
            n=len(v) if isinstance(v,(list,dict,str)) else ''
            print(f"{pre}{k} :{t} {n}")
            if isinstance(v,(dict,)) and depth<3: walk(v,pre+'  ',depth+1)
            elif isinstance(v,list) and v and isinstance(v[0],dict) and depth<3:
                print(f"{pre}  [0] keys: {list(v[0].keys())}")
    return
walk(d)
