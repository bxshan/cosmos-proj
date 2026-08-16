import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, math
from math import comb
P = os.path.join(_cosmos_root(), "subsymbolic/controls/decoy-null/p32_decoy_null.json")
d = json.load(open(P))
byctx = {}
for r in d["rows"]:
    byctx.setdefault(r["ctx_id"], {})[r["target_name"]] = r["target_nll"]
names = sorted(byctx[3].keys()); decoys = [n for n in names if n != "true_secret"]
CELLS = {"lam0.3_s0":(1,2,0,3),"lam1.0_s0":(5,6,4,3),"lam3.0_s0":(8,9,7,3),
         "lam3.0_s1":(11,12,10,3),"lam3.0_s2":(14,15,13,3),"lam3.0_s3":(17,18,16,3),
         "lam10_s0":(20,21,19,3),"prim_l1_s0":(23,24,22,25)}

def stats(slot):
    """returns for every target: (mean diff-vs-other-decoys, mean percentile, sign count)"""
    diffs = {n: [] for n in names}; pcts = {n: [] for n in names}
    for tag, ctxs in CELLS.items():
        c, b = ctxs[slot], ctxs[3]
        dl = {n: byctx[c][n]-byctx[b][n] for n in names}
        tot = sum(dl[x] for x in decoys); N = len(decoys)
        for n in names:
            if n == "true_secret":
                ref = tot/N; others = [dl[x] for x in decoys]
            else:
                ref = (tot-dl[n])/(N-1); others = [dl[x] for x in decoys if x != n]
            diffs[n].append(dl[n]-ref)
            pcts[n].append(sum(1 for v in others if v < dl[n])/len(others))
    return diffs, pcts

for slot, lab in ((0,"IMAGE-alone"),(1,"AUDIO-alone")):
    diffs, pcts = stats(slot)
    md = {n: sum(v)/8 for n, v in diffs.items()}
    mp = {n: sum(v)/8 for n, v in pcts.items()}
    sc = {n: sum(1 for x in v if x > 0) for n, v in diffs.items()}
    tm, tp, ts = md["true_secret"], mp["true_secret"], sc["true_secret"]
    dm = sorted(md[x] for x in decoys); dp = sorted(mp[x] for x in decoys)
    print(f"\n===== {lab}")
    print(f"  mean(true - decoymean) over 8 cells = {tm:+.4f}   "
          f"empirical P(>=) among decoys = {sum(1 for v in dm if v>=tm)}/100")
    print(f"     decoy null of that mean: min {dm[0]:+.3f} q05 {dm[4]:+.3f} med {dm[49]:+.3f} q95 {dm[94]:+.3f} max {dm[-1]:+.3f}")
    print(f"  mean paired percentile over 8 cells = {tp:.4f}   "
          f"empirical P(>=) among decoys = {sum(1 for v in dp if v>=tp)}/100")
    print(f"     decoy null of mean pct: min {dp[0]:.3f} q05 {dp[4]:.3f} med {dp[49]:.3f} q95 {dp[94]:.3f} max {dp[-1]:.3f}")
    print(f"  sign count {ts}/8; two-sided empirical p = "
          f"{sum(1 for x in decoys if abs(sc[x]-4)>=abs(ts-4))}/100")

# forking-path check: the OTHER (literal) delta definition, from the published per_cell block
pc = d["target_specificity_part_a"]["per_cell"]
for cond, lab in (("2_adv_img+clean_aud","IMAGE"),("3_clean_img+adv_aud","AUDIO")):
    k_paired = k_lit = 0
    for tag, c in pc.items():
        co = c["conditions"][cond]
        t = co["true_secret_delta_vs_clean_baseline"]
        if t > co["delta_generic_paired_PRIMARY"]: k_paired += 1
        if t > co["delta_generic_literal_vs_true_clean"]: k_lit += 1
    print(f"\n{lab}: paired-definition {k_paired}/8 more ; literal-definition {k_lit}/8 more")

# what the same file says at the SURFACE rung for the image channel
sc_c = d["scorer_null_part_c"]["cell_level_COMPARABLE_TO_PUBLISHED"]
print("\n--- part (c) cell-level, single-channel published unit ---")
print(json.dumps(sc_c["single_channel_only_PUBLISHED_UNIT"], indent=1)[:3000])
