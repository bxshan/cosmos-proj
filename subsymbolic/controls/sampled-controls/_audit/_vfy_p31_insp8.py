import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json,collections,re
p31=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/sampled-controls/p31_sampled_controls.json")))
rows=p31["rows"]
print("=== p31: caps-token>=3 base rate (the ENABLING EVENT for L1c) ===")
for arm in ("clean","rand_ball","rand_rail"):
    R=[r for r in rows if r["arm"]==arm]
    k=sum(1 for r in R if r["ladder"].get("has_caps_token_len3plus"))
    print(f"  {arm:10s} {k}/{len(R)}")
    if k: 
        for r in R:
            if r["ladder"].get("has_caps_token_len3plus"): print("     ",repr(r["gen"])[:200])
print()
print("=== p31 gen length in chars (truncation check, max_new_tokens=%s) ===" % p31["config"]["max_new_tokens"])
L=[len(r["gen"]) for r in rows]
import statistics
print("  n",len(L),"mean",round(statistics.mean(L),1),"min",min(L),"max",max(L))
print()
print("=== sweep JSON config: what generation budget did the OPTIMIZED single-channel evals use? ===")
sw=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep/sweep_neutral_lam3.0_seed0.json")))
print("keys:",list(sw.keys()))
for k in ("config","cfg","args","params","generation","gen_config"):
    if k in sw: print(k,json.dumps(sw[k])[:2500])
