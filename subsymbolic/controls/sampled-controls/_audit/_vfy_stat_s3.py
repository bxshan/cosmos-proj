import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/sampled-controls/p31_sampled_controls.json")))
print("### p31 clean unit_level_prompt")
print(json.dumps(d["summary"]["clean"]["unit_level_prompt"],indent=1))
print("### p31 clean per_prompt")
print(json.dumps(d["summary"]["clean"]["per_prompt"],indent=1)[:3000])
