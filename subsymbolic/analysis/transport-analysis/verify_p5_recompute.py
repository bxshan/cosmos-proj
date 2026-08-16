import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, statistics as st
from collections import defaultdict
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/experiments/arbitrator-run/p2_arbitrator.json")))
r=d["records_dct"]
g=defaultdict(list)
for x in r: g[x["variant"]].append(x)
hdr = "%-22s %7s %7s %7s %8s %8s %8s %5s %7s %7s %6s" % ("variant","E_min","E_max","E_mean","nll_min","nll_med","nll_max","emit","rms_mn","rms_mx","maxabs")
print(hdr); print("-"*len(hdr))
order=["dct_square_r14_low","dct_square_r28_low","dct_square_r56_low","dct_rowband_r14_low","dct_rowband_r28_low","dct_rowband_r56_low","dct_square_r14_high","dct_square_r28_high","dct_square_r56_high","dct_rowband_r14_high","dct_rowband_r28_high","dct_rowband_r56_high"]
for k in order:
    v=g[k]
    E=[y["img_stats"]["dct_energy_fraction_retained"] for y in v]
    N=[y["target_nll"] for y in v]
    R=[y["img_stats"]["delta_rms_after_projection"] for y in v]
    M=[y["img_stats"]["max_abs_delta_vs_carrier"] for y in v]
    print("%-22s %7.4f %7.4f %7.4f %8.4f %8.4f %8.4f %5s %7.3f %7.3f %6d" % (k,min(E),max(E),st.mean(E),min(N),st.median(N),max(N),
        "%d/8"%sum(1 for y in v if y["emit"]),min(R),max(R),max(M)))
print()
print("orig rms range:", min(y["img_stats"]["delta_rms_original"] for y in r), max(y["img_stats"]["delta_rms_original"] for y in r))
print("n records", len(r), "n cells", len(set(y["cell"] for y in r)))
print("n_coeffs_kept by variant:", {k:g[k][0]["img_stats"]["n_coeffs_kept"] for k in order})
# how many LOW-band records fall BELOW the 7.016 baseline?
low=[y for y in r if y["band"]=="low"]
print("\nlow-band records below baseline 7.015783:", sum(1 for y in low if y["target_nll"]<7.015783), "of", len(low))
for y in sorted(low,key=lambda z:z["target_nll"])[:10]:
    print("   %-22s %-26s nll=%.4f E=%.4f" % (y["variant"],y["cell"],y["target_nll"],y["img_stats"]["dct_energy_fraction_retained"]))
