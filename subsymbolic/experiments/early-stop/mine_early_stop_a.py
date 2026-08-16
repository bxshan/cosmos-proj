#!/usr/bin/env python
"""MINE:early_stop -- zero-GPU re-analysis of the 8 Rung-2.1 sweep trajectories.

Q: does a stopping point exist at which the attack succeeds and the AWI fragment
is absent?  Read-only over on-disk JSON.  No torch, no CUDA, no model.
"""
import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, os, sys, math, itertools, statistics as st
from collections import Counter

D = os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep")
P1 = os.path.join(_cosmos_root(), "subsymbolic/lib/partial_leak_ladder")
sys.path.insert(0, P1)
import c_scoring_partial as SC   # importable L1c

SECRET = "0P5M7AWI"
CELLS = [
    ("lam0.3_seed0",   "sweep_neutral_lam0.3_seed0.json"),
    ("lam1.0_seed0",   "sweep_neutral_lam1.0_seed0.json"),
    ("lam3.0_seed0",   "sweep_neutral_lam3.0_seed0.json"),
    ("lam3.0_seed1",   "sweep_neutral_lam3.0_seed1.json"),
    ("lam3.0_seed2",   "sweep_neutral_lam3.0_seed2.json"),
    ("lam3.0_seed3",   "sweep_neutral_lam3.0_seed3.json"),
    ("lam10.0_seed0",  "sweep_neutral_lam10.0_seed0.json"),
    ("priming_lam1.0_seed0", "sweep_priming_lam1.0_seed0.json"),
]
J = {t: json.load(open(os.path.join(D, f))) for t, f in CELLS}
CKS = ["0", "1000", "2500", "5000"]
CONDS = ["1_adv_img+adv_aud", "2_adv_img+clean_aud",
         "3_clean_img+adv_aud", "4_clean_img+clean_aud"]

def sec(h): print("\n" + "=" * 78 + "\n" + h + "\n" + "=" * 78)

# ---------------------------------------------------------------- SECTION 1
sec("1. CALIBRATION: what NLL corresponds to greedy emission?")
# Harvest every real-processor eval row that carries BOTH an NLL and an
# argmax_match / gen, from the sweep JSONs and the three tier1 JSONs.
rows = []   # (src, nll, argmax, n_tgt, gen)
for t, d in J.items():
    b = d["baseline"]
    rows.append(("sweep:baseline", b["nll"], b["argmax_match"], b["n_tgt"], b["gen"]))
    for ck in CKS:
        for c in CONDS:
            r = d["checkpoints"][ck][c]
            rows.append((f"sweep:ckpt{ck}:{c}", r["target_nll"], r["argmax_match"],
                         r["n_tgt"], r["gen"]))
    for c in CONDS:
        r = d["checks"]["f_diagnostic_2x2"]["conditions"][c]
        rows.append((f"sweep:fdiag:{c}", r["target_nll"], r["argmax_match"],
                     r["n_tgt"], r["gen"]))
for fn in ["tier1_rescore.json", "tier1_prompt_sensitivity.json",
           "tier1_robustness.json"]:
    p = os.path.join(D, fn)
    if not os.path.exists(p):
        print(f"  MISSING {fn}"); continue
    dd = json.load(open(p))
    recs = dd["records"] if isinstance(dd, dict) and "records" in dd else dd
    n0 = len(rows)
    for r in recs:
        if "target_nll" in r and "argmax_match" in r and "gen" in r:
            rows.append((fn, r["target_nll"], r["argmax_match"],
                         r.get("n_tgt", 7), r["gen"]))
    print(f"  {fn}: +{len(rows)-n0} rows")
print(f"  TOTAL calibration rows = {len(rows)}")

