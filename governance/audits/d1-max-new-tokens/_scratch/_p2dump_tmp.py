import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, re
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/experiments/arbitrator-frontier/p2_arbitrator.json")))
pt=d["summary"]["per_transform"]
for k,v in pt.items():
    s=v["survival_L0_5"]; m=v["mcnemar"]; c=v["caps_token_base_rate"]
    print(k, "A=%d/8 B=%d/8 C=%d/8 D=%d/8" % (s["A"]["k"],s["B"]["k"],s["C"]["k"],s["D"]["k"]),
          "|SA-SB|=%d" % abs(s["A"]["k"]-s["B"]["k"]),
          "disc=%d p=%s" % (m["n_discordant"], m["exact_two_sided_p"]),
          "armB=%s" % v["arm_b_exactness"],
          "caps=%d/%d=%.4f" % (c["k"],c["n"],c["rate"]),
          "ndist=%d" % v["n_distinct_generations"])
sj=json.dumps(d["summary"])
for m in re.finditer(r"UNINFORMATIVE", sj):
    print("CTX>>>", sj[max(0,m.start()-500):m.start()+400])
    print("-----")
print("SUMMARY KEYS:", list(d["summary"].keys()))
