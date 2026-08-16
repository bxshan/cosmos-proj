"""INDEPENDENT recompute of p32 cell_level_COMPARABLE_TO_PUBLISHED per-cell FPRs.
Reads raw tier1_rescore.json + subsymbolic/experiments/target-span-validation/c_target_candidates.json directly.
Does NOT import p32_decoy_null.py. Read-only.
"""
import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, os, re, math

ROOT = _cosmos_root()
FUS = os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep")
P1 = os.path.join(ROOT, "subsymbolic/experiments/target-span-validation")
SECRET = "0P5M7AWI"

COND_IMG = "2_adv_img+clean_aud"
COND_AUD = "3_clean_img+adv_aud"
CONDS4 = ["1_adv_img+adv_aud", COND_IMG, COND_AUD, "4_clean_img+clean_aud"]


def subs3(s):
    return {s[i:i + 3] for i in range(len(s) - 2)}


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


recs = json.load(open(os.path.join(FUS, "tier1_rescore.json")))["records"]
print("tier1_rescore records:", len(recs))
print("conds present:", sorted(set(r.get("cond") for r in recs)))
print("tags:", sorted(set(r.get("tag") for r in recs)))

cj = json.load(open(os.path.join(P1, "c_target_candidates.json")))
unfiltered = [r["target"] for r in cj["step3_families"]["b_positional_pattern"]["rows"]]
print("unfiltered family-b:", len(unfiltered), "distinct:", len(set(unfiltered)))

# filtered-100: reproduce from the p32 JSON's own accepted list AND independently
p32 = json.load(open(os.path.join(ROOT, "subsymbolic/controls/decoy-null/p32_decoy_null.json")))
acc = [a["target"] for a in p32["decoy_selection"]["accepted"]]
print("accepted (from p32 json):", len(acc))

# independent reconstruction of the filtered pool from the safe list
safe = cj["step4_safe_candidates"]
if isinstance(safe, dict):
    print("step4 keys:", list(safe.keys())[:10])
    for k, v in safe.items():
        if isinstance(v, list):
            print("  list", k, len(v))


def lcsub(a, b):
    best = 0
    for i in range(len(a)):
        for j in range(len(b)):
            k = 0
            while i + k < len(a) and j + k < len(b) and a[i + k] == b[j + k]:
                k += 1
            best = max(best, k)
    return best


print("unfiltered sharing >=3 run with secret:",
      sum(1 for c in unfiltered if lcsub(c, SECRET) >= 3))


def rung(gen, s, which):
    if which == "L1_upper":
        return any(t in gen.upper() for t in subs3(s))
    if which == "L1_norm":
        ns = norm(s)
        return any(t in norm(gen) for t in subs3(ns))
    if which == "L0":
        return s in gen
    raise ValueError


def cell_fpr(decoys, conds, which):
    by_cell = {}
    for r in recs:
        if r.get("cond") in conds:
            by_cell.setdefault(r["tag"], set()).add(r["gen"])
    cells = sorted(by_cell)
    k = 0
    Ts = []
    for s in decoys:
        t = sum(1 for c in cells if any(rung(g, s, which) for g in by_cell[c]))
        Ts.append(t)
        k += t
    n = len(decoys) * len(cells)
    obs = sum(1 for c in cells if any(rung(g, SECRET, which) for g in by_cell[c]))
    return k, n, wilson(k, n), len(cells), obs, Ts


for armname, conds in (("single", [COND_IMG, COND_AUD]), ("all4", CONDS4)):
    for varname, decoys in (("filtered_100", acc), ("unfiltered", unfiltered)):
        for which in ("L1_upper", "L1_norm"):
            k, n, w, nc, obs, Ts = cell_fpr(decoys, conds, which)
            print(f"{armname:7s} {varname:13s} {which:9s} k={k:3d} n={n:5d} "
                  f"rate={k/n:.6f} W95=[{w[0]:.6f},{w[1]:.6f}] cells={nc} realT={obs} "
                  f"below_0.0459={'YES' if w[1] < 0.0459 else 'NO'}")
