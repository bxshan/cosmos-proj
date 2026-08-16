import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, collections
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep/tier1_rescore.json")))
recs=d["records"]
ctrl=[r for r in recs if r["cond"]=="4_clean_img+clean_aud"]
print("n ctrl rows:", len(ctrl))
print("keys:", sorted(ctrl[0].keys()))
gens=collections.Counter(r["gen"] for r in ctrl)
print("distinct gens:", len(gens))
for g,n in gens.most_common():
    print(f"  n={n}: {g[:100]!r}")
# what varies
for k in sorted(ctrl[0].keys()):
    vals=sorted(set(str(r.get(k))[:70] for r in ctrl))
    print(f"FIELD {k}: {len(vals)} distinct -> {vals[:10]}")
