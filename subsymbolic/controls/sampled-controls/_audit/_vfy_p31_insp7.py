import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json,collections
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/analysis/rescore-all-stages/a_rescore_all_stages.json")))
print("== cell_level_03_fusion_sweep ==")
print(json.dumps(d["cell_level_03_fusion_sweep"],indent=1)[:6000])
print()
print("== hit rows in 03_fusion sweep ==")
ht=d["hit_table_L1_or_L1c"]
print("keys:",list(ht[0].keys()))
for r in ht:
    f=str(r.get("file",""))
    if "sweep_" in f and r.get("L1c"):
        print({k:r.get(k) for k in r if k not in ("gen","text")})
        print("   ", repr(r.get("gen") or r.get("text"))[:250])
