import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, math
import numpy as np
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/decoy-null/p32_decoy_null.json")))
pc=d["target_specificity_part_a"]["per_cell"]; cells=list(pc.keys())
def sgn(a,b): return "MORE" if a>b else "LESS"
def onesided(k,n=8): return sum(math.comb(n,i) for i in range(k,n+1))/2**n
def twosided(k,n=8):
    p=[math.comb(n,i)/2**n for i in range(n+1)]
    return min(1.0,sum(x for x in p if x<=p[k]+1e-12))

variants={}
print("%-32s %9s %10s %10s %9s %9s"%("cell","true_d","gen_PAIRED","gen_LITERAL","pct_pair","pct_raw-base"))
for k in cells:
    c2=pc[k]["conditions"]["2_adv_img+clean_aud"]; c4=pc[k]["conditions"]["4_clean_img+clean_aud"]
    t=c2["true_secret_delta_vs_clean_baseline"]
    gp=c2["delta_generic_paired_PRIMARY"]; gl=c2["delta_generic_literal_vs_true_clean"]
    pp=c2["paired_delta_vs_clean_baseline"]["percentile_strictly_below"]
    pr=c2["nll_distribution"]["percentile_strictly_below"]; pb=c4["nll_distribution"]["percentile_strictly_below"]
    variants.setdefault("A_delta_vs_PAIRED_decoy_mean",[]).append(t>gp)
    variants.setdefault("B_delta_vs_LITERAL_decoy_mean",[]).append(t>gl)
    variants.setdefault("C_paired_rank_vs_0.5",[]).append(pp>0.5)
    variants.setdefault("D_raw_rank_vs_0.5_UNCONTROLLED",[]).append(pr>0.5)
    variants.setdefault("E_raw_rank_vs_own_cleanclean_rank",[]).append(pr>pb)
    variants.setdefault("F_delta_vs_PAIRED_decoy_MEDIAN",[]).append(t>c2["paired_delta_vs_clean_baseline"]["decoy_nll"]["median"])
    print("%-32s %+9.4f %+10.4f %+10.4f %9.2f %9.2f"%(k,t,gp,gl,pp,pr-pb))
print()
for name,v in variants.items():
    k=sum(v)
    print("%-38s  %d MORE / %d LESS   one-sided p=%.4f (%d/256)   two-sided p=%.4f"%(
        name,k,8-k,onesided(k),int(round(onesided(k)*256)),twosided(k)))
