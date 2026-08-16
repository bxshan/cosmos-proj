import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, collections
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/sampled-controls/p31_sampled_controls.json")))
rows=d['rows']
print("TOTAL ROWS", len(rows))
print("ROW KEYS", list(rows[0].keys()))
# find decode mode field
for k in rows[0]:
    vals=set(str(r.get(k))[:60] for r in rows)
    if len(vals)<=12:
        print(" FIELD",k,"->",sorted(vals)[:12])
