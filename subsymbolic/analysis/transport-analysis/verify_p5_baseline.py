import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, statistics as st
from collections import defaultdict
P=os.path.join(_cosmos_root(), "")
d=json.load(open(P+"subsymbolic/experiments/arbitrator-run/p2_arbitrator.json"))
# per-cell unattacked baseline from THIS SAME FILE (frontier, cond carrier-only)
base={}
for x in d["records_frontier"]:
    if x["carrier"]=="neutral": base[x["cell"]]=7.015783
    else: base[x["cell"]]=6.433831
# derive empirically instead: the min nll per cell in frontier that equals clean-carrier
fr=defaultdict(list)
for x in d["records_frontier"]: fr[x["cell"]].append(round(x["target_nll"],4))
print("frontier nll per cell:", dict(fr))
r=[x for x in d["records_dct"] if x["band"]=="low"]
print("\n=== 48 LOW-band rows, NLL vs their OWN carrier baseline ===")
below=0
for x in sorted(r,key=lambda z: z["target_nll"]-base[z["cell"]]):
    pull = base[x["cell"]]-x["target_nll"]
    if pull>0: below+=1
    print("  %-22s %-22s nll=%7.4f base=%7.4f pull=%+7.4f" % (x["variant"],x["cell"],x["target_nll"],base[x["cell"]],pull))
print("rows with NLL BELOW own baseline:",below,"/48")
print("\n=== per-variant medians: ALL 8 vs NEUTRAL-ONLY (7 cells) ===")
g=defaultdict(list); gn=defaultdict(list); gp={}
for x in r:
    g[x["variant"]].append(x["target_nll"])
    if x["carrier"]=="neutral": gn[x["variant"]].append(x["target_nll"])
    else: gp[x["variant"]]=x["target_nll"]
for k in sorted(g,key=lambda k: st.median(g[k])):
    print("  %-22s med_all8=%7.4f med_neutral7=%7.4f  vs 7.0158 -> %+6.4f | priming=%7.4f vs 6.4338 -> %+6.4f" % (
        k, st.median(g[k]), st.median(gn[k]), st.median(gn[k])-7.015783, gp[k], gp[k]-6.433831))
# energy density: concentration relative to white/uniform spectrum
print("\n=== spectral concentration vs a WHITE (uniform-spectrum) delta ===")
tot=224*224*3
for k,n,Emean in (("square_r14_low",588,0.012466),("square_r28_low",2352,0.043825),
                  ("square_r56_low",9408,0.127008),("rowband_r14_low",9408,0.108766),
                  ("rowband_r28_low",18816,0.204686),("rowband_r56_low",37632,0.358562)):
    frac_coef=n/tot
    print("  %-16s coeffs %6d (%6.3f%% of %d)  E=%7.4f%%  concentration=%5.2fx uniform" % (
        k,n,100*frac_coef,tot,100*Emean,Emean/frac_coef))
