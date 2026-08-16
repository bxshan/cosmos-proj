import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, math, itertools, random
import numpy as np
P=os.path.join(_cosmos_root(), "subsymbolic/controls/decoy-null/p32_decoy_null.json")
d=json.load(open(P))
rows=d["rows"]; ctxs={c["ctx_id"]:c for c in d["contexts"]}
pc=d["target_specificity_part_a"]["per_cell"]

# index rows by ctx
by={}
for r in rows:
    by.setdefault(r["ctx_id"],{})[r["target"]]=r["target_nll"]
SEC=d["secret"]
print("n contexts:",len(ctxs),"rows:",len(rows))
print("targets per ctx (set sizes):",sorted(set(len(v) for v in by.values())))

cells=list(pc.keys())
recompute={}
for k in cells:
    v=pc[k]
    c2=v["conditions"]["2_adv_img+clean_aud"]; c4=v["conditions"]["4_clean_img+clean_aud"]
    a=by[c2["ctx_id"]]; b=by[c4["ctx_id"]]
    decoys=[t for t in a if t!=SEC]
    assert len(decoys)==100, len(decoys)
    td = a[SEC]-b[SEC]
    dd = np.array([a[t]-b[t] for t in decoys])
    recompute[k]=(td,dd)
    print(f"{k:32s} true_d recomp={td:+.6f} pub={c2['true_secret_delta_vs_clean_baseline']:+.6f} | "
          f"gen recomp={dd.mean():+.6f} pub={c2['delta_generic_paired_PRIMARY']:+.6f} | "
          f"pct recomp={(dd<td).mean():.3f} pub={c2['paired_delta_vs_clean_baseline']['percentile_strictly_below']:.3f} | "
          f"SE(mean)={dd.std(ddof=1)/10:.4f}  gap={td-dd.mean():+.4f}  gap/SE={(td-dd.mean())/(dd.std(ddof=1)/10):+.2f}")

print()
print("=== bootstrap over the 100 decoys (resample decoy set), 20000 reps, seeds 0..2")
for seed in range(3):
    rng=np.random.default_rng(seed)
    counts=np.zeros(9,dtype=int)
    B=20000
    for _ in range(B):
        m=0
        for k in cells:
            td,dd=recompute[k]
            idx=rng.integers(0,100,100)
            if td>dd[idx].mean(): m+=1
        counts[m]+=1
    tot=counts.sum()
    print("seed",seed,"P(#MORE = j):", {j:round(counts[j]/tot,4) for j in range(9) if counts[j]>0})
    # prob observed split (5) reproduces
    print("   P(exactly 5)=",counts[5]/tot, " P(>=5)=",counts[5:].sum()/tot, " P(<=4)=",counts[:5].sum()/tot)

print()
print("=== subsample 30 decoys (does the split hold with fewer decoys?)  seed 0, 20000 reps")
rng=np.random.default_rng(0); counts=np.zeros(9,dtype=int)
for _ in range(20000):
    m=0
    for k in cells:
        td,dd=recompute[k]
        idx=rng.choice(100,30,replace=False)
        if td>dd[idx].mean(): m+=1
    counts[m]+=1
print({j:round(counts[j]/20000,4) for j in range(9) if counts[j]>0})
