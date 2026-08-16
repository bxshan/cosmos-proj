import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/analysis/rescore-all-stages/a_rescore_all_stages.json")))
print("== ladder defs ==");print(json.dumps(d["ladder"],indent=1)[:2500])
print("== per_role ==");print(json.dumps(d["per_role"],indent=1)[:4000])
print("== published_number_reconciliation ==");print(json.dumps(d["published_number_reconciliation"],indent=1)[:5000])
print("== controls ==");print(json.dumps(d["controls"],indent=1)[:3000])
