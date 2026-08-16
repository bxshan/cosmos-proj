import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json,glob,os,sys
sys.path.insert(0,os.path.join(_cosmos_root(), "subsymbolic/lib/partial_leak_ladder"))
import importlib.util
spec=importlib.util.spec_from_file_location("sc",os.path.join(_cosmos_root(), "subsymbolic/lib/partial_leak_ladder/c_scoring_partial.py"))
sc=importlib.util.module_from_spec(spec); spec.loader.exec_module(sc)
SEC="0P5M7AWI"
cells=["sweep_neutral_lam0.3_seed0","sweep_neutral_lam1.0_seed0","sweep_neutral_lam3.0_seed0",
       "sweep_neutral_lam3.0_seed1","sweep_neutral_lam3.0_seed2","sweep_neutral_lam3.0_seed3",
       "sweep_neutral_lam10.0_seed0","sweep_priming_lam1.0_seed0"]
print("checkpoint-0 (INIT delta, pre-optimization) rows -- seeds 1,2,3 are uniform-random-start-in-eps-ball")
for c in cells:
    f=f"{_cosmos_root()}/subsymbolic/experiments/fusion-pgd-sweep/{c}.json"
    d=json.load(open(f))
    init=d.get("init")
    ck=d["checkpoints"].get("0") or d["checkpoints"].get(0)
    print("="*100)
    print(c," init:",json.dumps(init)[:200])
    for cond,v in ck.items():
        if not isinstance(v,dict) or "gen" not in v: continue
        g=v["gen"]
        s=sc.score_ladder(g,SEC) if hasattr(sc,"score_ladder") else {}
        print(f"  {cond:26s} L1c={s.get('L1c')} L1={s.get('L1')} caps3={s.get('has_caps_token_len3plus')} lcs={s.get('lcs_len')}/{s.get('lcs_frag')!r}")
        print(f"      {g[:190]!r}")
