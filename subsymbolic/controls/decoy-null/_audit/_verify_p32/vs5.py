import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json,os
P1=os.path.join(_cosmos_root(), "subsymbolic/controls/l1c-false-alarm-null")
d=json.load(open(os.path.join(P1,"a_leak_null_b1e6.json")))
print("=== settled_headline ===")
print(json.dumps(d["settled_headline"],indent=1)[:4000])
print()
print("=== families ===", d["families"])
print()
r=d["results"]
print("results type",type(r).__name__, list(r)[:10] if isinstance(r,dict) else len(r))
