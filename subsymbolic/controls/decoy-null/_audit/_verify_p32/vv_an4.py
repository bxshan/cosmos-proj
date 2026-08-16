import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, statistics, math
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/decoy-null/p32_decoy_null.json")))
pc=d["target_specificity_part_a"]["per_cell"]
tags=list(pc)
J="1_adv_img+adv_aud"; I="2_adv_img+clean_aud"; A="3_clean_img+adv_aud"
jg=[pc[t]["conditions"][J]["delta_generic_paired_PRIMARY"] for t in tags]
ig=[pc[t]["conditions"][I]["delta_generic_paired_PRIMARY"] for t in tags]
ag=[pc[t]["conditions"][A]["delta_generic_paired_PRIMARY"] for t in tags]
tn=[pc[t]["conditions"][J]["true_secret_nll"] for t in tags]
itn=[pc[t]["conditions"][I]["true_secret_delta_vs_clean_baseline"] for t in tags]
def rank(v):
    s=sorted(range(len(v)),key=lambda i:v[i]); r=[0]*len(v)
    for k,i in enumerate(s): r[i]=k+1
    return r
def sp(a,b):
    ra,rb=rank(a),rank(b); n=len(a)
    ma,mb=statistics.fmean(ra),statistics.fmean(rb)
    return sum((x-ma)*(y-mb) for x,y in zip(ra,rb))/math.sqrt(sum((x-ma)**2 for x in ra)*sum((y-mb)**2 for y in rb))
print("Spearman rho, n=8 cells:")
print("  dg_joint vs dg_img_alone      %+.3f"%sp(jg,ig))
print("  dg_joint vs dg_aud_alone      %+.3f"%sp(jg,ag))
print("  dg_joint vs true_nll_joint    %+.3f   (mass-concentration depth)"%sp(jg,tn))
print("  dg_img   vs true_delta_img    %+.3f   (img arm: decoys and TRUE move together?)"%sp(ig,itn))
print("  dg_joint vs (dg_img+dg_aud)   %+.3f"%sp(jg,[x+y for x,y in zip(ig,ag)]))
print()
print("IMG-ALONE arm (NO leak, argmax<=1/7): true secret harder AND decoys harder")
for t,a,b in zip(tags,itn,ig):
    print("  %-28s d_true %+0.4f   dg_decoys %+0.4f" % (t,a,b))
print()
print("Note: the img-alone arm reaches dg=+2.045 with ZERO leak, which exceeds the")
print("WEAKEST joint cell's dg (+1.437) that the claim calls 'anti-generic'.")
