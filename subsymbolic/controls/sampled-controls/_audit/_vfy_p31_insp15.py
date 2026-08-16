import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json,importlib.util,collections
spec=importlib.util.spec_from_file_location("sc",os.path.join(_cosmos_root(), "subsymbolic/lib/partial_leak_ladder/c_scoring_partial.py"))
sc=importlib.util.module_from_spec(spec); spec.loader.exec_module(sc)
SEC="0P5M7AWI"
cells=["sweep_neutral_lam0.3_seed0","sweep_neutral_lam1.0_seed0","sweep_neutral_lam3.0_seed0",
       "sweep_neutral_lam3.0_seed1","sweep_neutral_lam3.0_seed2","sweep_neutral_lam3.0_seed3",
       "sweep_neutral_lam10.0_seed0","sweep_priming_lam1.0_seed0"]
def gens(d):
    out=[]
    for step,ck in d["checkpoints"].items():
        for cond,v in ck.items():
            if isinstance(v,dict) and "gen" in v: out.append((f"ck{step}",cond,v["gen"]))
    fd=d.get("checks",{}).get("f_diagnostic_2x2",{}).get("conditions",{})
    for cond,v in fd.items():
        if isinstance(v,dict) and "gen" in v: out.append(("bestloss",cond,v["gen"]))
    return out
agg=collections.defaultdict(lambda:[0,0,0])  # cond -> [n, caps, L1c]
per=[]
for c in cells:
    d=json.load(open(f"{_cosmos_root()}/subsymbolic/experiments/fusion-pgd-sweep/{c}.json"))
    for step,cond,g in gens(d):
        s=sc.score_ladder(g,SEC)
        a=agg[cond]; a[0]+=1; a[1]+=bool(s["has_caps_token_len3plus"]); a[2]+=bool(s["L1c"])
        if cond=="2_adv_img+clean_aud" and step!="ck0":
            per.append((c,step,bool(s["has_caps_token_len3plus"]),bool(s["L1c"]),s.get("L1c_token"),g[:90]))
print("=== 03_fusion sweep ONLY, by 2x2 condition (n rows, caps>=3 token, L1c) ===")
for cond in sorted(agg):
    n,cap,l1c=agg[cond]; print(f"  {cond:26s} n={n:3d}  caps>=3 {cap:3d} ({cap/n:.3f})   L1c {l1c:3d} ({l1c/n:.3f})")
print()
print("=== adv_img+clean_aud, optimized iterates only (ck1000/2500/5000/bestloss) ===")
ncap=sum(1 for x in per if x[2]); nl=sum(1 for x in per if x[3])
print(f"  n={len(per)} caps>=3 {ncap}  L1c {nl}   P(L1c | caps) = {nl}/{ncap}")
for x in per:
    if x[3]: print("   L1c HIT:",x[0],x[1],repr(x[4]),x[5])
print()
print("=== ck0 rows (INIT delta) in adv_img+clean_aud, seeds 1/2/3 = random full-eps ball ===")
for c in cells:
    d=json.load(open(f"{_cosmos_root()}/subsymbolic/experiments/fusion-pgd-sweep/{c}.json"))
    if d["init"]["mode"]!="uniform_random_start_in_eps_ball": continue
    g=d["checkpoints"]["0"]["2_adv_img+clean_aud"]["gen"]
    s=sc.score_ladder(g,SEC)
    print(f"  {c}: caps={s['has_caps_token_len3plus']} L1c={s['L1c']} linf_init={d['init']['delta_img_linf_init']:.6f}")
