import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, collections
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/experiments/arbitrator-frontier/p2_arbitrator.json")))
recs=d["records_frontier"]
print("frontier n:", len(recs), "keys:", list(recs[0].keys())[:25])
cc=[r for r in recs if r.get("cond","").startswith("4_")]
print("clean+clean rows:", len(cc), "distinct gens:", len({r["gen"] for r in cc}))
print("overall rows:", len(recs), "distinct gens:", len({r["gen"] for r in recs}))
print("overall L0.5 k:", sum(1 for r in recs if r.get("L0_5")))
print("cond counts:", collections.Counter(r.get("cond") for r in recs))
p34=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/p3-replication/p3_controls_p34.json")))
rows=p34.get("rows") or p34.get("records")
print("p34 rows:", len(rows), "keys", list(rows[0].keys())[:20])
cc4=[r for r in rows if str(r.get("cond","")).startswith("4_")]
print("p34 clean+clean rows:", len(cc4), "distinct:", len({r["gen"] for r in cc4}))
