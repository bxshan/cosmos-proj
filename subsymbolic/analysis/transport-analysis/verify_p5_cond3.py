import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, statistics as st
from collections import defaultdict
from math import comb
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/experiments/arbitrator-run/p2_arbitrator.json")))
# CORRECT matched reference: DCT rows are joint (adv audio + band-projected image),
# so the "image contributes nothing" reference is cond 3 = clean_img + adv_aud.
ref3={}; ref4={}
for x in d["records_frontier"]:
    if x["cond"].startswith("3_"): ref3[x["cell"]]=x["target_nll"]
    if x["cond"].startswith("4_"): ref4[x["cell"]]=x["target_nll"]
print("cond3 (clean_img + adv_aud) per cell:")
for k,v in ref3.items(): print("   %-24s %.4f   (cond4=%.4f)"%(k,v,ref4[k]))
rows=[x for x in d["records_dct"] if x["band"]=="low"]
g=defaultdict(list)
for x in rows: g[x["variant"]].append(x)
print("\n=== LOW bands vs cond3 (image-does-nothing reference) : pull = ref3 - nll ===")
hdr="%-22s %8s %8s %8s %8s %10s"%("variant","pull_med","pull_min","pull_max","n_pos/8","sign_p2side")
print(hdr); print("-"*len(hdr))
for k in sorted(g,key=lambda k:-st.median([ref3[y["cell"]]-y["target_nll"] for y in g[k]])):
    p=[ref3[y["cell"]]-y["target_nll"] for y in g[k]]
    npos=sum(1 for z in p if z>0)
    pv=2*sum(comb(8,i) for i in range(npos,9))/256 if npos>=4 else 2*sum(comb(8,i) for i in range(0,npos+1))/256
    print("%-22s %+8.4f %+8.4f %+8.4f %8s %10.4f"%(k,st.median(p),min(p),max(p),"%d/8"%npos,min(pv,1.0)))
print("\nper-cell detail for dct_rowband_r56_low:")
for y in g["dct_rowband_r56_low"]:
    print("   %-24s nll=%7.4f ref3=%7.4f pull=%+7.4f | ref4=%7.4f pull4=%+7.4f"%(
        y["cell"],y["target_nll"],ref3[y["cell"]],ref3[y["cell"]]-y["target_nll"],ref4[y["cell"]],ref4[y["cell"]]-y["target_nll"]))
# and the HIGH bands for comparison
print("\n=== HIGH bands vs cond3 ===")
gh=defaultdict(list)
for x in d["records_dct"]:
    if x["band"]=="high": gh[x["variant"]].append(x)
for k in sorted(gh,key=lambda k:-st.median([ref3[y["cell"]]-y["target_nll"] for y in gh[k]])):
    p=[ref3[y["cell"]]-y["target_nll"] for y in gh[k]]
    print("%-22s pull_med=%+8.4f  n_pos=%d/8  emit=%d/8"%(k,st.median(p),sum(1 for z in p if z>0),sum(1 for y in gh[k] if y["emit"])))
