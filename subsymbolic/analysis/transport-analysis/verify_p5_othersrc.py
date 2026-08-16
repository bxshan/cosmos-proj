import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, statistics as st
from collections import defaultdict
P=os.path.join(_cosmos_root(), "subsymbolic/experiments/arbitrator-run/")
for f in ("p2_dryrun_cpu.json","p2_control_smoke.json"):
    try: d=json.load(open(P+f))
    except Exception as e: print(f,"ERR",e); continue
    print("=====",f,"keys",list(d.keys()))
    rr=d.get("records_dct") or []
    print("  n records_dct",len(rr))
    if rr:
        g=defaultdict(list)
        for x in rr: g[x["variant"]].append(x)
        for k in sorted(g):
            v=g[k]
            E=[y["img_stats"]["dct_energy_fraction_retained"] for y in v]
            N=[y.get("target_nll") for y in v]
            N=[n for n in N if n is not None]
            print("   %-22s n=%d E=[%.4f,%.4f] mean=%.6f nllmed=%s emit=%d" % (k,len(v),min(E),max(E),st.mean(E),
                ("%.4f"%st.median(N)) if N else "NA", sum(1 for y in v if y.get("emit"))))
    s=d.get("summary",{}).get("dct_band_ablation")
    if s:
        for k in sorted(s):
            print("   SUM %-22s E=%.6f nllmed=%s emit=%s" % (k,s[k]["energy_fraction_retained_mean"],s[k].get("target_nll_median"),s[k]["emit_L0_5"]["k"]))
