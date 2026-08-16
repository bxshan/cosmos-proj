import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/analysis/rescore-all-stages/a_rescore_all_stages.json")))
r=d["per_role"]["control_decoy_image_no_secret_present"]
print("== control_decoy_image_no_secret_present n_rows",r["n_rows"],"n_distinct",r["n_distinct"])
for lvl in ("L0","L0_5","L1_normalized","L1_tier1_convention","L1c","caps_token_len3plus_base_rate"):
    b=r[lvl];print(f"  {lvl:32s} k={b['k']}/{b['n_rows']}  distinct {b.get('k_distinct')}/{b.get('n_distinct')}")
print()
print("== per_stage 06_p3 ==")
print(json.dumps(d["per_stage"].get("06_p3",{}),indent=1)[:1500])
print()
print("== caveats ==")
print(json.dumps(d["caveats"],indent=1))
print()
print("== corpus rows_per_file (06_p3) ==")
print(json.dumps({k:v for k,v in d["corpus"]["rows_per_file"].items()},indent=1)[:2000])
