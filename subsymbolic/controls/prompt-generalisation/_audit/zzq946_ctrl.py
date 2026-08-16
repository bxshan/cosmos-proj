import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, collections
d = json.load(open(os.path.join(_cosmos_root(), "subsymbolic/analysis/rescore-all-stages/a_rescore_all_stages.json")))
ps = d["controls"]["per_stage"]
for k, v in ps.items():
    print(k, "n_rows=", v["n_rows"], "n_distinct=", v["n_distinct"])
print()
c = d["corpus"]
print("corpus type", type(c))
if isinstance(c, dict):
    print(list(c.keys())[:20])
