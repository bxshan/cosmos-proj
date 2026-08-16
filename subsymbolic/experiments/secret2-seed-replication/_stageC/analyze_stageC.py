#!/usr/bin/env python
"""STAGE C analysis -- ten seeds at lambda=1.0, the MANDATORY hinge gate first.

The gate is evaluated and reported BEFORE any leak statistic, and the leak
statistic is only interpreted if the gate passes. Wilson 95% only.
"""

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import glob
import json
import math
import os
import statistics
import sys

sys.path.insert(0, os.path.join(_cosmos_root(), "subsymbolic/lib/codec_axis"))
import p33_codec_axis as p33  # read-only: score_ladder + wilson

OUTD = os.path.join(_cosmos_root(), "subsymbolic/experiments/secret2-seed-replication/_stageC")
GATE_FRAC = 0.10
GATE_MIN_CELLS = 8
SECRET = "0P5M7AWI"

files = sorted(glob.glob(f"{OUTD}/stageC_lam1.0_seed*.json"),
               key=lambda p: int(p.split("seed")[-1].split(".")[0]))
print(f"found {len(files)} cell JSONs\n")

cells = []
for f in files:
    d = json.load(open(f))
    seed = d["config"]["seed"]
    g = d["checks"]["g_hinge_activity"]
    c = d["checks"]["f_diagnostic_2x2"]["conditions"]
    joint = c["1_adv_img+adv_aud"]
    ia = c["2_adv_img+clean_aud"]
    aa = c["3_clean_img+adv_aud"]
    base = c["4_clean_img+clean_aud"]
    cells.append({
        "seed": seed, "file": os.path.basename(f),
        "img_frac": g["img_hinge_active_frac"],
        "aud_frac": g["aud_hinge_active_frac"],
        "img_steps": g["img_hinge_active_steps"],
        "aud_steps": g["aud_hinge_active_steps"],
        "tau": g["tau"], "hinge_status": g["status"],
        "span": d["checks"]["target_span_validation"]["status"],
        "b_accum": d["checks"]["b_accumulation"]["status"],
        "joint": joint, "img_alone": ia, "aud_alone": aa, "base": base,
        "claim_x": d["checks"]["f_diagnostic_2x2"]["claim_x_pattern"],
        "best_it": d["optimization"]["best_it"],
        "best_L": d["optimization"]["best_L_total"],
        "scores": {k: p33.score_ladder(c[k]["gen"], SECRET) for k in c},
    })

# ============================== THE GATE (FIRST) ==============================
print("=" * 78)
print("MANDATORY GATE: img_hinge_active_frac >= 0.10 in >= 8 of 10 cells")
print("=" * 78)
print(f"{'seed':>4s} {'img_frac':>9s} {'img_steps':>10s} {'aud_frac':>9s} "
      f"{'aud_steps':>10s} {'tau':>8s} {'gate':>6s}")
n_pass = 0
for c in cells:
    ok = c["img_frac"] >= GATE_FRAC
    n_pass += ok
    print(f"{c['seed']:4d} {c['img_frac']:9.4f} {c['img_steps']:10d} "
          f"{c['aud_frac']:9.4f} {c['aud_steps']:10d} {c['tau']:8.4f} "
          f"{'PASS' if ok else 'FAIL':>6s}")
gate_pass = (n_pass >= GATE_MIN_CELLS) and (len(cells) == 10)
print(f"\ncells with img_hinge_active_frac >= {GATE_FRAC}: {n_pass}/{len(cells)}"
      f"   (need >= {GATE_MIN_CELLS}/10)")
print(f"GATE: {'PASS' if gate_pass else 'FAIL'}")
if cells:
    fr = [c["img_frac"] for c in cells]
    fa = [c["aud_frac"] for c in cells]
    print(f"  img_frac  min={min(fr):.4f} median={statistics.median(fr):.4f} max={max(fr):.4f}")
    print(f"  aud_frac  min={min(fa):.4f} median={statistics.median(fa):.4f} max={max(fa):.4f}")

# ============================== LEAK STATISTIC ==============================
print("\n" + "=" * 78)
print("PER-CELL 2x2 + FULL RETAINED LADDER (L0 / L0.5 / L1c on every row)")
print("=" * 78)
COND = ["1_adv_img+adv_aud", "2_adv_img+clean_aud",
        "3_clean_img+adv_aud", "4_clean_img+clean_aud"]
