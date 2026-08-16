import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, statistics as st
from collections import defaultdict
P=os.path.join(_cosmos_root(), "")
d=json.load(open(P+"subsymbolic/experiments/arbitrator-run/p2_arbitrator.json"))
fr=d["records_frontier"]
print("frontier keys:",list(fr[0].keys()))
for x in fr:
    print("  %-24s eps=%-5s nll=%.4f emit=%s" % (x["cell"],x.get("eps_level",x.get("eps")),x["target_nll"],x["emit"]))
print(json.dumps(d["summary"]["frontier"],indent=1)[:1500])