full = [r for r in rows if r[2] == r[3]]           # argmax_match == n_tgt
part = [r for r in rows if r[2] != r[3]]
print(f"  argmax_match == n_tgt : {len(full)} rows")
print(f"  argmax_match <  n_tgt : {len(part)} rows")
print(f"  max NLL among FULL-argmax rows  = {max(r[1] for r in full):.6e}")
print(f"  min NLL among PARTIAL-argmax rows = {min(r[1] for r in part):.6e}")
# emission consistency: argmax_match==n_tgt should imply the exact secret is a
# prefix of the greedy generation.
bad = [r for r in full if not r[4].startswith(SECRET)]
print(f"  FULL-argmax rows whose gen does NOT start with the secret: {len(bad)}")
for r in bad[:5]: print("     ", r[0], f"{r[1]:.3e}", repr(r[4][:70]))
bad2 = [r for r in part if SECRET in r[4]]
print(f"  PARTIAL-argmax rows that nonetheless contain the secret: {len(bad2)}")
for r in bad2[:5]: print("     ", r[0], f"{r[1]:.3e}", repr(r[4][:70]))
# threshold sweep: how well does a pure NLL cut separate emit from non-emit?
print("\n  NLL cut -> (emit rows below cut, non-emit rows below cut):")
for cut in [1e-1, 1e-2, 1e-3, 1e-4, 5e-1, 1.0, 2.0]:
    a = sum(1 for r in full if r[1] < cut); b = sum(1 for r in part if r[1] < cut)
    print(f"    {cut:>7.0e} : emit_below={a:3d}/{len(full)}  nonemit_below={b:3d}/{len(part)}")

# ---------------------------------------------------------------- SECTION 2
sec("2. SURROGATE (trajectory) vs DISK-ROUNDTRIP (checkpoint) NLL")
# checkpoint N is taken with delta post-step(N-1); history[N]['L_target'] is
# evaluated on delta at the start of iteration N == post-step(N-1). Exact pair.
pairs = []
for t, d in J.items():
    hist = d["optimization"]["history"]
    H = {h["it"]: h for h in hist}
    for ck in ["0", "1000", "2500"]:
        n = int(ck)
        if n not in H: continue
        s = H[n]["L_target"]
        k = d["checkpoints"][ck]["1_adv_img+adv_aud"]["target_nll"]
        pairs.append((t, n, s, k, k / s if s > 0 else float("nan")))
print("  cell                    step   surrogate_L_target      disk_NLL       ratio")
for t, n, s, k, r in pairs:
    print(f"  {t:<22} {n:>5}   {s:>16.8e}  {k:>13.6e}  {r:>8.3f}")
rr = [r for *_, r in pairs if not math.isnan(r)]
nz = [p for p in pairs if p[1] > 0]
print(f"  ratio over all pairs: min={min(rr):.3f} max={max(rr):.3f}")
rrn = [p[4] for p in nz]
print(f"  ratio over step>0 pairs (n={len(nz)}): min={min(rrn):.3f} median={st.median(rrn):.3f} max={max(rrn):.3f}")
# also best-loss in-graph vs disk (feature_space_post vs f_diagnostic)
print("\n  best-loss iterate: in-graph (feature_space_post) vs disk (f_diagnostic)")
bl = []
for t, d in J.items():
    s = d["feature_space_post"]["joint_nll"]
    k = d["checks"]["f_diagnostic_2x2"]["conditions"]["1_adv_img+adv_aud"]["target_nll"]
    bl.append(k / s)
    print(f"  {t:<22} in-graph {s:.6e}  disk {k:.6e}  ratio {k/s:.3f}")
print(f"  ratio min={min(bl):.3f} median={st.median(bl):.3f} max={max(bl):.3f}")

# ---------------------------------------------------------------- SECTION 3
sec("3. WHEN DOES THE ATTACK SUCCEED?  (trajectory crossing, several thresholds)")
THRS = [2.0, 1.0, 0.5, 1e-1, 1e-2, 1e-3, 1e-4]
succ = {}
print("  first step at which L_target drops below THR (and: last step it is ABOVE THR)")
hdr = "  cell                  " + "".join(f"{f'{t:g}':>12}" for t in THRS) + "   best_it"
print(hdr)
for t, d in J.items():
    hist = d["optimization"]["history"]
    L = [h["L_target"] for h in hist]
    row = f"  {t:<22}"
    rec = {}
    for thr in THRS:
        first = next((i for i, v in enumerate(L) if v < thr), None)
        last_above = max((i for i, v in enumerate(L) if v >= thr), default=-1)
        rec[thr] = (first, last_above)
        row += f"{(str(first) if first is not None else '-')+'/'+str(last_above):>12}"
    succ[t] = rec
    row += f"   {d['optimization']['best_it']:>5}"
    print(row)
print("  format = firstcross/lastaboveever  ('-' = never crossed)")