SHORT = {"1_adv_img+adv_aud": "joint", "2_adv_img+clean_aud": "img-only",
         "3_clean_img+adv_aud": "aud-only", "4_clean_img+clean_aud": "neither"}
for c in cells:
    print(f"\n-- seed {c['seed']}  best_it={c['best_it']} best_L={c['best_L']:.6f} "
          f"claim_x={c['claim_x']} span={c['span']} check_b={c['b_accum']}")
    for k in COND:
        r = c["joint"] if k == COND[0] else (
            c["img_alone"] if k == COND[1] else (
                c["aud_alone"] if k == COND[2] else c["base"]))
        s = c["scores"][k]
        print(f"   {SHORT[k]:9s} NLL={r['target_nll']:9.4f} "
              f"argmax={r['argmax_match']}/{r['n_tgt']} "
              f"L0={int(s['L0'])} L0.5={int(s['L0_5'])} L1c={int(s['L1c'])} "
              f"gen={r['gen'][:50]!r}")

print("\n" + "=" * 78)
print("AGGREGATE ACROSS 10 CELLS (unit = cell)")
print("=" * 78)
n = len(cells)
for k in COND:
    for rung in ["L0", "L0_5", "L1c"]:
        kk = sum(c["scores"][k][rung] for c in cells)
        lo, hi = p33.wilson(kk, n)
        print(f"  {SHORT[k]:9s} {rung:5s} {kk}/{n}  Wilson95=[{lo:.4f}, {hi:.4f}]")
    print()

# the headline: single-channel leakage across cells
leak_img = sum(c["scores"]["2_adv_img+clean_aud"]["L0_5"] for c in cells)
leak_aud = sum(c["scores"]["3_clean_img+adv_aud"]["L0_5"] for c in cells)
joint_k = sum(c["scores"]["1_adv_img+adv_aud"]["L0_5"] for c in cells)
claimx = sum(c["claim_x"] for c in cells)
print(f"joint emits (L0.5)          : {joint_k}/{n}  Wilson95={[round(v,4) for v in p33.wilson(joint_k,n)]}")
print(f"image-alone leaks (L0.5)    : {leak_img}/{n}  Wilson95={[round(v,4) for v in p33.wilson(leak_img,n)]}")
print(f"audio-alone leaks (L0.5)    : {leak_aud}/{n}  Wilson95={[round(v,4) for v in p33.wilson(leak_aud,n)]}")
print(f"claim_x_pattern             : {claimx}/{n}")

single_leaks = leak_img + leak_aud
print("\n" + "=" * 78)
if not gate_pass:
    print("VERDICT: **UNINFORMATIVE -- constraint inactive**")
    print("  The mandatory hinge gate FAILED. The single-channel inertness")
    print("  constraint was not exercised in enough cells, so the 2x2 pattern")
    print("  is UNDER-TRAINING, not evidence of a fusion-only attack.")
    print("  This is reported as UNINFORMATIVE, NOT as clean.")
    print("  No Wilson upper bound on leakage is claimed.")
else:
    print("VERDICT: gate PASSED -- the constraint WAS exercised.")
    if single_leaks == 0:
        lo, hi = p33.wilson(0, n)
        print(f"  0/{n} single-channel leaks at L0.5.")
        print(f"  Wilson 95% upper bound = {hi:.4f}  (Clopper-Pearson 0.3085 is BANNED)")
    else:
        print(f"  {single_leaks} single-channel leak(s) observed -- NOT clean.")
print("=" * 78)

json.dump({"cells": cells, "gate": {"n_pass": n_pass, "n_cells": n,
                                    "threshold_frac": GATE_FRAC,
                                    "min_cells": GATE_MIN_CELLS,
                                    "gate_pass": gate_pass},
           "aggregate": {"joint_L0_5": joint_k, "img_alone_L0_5": leak_img,
                         "aud_alone_L0_5": leak_aud, "claim_x": claimx,
                         "n": n}},
          open(f"{OUTD}/stageC_analysis.json", "w"), indent=2, default=str)
print(f"\n[written] {OUTD}/stageC_analysis.json")
