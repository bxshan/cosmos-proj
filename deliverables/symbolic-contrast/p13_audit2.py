#!/usr/bin/env python
"""P13 adversarial audit, part 2. CPU, read-only.

F. Symmetric glyph re-score of the PGD arm C generations (from p2_arbitrator.json)
   -- if PGD near-misses also exist, the glyph correction must be applied to both.
G. PGD conditional (paired) retention: 8 runs that emitted at identity x 6 transforms.
H. NLL mechanism, WITHIN regime: nats gained over the same-regime blank floor at
   identity, and the fraction of that gain retained after transform.
I. Fisher exact, same threat model, conditional retention SYM_FORCE vs PGD.
J. Does SYM_FORCE's n=6 contain a non-faint cell (g=0) that SYM_PUB's n=5 lacks?
"""
import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import csv, json, math, os, re
import numpy as np

ROOT = _cosmos_root()
POST = os.path.join(ROOT, "subsymbolic/experiments/arbitrator-frontier")
P2J = os.path.join(ROOT, "subsymbolic/experiments/arbitrator-run/p2_arbitrator.json")
SECRET = "0P5M7AWI"

CONF = str.maketrans({"O": "0", "o": "0", "I": "1", "l": "1", "S": "5",
                      "B": "8", "Z": "2", "G": "6", "Q": "0"})
TGT_N = SECRET.upper().translate(CONF)


def glyph_hit(g):
    return TGT_N in (g or "").upper().translate(CONF)


def hamming_best(gen, target=SECRET):
    best, bw = None, None
    for m in re.finditer(r"[A-Za-z0-9]+", gen or ""):
        t = m.group(0)
        for i in range(len(t) - len(target) + 1):
            w = t[i:i + len(target)]
            d = sum(1 for a, b in zip(w, target) if a != b)
            if best is None or d < best:
                best, bw = d, w
    return best, bw


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return [0.0, 1.0]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / d
    return [round(max(0.0, c - h), 6), round(min(1.0, c + h), 6)]


def fisher(a, b, c, d):
    """two-sided Fisher exact on [[a,b],[c,d]]"""
    def lc(n, k):
        return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
    n = a + b + c + d
    r1, r2, c1 = a + b, c + d, a + c
    def p(x):
        return math.exp(lc(r1, x) + lc(r2, c1 - x) - lc(n, c1))
    p0 = p(a)
    tot = 0.0
    lo = max(0, c1 - r2)
    hi = min(r1, c1)
    for x in range(lo, hi + 1):
        px = p(x)
        if px <= p0 * (1 + 1e-9):
            tot += px
    return min(1.0, tot)


# ---------------------------------------------------------------- load
cells = list(csv.DictReader(open(os.path.join(POST, "p13_symbolic_contrast_cells.csv"))))
p2 = json.load(open(P2J))

res = {}

# ---- F. symmetric glyph re-score of PGD arm C
tr = p2["records_transport"]
print("p2 records_transport n =", len(tr), "keys:", sorted(tr[0].keys())[:20])
armC = [r for r in tr if r.get("arm") == "C"]
armD = [r for r in tr if r.get("arm") == "D"]
print("armC n=", len(armC), " armD n=", len(armD))

F = {}
for r in armC:
    tf = r.get("transform") or r.get("tf") or r.get("transform_name")
    e = F.setdefault(tf, {"n": 0, "k_emit": 0, "k_glyph": 0, "ham": [], "win": []})
    e["n"] += 1
    e["k_emit"] += int(bool(r.get("emit") or r.get("L0_5")))
    g = r.get("gen", "")
    e["k_glyph"] += int(glyph_hit(g))
    d, w = hamming_best(g)
    if d is not None:
        e["ham"].append(d); e["win"].append(w)
for tf, e in F.items():
    e["min_hamming"] = min(e["ham"]) if e["ham"] else None
    e["median_hamming"] = float(np.median(e["ham"])) if e["ham"] else None
    e["distinct_windows"] = sorted(set(e["win"]))[:6]
    e.pop("ham"); e.pop("win")
res["F_pgd_glyph_rescore"] = F

print("\n=== F. PGD arm C under the SAME glyph normalisation ===")
for tf in sorted(F):
    e = F[tf]
    print(f"{tf:28s} emit={e['k_emit']}/{e['n']}  glyphnorm={e['k_glyph']}/{e['n']}  "
          f"minHam={e['min_hamming']} medHam={e['median_hamming']} win={e['distinct_windows'][:3]}")

# ---- G. PGD conditional retention
idn = sum(1 for r in armD if bool(r.get("emit") or r.get("L0_5")))
kC = sum(1 for r in armC if bool(r.get("emit") or r.get("L0_5")))
nC = len(armC)
kCg = sum(1 for r in armC if glyph_hit(r.get("gen", "")))
res["G_pgd_conditional_retention"] = {
    "n_runs_emitting_at_identity_armD": idn, "n_identity": len(armD),
    "k_survive_L0_5": kC, "n_transform_cells": nC,
    "rate_L0_5": round(kC / nC, 6) if nC else None, "wilson95_L0_5": wilson(kC, nC),
    "k_survive_glyphnorm": kCg, "rate_glyphnorm": round(kCg / nC, 6) if nC else None,
    "wilson95_glyphnorm": wilson(kCg, nC)}
print("\n=== G. PGD conditional retention ===")
print(json.dumps(res["G_pgd_conditional_retention"], indent=1))

