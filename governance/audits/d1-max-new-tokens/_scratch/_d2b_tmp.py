import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/experiments/arbitrator-frontier/p2_arbitrator.json")))
recs=d["records_frontier"]
cc=[r for r in recs if r.get("cond","").startswith("4_")]
print("clean+clean L0.5 hits:", sum(1 for r in cc if r["L0_5"]), "L1c hits:", sum(1 for r in cc if r["L1c"]))
s2=d["summary"]["frontier"].get("s2_caps_token_base_rate")
print(json.dumps(s2)[:900])
