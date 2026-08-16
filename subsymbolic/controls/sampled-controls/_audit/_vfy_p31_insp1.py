import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json,sys
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/sampled-controls/p31_sampled_controls.json")))
print("== task ==", d["task"])
print("== prereg ==", json.dumps(d["prereg"])[:3000])
print("== config ==", json.dumps(d["config"], indent=1)[:6000])
print("== summary keys ==", list(d["summary"].keys()) if isinstance(d["summary"],dict) else type(d["summary"]))
print("== verdicts ==", json.dumps(d["verdicts"], indent=1)[:12000])
