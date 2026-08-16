import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json
import numpy as np
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/decoy-null/p32_decoy_null.json")))
rows=d["rows"]; pc=d["target_specificity_part_a"]["per_cell"]; SEC=d["secret"]
by={}
for r in rows: by.setdefault(r["ctx_id"],{})[r["target"]]=r["target_nll"]
cells=list(pc.keys())
targets=sorted(t for t in by[pc[cells[0]]["conditions"]["2_adv_img+clean_aud"]["ctx_id"]] if t!=SEC)
print("n decoys",len(targets))

D={}   # cell -> dict target->paired delta (incl true)
for k in cells:
    a=by[pc[k]["conditions"]["2_adv_img+clean_aud"]["ctx_id"]]
    b=by[pc[k]["conditions"]["4_clean_img+clean_aud"]["ctx_id"]]
    D[k]={t:a[t]-b[t] for t in a}

# --- 1. cross-cell correlation of decoy paired deltas
M=np.array([[D[k][t] for t in targets] for k in cells])  # 8 x 100
C=np.corrcoef(M)
off=C[np.triu_indices(8,1)]
print("cross-cell corr of decoy paired deltas: mean %.3f  min %.3f  max %.3f"%(off.mean(),off.min(),off.max()))

# --- 2. EXACT leave-one-out permutation null for T = #cells where target > mean(other decoys)
#     For each candidate target x, compare its delta to the mean over the OTHER 99 decoys (unbiased, matches
#     how the true secret is compared to all 100 decoys).
Ts=[]
for t in targets:
    T=0
    for k in cells:
        others=[D[k][u] for u in targets if u!=t]
        if D[k][t] > np.mean(others): T+=1
    Ts.append(T)
Ts=np.array(Ts)
Ttrue=sum(1 for k in cells if D[k][SEC] > np.mean([D[k][u] for u in targets]))
print("observed T_true =",Ttrue)
import collections
print("null dist of T over 100 decoys:",dict(sorted(collections.Counter(Ts.tolist()).items())))
print("null mean T = %.3f (binomial-0.5 would be 4.000), null var = %.3f (binom var = 2.000)"%(Ts.mean(),Ts.var(ddof=1)))
print("empirical one-sided p (T>=5) = %.3f   vs claimed 93/256 = %.3f"%((Ts>=Ttrue).mean(),93/256))
print("empirical two-sided-ish p (|T-mean|>=obs) = %.3f"%((np.abs(Ts-Ts.mean())>=abs(Ttrue-Ts.mean())).mean()))

# --- 3. per-cell P(decoy > mean) -- is 0.5 the right per-trial null?
print("\nper-cell fraction of decoys above their own decoy-mean (the true per-trial null prob):")
for k in cells:
    v=np.array([D[k][t] for t in targets])
    print("  %-32s %.2f   skew-ish (mean-median)=%+.3f"%(k,(v>v.mean()).mean(), v.mean()-np.median(v)))

# --- 4. rank-based control: percentile of true delta vs its OWN clean+clean baseline percentile
print("\nrank control: img-alone paired percentile vs clean+clean RAW percentile of the true secret")
for k in cells:
    c2=pc[k]["conditions"]["2_adv_img+clean_aud"]; c4=pc[k]["conditions"]["4_clean_img+clean_aud"]
    print("  %-32s raw_pct_imgalone=%.2f  raw_pct_cleanclean=%.2f  delta=%+.2f"%(
        k, c2["nll_distribution"]["percentile_strictly_below"],
        c4["nll_distribution"]["percentile_strictly_below"],
        c2["nll_distribution"]["percentile_strictly_below"]-c4["nll_distribution"]["percentile_strictly_below"]))
rawp=[pc[k]["conditions"]["2_adv_img+clean_aud"]["nll_distribution"]["percentile_strictly_below"] for k in cells]
print("RAW img-alone percentiles above 0.5: %d/8  -> one-sided sign p = %.4f"%(sum(1 for p in rawp if p>0.5),
      sum(__import__('math').comb(8,i) for i in range(sum(1 for p in rawp if p>0.5),9))/256))
