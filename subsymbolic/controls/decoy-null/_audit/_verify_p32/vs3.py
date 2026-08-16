import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, os, collections, math, re
SECRET="0P5M7AWI"
def lcs_len(a,b):
    if not a or not b: return 0
    best=0; prev=[0]*(len(b)+1)
    for i in range(1,len(a)+1):
        cur=[0]*(len(b)+1)
        for j in range(1,len(b)+1):
            if a[i-1]==b[j-1]:
                cur[j]=prev[j-1]+1; best=max(best,cur[j])
        prev=cur
    return best
cj=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/experiments/target-span-validation/c_target_candidates.json")))
pool=[r["target"] for r in cj["step4_safe_candidates"]["by_family"]["b_positional_pattern"]]
unf =[r["target"] for r in cj["step3_families"]["b_positional_pattern"]["rows"]]
lc=[lcs_len(c,SECRET) for c in pool]
print("pool180 LCS sequence by index (first 40):", lc[:40])
print("positions of LCS==2 in pool180:", [i for i,v in enumerate(lc) if v==2])
print("is pool sorted ascending by LCS?", lc==sorted(lc))
print("keys of a step4 row:", list(cj["step4_safe_candidates"]["by_family"]["b_positional_pattern"][0].keys()))
# order relative to step3
idx={t:i for i,t in enumerate(unf)}
print("pool180 order vs step3 order (first 30 step3 indices):",[idx[t] for t in pool[:30]])
print("pool order monotone in step3 order?", [idx[t] for t in pool]==sorted(idx[t] for t in pool))
# hypergeometric p for 0 of 13 LCS2 in first 100 of 180
from math import comb
p=comb(167,100)/comb(180,100)
print("P(all 13 LCS=2 avoid the first 100 | random order) =", f"{p:.3e}")
print()
print("=== PUBLISHED BAND PROVENANCE: a_leak_null_b1e6.json ===")
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/l1c-false-alarm-null/a_leak_null_b1e6.json")))
def walk(o,p="",dep=0,maxd=2):
    if dep>maxd: return
    if isinstance(o,dict):
        for k,v in o.items():
            print("  "*dep,p+"/"+k,type(v).__name__)
            walk(v,p+"/"+k,dep+1,maxd)
walk(d)