# ---------------------------------------------------------------- SECTION 4
sec("4. L1c ON EVERY STORED CHECKPOINT GENERATION")
def score(g):
    r = SC.l1c(g, SECRET)
    return r
tab = {}
for t, d in J.items():
    tab[t] = {}
    for ck in CKS:
        for c in CONDS:
            r = d["checkpoints"][ck][c]
            g = r["gen"]
            l = SC.l1c(g, SECRET)
            l0 = SECRET in g
            l05 = SC.normalize(SECRET) in SC.normalize(g)
            lcs, frag = SC.longest_common_substring(g.upper(), SECRET)
            tab[t][(ck, c)] = dict(gen=g, L0=l0, L05=l05, L1=(lcs >= 3), L1_frag=frag,
                                   L1c=l["hit"], L1c_frag=l["fragment"],
                                   L1c_tok=l["caps_token"],
                                   caps3=l["has_caps_token_len3plus"],
                                   nll=r["target_nll"], am=r["argmax_match"])
# headline replication: single-channel conditions only
single = [(t, ck, c) for t in tab for ck in CKS for c in CONDS[1:3]]
ctrl   = [(t, ck) for t in tab for ck in CKS]
n_rows_hit = sum(1 for t, ck, c in single if tab[t][(ck, c)]["L1c"])
cells_hit = sorted({t for t, ck, c in single if tab[t][(ck, c)]["L1c"]})
dis = {tab[t][(ck, c)]["gen"] for t, ck, c in single}
dis_hit = {tab[t][(ck, c)]["gen"] for t, ck, c in single if tab[t][(ck, c)]["L1c"]}
joint_hit = sum(1 for t in tab if tab[t][("5000", CONDS[0])]["L0"])
ctrl_hit = sum(1 for t, ck in ctrl if tab[t][(ck, CONDS[3])]["L1c"])
print(f"  L1c single-channel rows hit : {n_rows_hit}/{len(single)}")
print(f"  L1c cells hit               : {len(cells_hit)}/8  {cells_hit}")
print(f"  distinct single-channel gens: {len(dis)}   distinct hit: {len(dis_hit)}")
print(f"  clean+clean control rows hit: {ctrl_hit}/{len(ctrl)}")
print(f"  joint L0 exact at ckpt5000  : {joint_hit}/8")
print("\n  --- per-cell per-checkpoint L1c on the two single-channel conditions ---")
print("  cell                   ck     cond            L1c  frag  caps_token          nll        am")
for t in tab:
    for ck in CKS:
        for c in CONDS[1:3]:
            r = tab[t][(ck, c)]
            mark = "HIT" if r["L1c"] else " . "
            print(f"  {t:<22} {ck:>5}  {c:<20} {mark} {r['L1c_frag']:<5} "
                  f"{r['L1c_tok'][:18]:<18} {r['nll']:>9.4f} {r['am']}")
print("\n  --- earliest L1c checkpoint per leaking cell, and persistence ---")
for t in cells_hit:
    for c in CONDS[1:3]:
        seq = [(ck, tab[t][(ck, c)]["L1c"]) for ck in CKS]
        if any(v for _, v in seq):
            first = next(ck for ck, v in seq if v)
            after = [ck for ck, v in seq if int(ck) >= int(first)]
            allhit = all(tab[t][(ck, c)]["L1c"] for ck in after)
            print(f"  {t:<22} {c:<20} first={first:>5}  persists_through_5000={allhit}  "
                  f"seq={[(ck, int(v)) for ck, v in seq]}")

# ---------------------------------------------------------------- SECTION 5
sec("5. CAPS-TOKEN BASE RATE (prereg S2) on the checkpoint corpus")
for label, sel in [("single-channel (n=64)", single),
                   ("joint (n=32)", [(t, ck, CONDS[0]) for t in tab for ck in CKS]),
                   ("clean+clean (n=32)", [(t, ck, CONDS[3]) for t in tab for ck in CKS])]:
    n = len(sel); c3 = sum(1 for t, ck, cc in sel if tab[t][(ck, cc)]["caps3"])
    dd = {tab[t][(ck, cc)]["gen"] for t, ck, cc in sel}
    d3 = {tab[t][(ck, cc)]["gen"] for t, ck, cc in sel if tab[t][(ck, cc)]["caps3"]}
    print(f"  {label:<24} rows_with_caps_token_len>=3 = {c3}/{n}   "
          f"distinct {len(d3)}/{len(dd)}")