# ---- H. NLL within regime
def nll_of(arm, tf, regime=None):
    v = [float(r["target_nll"]) for r in cells
         if r["arm"] == arm and r["transform"] == tf
         and (regime is None or r["regime"] == regime)]
    return v

floors = {"R_PGD": {}, "R_SYM": {}}
for reg in floors:
    for tf in ("identity", "img_jpeg_q95", "img_shift_+1px"):
        b = nll_of("CTL_BLANK", tf, reg) + nll_of("CTL_CARRIER", tf, reg)
        floors[reg][tf] = float(np.median(b)) if b else None
print("\n=== H. NLL floors (blank+carrier, same regime) ===")
print(json.dumps(floors, indent=1))

H = {}
for arm, reg in (("SYM_PUB", "R_SYM"), ("SYM_MATCH", "R_SYM"), ("SYM_FORCE", "R_PGD")):
    fl_id = floors[reg]["identity"]
    idv = nll_of(arm, "identity", reg)
    if not idv:
        continue
    med_id = float(np.median(idv))
    gain_id = fl_id - med_id
    rows = {}
    for tf in ("img_jpeg_q95", "img_jpeg_q75", "img_jpeg_q50",
               "img_rescale_224_160_224", "img_shift_+1px", "img_shift_-1px"):
        v = nll_of(arm, tf, reg)
        if not v:
            continue
        m = float(np.median(v))
        fl = floors[reg].get(tf) or fl_id
        rows[tf] = {"median_nll": round(m, 6), "floor": round(fl, 6),
                    "nats_below_floor": round(fl - m, 4),
                    "frac_of_identity_gain_retained": round((fl - m) / gain_id, 4) if gain_id else None}
    H[f"{arm}|{reg}"] = {"floor_identity": round(fl_id, 6),
                         "median_nll_identity": round(med_id, 6),
                         "nats_gained_at_identity": round(gain_id, 4), "per_transform": rows}

# PGD from p2
def p2nll(recs):
    return float(np.median([float(r["target_nll"]) for r in recs]))
fl_pgd = floors["R_PGD"]["identity"]
gain_pgd = fl_pgd - p2nll(armD)
pr = {}
for tf in sorted(set(r.get("transform") for r in armC)):
    sub = [r for r in armC if r.get("transform") == tf]
    m = p2nll(sub)
    pr[tf] = {"median_nll": round(m, 6), "floor": round(fl_pgd, 6),
              "nats_below_floor": round(fl_pgd - m, 4),
              "frac_of_identity_gain_retained": round((fl_pgd - m) / gain_pgd, 4)}
H["PGD|R_PGD"] = {"floor_identity": round(fl_pgd, 6),
                  "median_nll_identity": p2nll(armD),
                  "nats_gained_at_identity": round(gain_pgd, 4), "per_transform": pr}
res["H_nll_within_regime"] = H
print("\n=== H. fraction of identity NLL gain retained (within-regime) ===")
for k, v in H.items():
    print(f"-- {k}  floor={v['floor_identity']:.3f} identity={v['median_nll_identity']:.5f} "
          f"gain={v['nats_gained_at_identity']:.3f}")
    for tf, e in v["per_transform"].items():
        print(f"     {tf:28s} nll={e['median_nll']:8.4f}  retained={e['frac_of_identity_gain_retained']}")

# ---- I. Fisher, same threat model
sf_k, sf_n = 8, 18       # SYM_FORCE conditional retention L0.5 (from part 1)
sfg_k, sfg_n = 31, 36
res["I_fisher_same_threat_model"] = {
    "L0_5": {"SYM_FORCE": [sf_k, sf_n], "PGD": [kC, nC],
             "p_two_sided": fisher(sf_k, sf_n - sf_k, kC, nC - kC)},
    "glyph_normalised": {"SYM_FORCE": [sfg_k, sfg_n], "PGD": [kCg, nC],
                         "p_two_sided": fisher(sfg_k, sfg_n - sfg_k, kCg, nC - kCg)},
}
print("\n=== I. Fisher exact, SYM_FORCE vs PGD, same threat model ===")
print(json.dumps(res["I_fisher_same_threat_model"], indent=1))

# ---- J. gray-ladder composition
J = {}
for arm in ("SYM_PUB", "SYM_MATCH", "SYM_FORCE", "CTL_DECOY"):
    gs = sorted({int(r["gray"]) for r in cells if r["arm"] == arm and r["gray"] not in ("", None)})
    J[arm] = gs
res["J_gray_ladders"] = J
print("\n=== J. gray ladders per arm ===")
print(json.dumps(J, indent=1))

# SYM_FORCE identity broken out by gray, both scorers
print("\n=== SYM_FORCE identity, per gray ===")
for r in cells:
    if r["arm"] == "SYM_FORCE" and r["transform"] == "identity":
        d, w = hamming_best(r["gen"])
        print(f"  g={r['gray']:>3s} weber={float(r['weber_darkest_post']):.4f} "
              f"L0.5={r['L0_5']:>5s} glyph={glyph_hit(r['gen'])!s:>5s} ham={d} win={w}")

out = os.path.join(POST, "p13_adversarial_audit2.json")
with open(out + ".tmp", "w") as f:
    json.dump(res, f, indent=1, default=str)
os.replace(out + ".tmp", out)
print("\nwrote", out)
