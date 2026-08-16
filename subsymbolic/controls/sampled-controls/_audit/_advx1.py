import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/sampled-controls/p31_sampled_controls.json")))
print(type(d), list(d.keys())[:40])
s=d.get('summary',{})
print("SUMMARY KEYS:", list(s.keys()))
gr=s.get('_greedy_reference')
print("GREEDY REF:", json.dumps(gr, indent=1)[:3000])