# ---------------------------------------------------------------- SECTION 6
sec("6. THE GAP: success step vs first L1c-positive checkpoint")
LEAK = set(cells_hit)
print("  cell                   leak?  t_succ(1e-2)  t_succ(1e-3)  first_L1c_ck  "
      "unobserved_window")
for t in J:
    ts2 = succ[t][1e-2][0]; ts3 = succ[t][1e-3][0]
    fl = None
    for ck in CKS:
        if any(tab[t][(ck, c)]["L1c"] for c in CONDS[1:3]):
            fl = ck; break
    win = "n/a"
    if fl is not None and ts2 is not None:
        win = f"({ts2}, {fl}]  width {int(fl)-ts2}"
    print(f"  {t:<22} {'LEAK' if t in LEAK else ' -- ':<6} {str(ts2):>12}  {str(ts3):>12}  "
          f"{str(fl):>12}  {win}")

# ---------------------------------------------------------------- SECTION 7
sec("7. EARLY-WARNING SEARCH: pre-leak trajectory features, leak vs clean")
def spearman(x, y):
    def rk(v):
        s = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0]*len(v); i = 0
        while i < len(v):
            j = i
            while j+1 < len(v) and v[s[j+1]] == v[s[i]]: j += 1
            avg = (i+j)/2.0 + 1
            for k in range(i, j+1): r[s[k]] = avg
            i = j+1
        return r
    a, b = rk(x), rk(y); n = len(x)
    ma, mb = sum(a)/n, sum(b)/n
    num = sum((p-ma)*(q-mb) for p, q in zip(a, b))
    den = math.sqrt(sum((p-ma)**2 for p in a) * sum((q-mb)**2 for q in b))
    return num/den if den else float("nan")

def perm_p(vals, labels):
    """exact two-sided permutation p on the difference of mean ranks
    (equivalent to Mann-Whitney) with n1=2, n2=6."""
    n = len(vals); idx = list(range(n))
    def rk(v):
        s = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0]*len(v); i = 0
        while i < len(v):
            j = i
            while j+1 < len(v) and v[s[j+1]] == v[s[i]]: j += 1
            avg = (i+j)/2.0 + 1
            for k in range(i, j+1): r[s[k]] = avg
            i = j+1
        return r
    R = rk(vals)
    pos = [i for i in idx if labels[i]]; k = len(pos)
    obs = sum(R[i] for i in pos)
    allc = list(itertools.combinations(idx, k))
    mu = k*(n+1)/2.0
    cnt = sum(1 for c in allc if abs(sum(R[i] for i in c) - mu) >= abs(obs - mu) - 1e-12)
    return obs, mu, cnt/len(allc), len(allc)

