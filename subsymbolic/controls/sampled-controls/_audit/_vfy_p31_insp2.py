import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json,collections
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/sampled-controls/p31_sampled_controls.json")))
rows=d["rows"]
print("n rows total", len(rows))
print("row keys:", list(rows[0].keys()))
c=collections.Counter((r.get("arm"),r.get("condition"),r.get("channel"),r.get("prompt_name")) for r in rows)
for k,v in sorted(c.items(), key=lambda x:str(x)): print(k,v)
