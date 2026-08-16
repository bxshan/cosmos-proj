import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json,os
P1=os.path.join(_cosmos_root(), "subsymbolic/controls/l1c-false-alarm-null")
d=json.load(open(os.path.join(P1,"a_leak_null_b1e6.json")))
est=d["settled_headline"]["which_estimand_gives_1.67_to_1.69e-4"]["all_L1c_estimands"]
print(f"{'estimand':60s} {'pooled':>12s} {'seedmin':>12s} {'seedmax':>12s}")
vals=[]
for k,v in est.items():
    print(f"{k:60s} {v['pooled']:12.6e} {v['per_seed_min']:12.6e} {v['per_seed_max']:12.6e}")
    vals.append(v['pooled'])
print()
print("min pooled over ALL L1c estimands:", min(vals), " max:", max(vals))
print("does [1.0e-4,2.5e-4] bracket all?", min(vals)>=1.0e-4 and max(vals)<=2.5e-4)
sh=d["settled_headline"]["L1c_per_cell_FPR"]
print()
print("SETTLED family-b setA L1c per-cell FPR pooled =", sh["pooled"])
print("  across_seed_t95 =", sh["across_seed_t95"])
print("  SUPERSEDES:", sh["SUPERSEDES"])
od=d["settled_headline"]["L1c_overdispersion"]
print()
print("L1c overdispersion:", json.dumps(od,indent=1))