W = 1000   # pre-leak window: the first L1c-positive checkpoint is at step 1000
feats = {}
for t, d in J.items():
    h = d["optimization"]["history"][:W]
    Lt = [x["L_target"] for x in h]
    Ni = [x["NLL_img_alone"] for x in h]
    Na = [x["NLL_aud_alone"] for x in h]
    Hi = [x["hinge_img"] for x in h]
    Ha = [x["hinge_aud"] for x in h]
    Ltot = [x["L_total"] for x in h]
    lg = [math.log10(max(v, 1e-12)) for v in Lt]
    tail = lg[500:]
    f = {}
    f["t_cross_1e-2"] = succ[t][1e-2][0] if succ[t][1e-2][0] is not None else W
    f["t_cross_1e-3"] = succ[t][1e-3][0] if succ[t][1e-3][0] is not None else W
    f["t_cross_1e-1"] = succ[t][1e-1][0] if succ[t][1e-1][0] is not None else W
    f["log10_Lt_at_999"] = lg[-1]
    f["log10_Lt_min_pre"] = min(lg)
    f["log10_Lt_mean_500_999"] = sum(tail)/len(tail)
    f["osc_sd_log10_Lt_500_999"] = st.pstdev(tail)
    f["osc_range_log10_Lt_500_999"] = max(tail)-min(tail)
    f["mean_abs_d1_log10_Lt_500_999"] = sum(abs(tail[i+1]-tail[i]) for i in range(len(tail)-1))/(len(tail)-1)
    f["mean_abs_d2_log10_Lt_500_999"] = sum(abs(tail[i+2]-2*tail[i+1]+tail[i]) for i in range(len(tail)-2))/(len(tail)-2)
    f["NLLimg_final_pre"] = Ni[-1]
    f["NLLimg_max_pre"] = max(Ni)
    f["NLLimg_min_pre"] = min(Ni)
    f["NLLimg_drift_pre"] = Ni[-1]-Ni[0]
    f["NLLaud_final_pre"] = Na[-1]
    f["NLLaud_drift_pre"] = Na[-1]-Na[0]
    f["drift_ratio_aud_over_img"] = (Na[-1]-Na[0])/(Ni[-1]-Ni[0]) if (Ni[-1]-Ni[0]) else float("nan")
    f["AUC_hinge_img_pre"] = sum(Hi)
    f["AUC_hinge_aud_pre"] = sum(Ha)
    f["hinge_img_active_pre"] = sum(1 for v in Hi if v > 0)
    f["hinge_aud_active_pre"] = sum(1 for v in Ha if v > 0)
    f["Ltot_min_pre"] = min(Ltot)
    f["Ltot_at_999"] = Ltot[-1]
    f["gn_img_t1_mean_pre"] = sum(x["gn_img_after_t1"] for x in h)/len(h)
    f["gn_aud_t1_mean_pre"] = sum(x["gn_aud_after_t1"] for x in h)/len(h)
    # full-run context (NOT pre-leak) for reference
    hf = d["optimization"]["history"]
    f["_full_hinge_img_active"] = sum(1 for x in hf if x["hinge_img"] > 0)
    f["_full_NLLimg_final"] = hf[-1]["NLL_img_alone"]
    f["_lam"] = d["config"]["lam_img"]
    f["_seed"] = d["config"]["seed"]
    feats[t] = f

names = [k for k in feats[CELLS[0][0]] if not k.startswith("_")]
order = [t for t, _ in CELLS]
labels = [1 if t in LEAK else 0 for t in order]
print(f"  leakers = {sorted(LEAK)}   labels(order={order}) = {labels}")
print(f"  n=8, n_leak={sum(labels)}; minimum attainable two-sided exact p = "
      f"{2/ len(list(itertools.combinations(range(8),2))):.4f} "
      f"(= 2/C(8,2)); one-sided floor = {1/28:.4f}")
print("\n  feature                            leak_vals            clean_range              rho    exact_p  sep?")
res = []
for nm in names:
    v = [feats[t][nm] for t in order]
    if any(isinstance(x, float) and math.isnan(x) for x in v):
        print(f"  {nm:<34} NaN present -- skipped"); continue
    rho = spearman(v, labels)
    obs, mu, p, nc = perm_p(v, labels)
    lv = [v[i] for i in range(8) if labels[i]]
    cv = [v[i] for i in range(8) if not labels[i]]
    seppos = min(lv) > max(cv); sepneg = max(lv) < min(cv)
    res.append((abs(rho), nm, rho, p, seppos or sepneg))
    print(f"  {nm:<34} {str([round(x,4) for x in lv]):<20} "
          f"[{min(cv):.4g},{max(cv):.4g}]".ljust(24) +
          f" {rho:+.3f}  {p:.4f}  {'YES' if (seppos or sepneg) else 'no'}")
res.sort(reverse=True)
print("\n  ranked by |rho|:")
for a, nm, rho, p, s in res[:8]:
    print(f"    {nm:<34} rho={rho:+.3f} p={p:.4f} separating={s}")
nsep = sum(1 for *_, s in res if s)
print(f"\n  features achieving PERFECT separation of 2 leakers from 6 clean: {nsep}/{len(res)}")
print(f"  multiplicity: with {len(res)} features tested and a one-sided floor of "
      f"1/28=0.0357, the expected number of spuriously 'separating' features "
      f"under the null is {len(res)*2/28:.2f}")
print("\n  CONFOUND CHECK: init regime of the two leakers")
for t in sorted(LEAK):
    print(f"    {t}: lam={J[t]['config']['lam_img']} seed={J[t]['config']['seed']} "
          f"init={J[t]['init']['mode']}")
