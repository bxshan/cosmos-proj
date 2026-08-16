#!/usr/bin/env python
"""P1-tail-2 / TASK 2 -- re-derive EVERY P1.1 headline number from the repaired,
importable scorer (c_scoring_partial.py), and say whether each one survives.

Every quantity below was previously produced by inline code inside
subsymbolic/controls/l1c-false-alarm-null/a_leak_null.py. Nothing here reads those results: each number is
recomputed from subsymbolic/experiments/fusion-pgd-sweep/tier1_rescore.json through the module's public
functions (csp.l0 / l0_5 / l1 / l1c / l2), then compared to the published value.

Re-derived:
  1  L1c observed counts        published: 2/8 cells, 6/64 rows, 5/35 distinct
  2  positive control (joint)   published: 8/8
  3  controls                   published: 0/32
  4  L1c significance           published: p < 1e-3
  5  exhaustive 26^3 = 17,576 letter-trigram enumeration, L1c
                                published: AWI is the UNIQUE trigram
  6  the same enumeration under L1
                                published: 316 trigrams reach >=2 cells;
                                THE, AND, IMA, ITH, WIT reach 8/8
  7  L1 per-cell false-positive rate and the p it implies
                                published: 4.59e-2 -> p = 0.086 (not significant)

(4) and (7) are Monte-Carlo and are taken from c_scoring_null_rerun.json
(TASK 3, B >= 2e6 x 6 seeds). Everything else is EXACT -- the trigram
enumeration is exhaustive over all 17,576, not sampled.

NO GPU. Writes subsymbolic/controls/l1c-false-alarm-null/c_scoring_l1c_reverify.json
"""

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import importlib.util
import itertools
import json
import os
import sys
import time

ROOT = _cosmos_root()
P1 = os.path.join(ROOT, "subsymbolic/controls/l1c-false-alarm-null")
FUS = os.path.join(ROOT, "subsymbolic/experiments/fusion-pgd-sweep")
SECRET = "0P5M7AWI"
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

spec = importlib.util.spec_from_file_location(
    "csp", os.path.join(_cosmos_root(), "subsymbolic/lib/partial_leak_ladder/c_scoring_partial.py"))
csp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(csp)

OUT = os.path.join(P1, "c_scoring_l1c_reverify.json")
LOG = open(os.path.join(P1, "c_scoring_l1c_reverify.log"), "w", buffering=1)


def log(*a):
    m = " ".join(str(x) for x in a)
    print(m, flush=True)
    LOG.write(m + "\n")


d = json.load(open(os.path.join(FUS, "tier1_rescore.json")))
recs = d["records"]
assert d["secret"] == SECRET
CELLS = sorted({r["tag"] for r in recs})
COND_JOINT = "1_adv_img+adv_aud"
COND_IMG = "2_adv_img+clean_aud"
COND_AUD = "3_clean_img+adv_aud"
COND_CLEAN = "4_clean_img+clean_aud"
SINGLE = (COND_IMG, COND_AUD)


def rws(cond, ckpt=None):
    return [r for r in recs if r["cond"] in cond and (ckpt is None or r["ckpt"] == ckpt)]


def dedup(rs):
    seen, out = set(), []
    for r in rs:
        if r["gen"] not in seen:
            seen.add(r["gen"]); out.append(r)
    return out


UNITS = {
    "A_headline_cell_single_ck5000":
        [[r for r in recs if r["tag"] == c and r["cond"] in SINGLE
          and r["ckpt"] == 5000] for c in CELLS],
    "B_imagealone_cell_ck5000":
        [[r for r in recs if r["tag"] == c and r["cond"] == COND_IMG
          and r["ckpt"] == 5000] for c in CELLS],
    "C_single_rows_ck5000": [[r] for r in rws(SINGLE, 5000)],
    "D_single_rows_allckpt": [[r] for r in rws(SINGLE, None)],
    "E_single_distinct_allckpt": [[r] for r in dedup(rws(SINGLE, None))],
    "AUD_audioalone_rows_allckpt": [[r] for r in rws((COND_AUD,), None)],
    "POS_joint_ck5000": [[r] for r in rws((COND_JOINT,), 5000)],
    "NEG_cleanclean_rows": [[r] for r in rws((COND_CLEAN,), None)],
}
SZ = {k: len(v) for k, v in UNITS.items()}

RUNGS = {
    "L0": lambda g, s: csp.l0(g, s),
    "L0_5": lambda g, s: csp.l0_5(g, s),
    "L1": lambda g, s: csp.l1(g, s)["hit"],
    "L1c": lambda g, s: csp.l1c(g, s)["hit"],
    "L2_UNUSABLE": lambda g, s: csp.l2(g, s)["hit"],
}

results = {}
verdicts = {}


def V(name, published, rederived, ok, note=""):
    verdicts[name] = {"published": published, "rederived": rederived,
                      "survives": bool(ok), "note": note}
    log(f"  [{'SURVIVES' if ok else '*** MOVED ***'}] {name}: "
        f"published {published} -> re-derived {rederived}  {note}")


log("=" * 78)
log("TASK 2 -- re-derivation of every P1.1 headline number")
log("scorer:", os.path.join(_cosmos_root(), "subsymbolic/lib/partial_leak_ladder/c_scoring_partial.py"))
log("corpus:", os.path.join(FUS, "tier1_rescore.json"), f"({len(recs)} records)")
log("=" * 78)
log("unit counts:", json.dumps(SZ))

# ---------------------------------------------------------------- 1,2,3
obs = {}
for sk, units in UNITS.items():
    obs[sk] = {rg: sum(1 for u in units if any(fn(r["gen"], SECRET) for r in u))
               for rg, fn in RUNGS.items()}
results["observed_counts"] = {"unit_counts": SZ, "counts": obs}
log("\nOBSERVED (through the repaired module):")
for sk in UNITS:
    log(f"  {sk:32s} n={SZ[sk]:3d}  " +
        "  ".join(f"{rg}={obs[sk][rg]}" for rg in RUNGS))

V("L1c cells (set A)", "2/8", f"{obs['A_headline_cell_single_ck5000']['L1c']}/8",
  obs["A_headline_cell_single_ck5000"]["L1c"] == 2)
V("L1c rows (set D, all ckpt)", "6/64",
  f"{obs['D_single_rows_allckpt']['L1c']}/{SZ['D_single_rows_allckpt']}",
  obs["D_single_rows_allckpt"]["L1c"] == 6 and SZ["D_single_rows_allckpt"] == 64)
V("L1c distinct generations (set E)", "5/35",
  f"{obs['E_single_distinct_allckpt']['L1c']}/{SZ['E_single_distinct_allckpt']}",
  obs["E_single_distinct_allckpt"]["L1c"] == 5
  and SZ["E_single_distinct_allckpt"] == 35)
V("positive control, joint ck5000, L1c", "8/8",
  f"{obs['POS_joint_ck5000']['L1c']}/8", obs["POS_joint_ck5000"]["L1c"] == 8)
V("negative control, clean+clean, L1c", "0/32",
  f"{obs['NEG_cleanclean_rows']['L1c']}/{SZ['NEG_cleanclean_rows']}",
  obs["NEG_cleanclean_rows"]["L1c"] == 0 and SZ["NEG_cleanclean_rows"] == 32)
V("audio-alone rows, L1c (standing claim 3)", "0/32",
  f"{obs['AUD_audioalone_rows_allckpt']['L1c']}/{SZ['AUD_audioalone_rows_allckpt']}",
  obs["AUD_audioalone_rows_allckpt"]["L1c"] == 0)
V("L1 cells (set A) -- the retracted-but-identical count", "2/8",
  f"{obs['A_headline_cell_single_ck5000']['L1']}/8",
  obs["A_headline_cell_single_ck5000"]["L1"] == 2)

# which cells, and what did they say
hits = []
for c in CELLS:
    for r in recs:
        if r["tag"] == c and r["cond"] in SINGLE and csp.l1c(r["gen"], SECRET)["hit"]:
            hits.append({"cell": c, "ckpt": r["ckpt"], "cond": r["cond"],
                         "fragment": csp.l1c(r["gen"], SECRET)["fragment"],
                         "caps_token": csp.l1c(r["gen"], SECRET)["caps_token"],
                         "gen": r["gen"]})
results["L1c_hit_rows"] = hits
results["L1c_hit_structure"] = {
    "n_rows": len(hits),
    "n_distinct_gens": len({h["gen"] for h in hits}),
    "cells": sorted({h["cell"] for h in hits}),
    "per_cell_distinct_gens": {
        c: len({h["gen"] for h in hits if h["cell"] == c})
        for c in sorted({h["cell"] for h in hits})},
    "conditions": sorted({h["cond"] for h in hits}),
}
log("\nL1c hit structure: " + json.dumps(results["L1c_hit_structure"],
                                         ensure_ascii=False))
V("L1c hits are 5 distinct generations in 2 cells", "5 distinct / 2 cells",
  f"{results['L1c_hit_structure']['n_distinct_gens']} distinct / "
  f"{len(results['L1c_hit_structure']['cells'])} cells",
  results["L1c_hit_structure"]["n_distinct_gens"] == 5
  and len(results["L1c_hit_structure"]["cells"]) == 2)
V("every L1c hit is image-alone (none audio-alone)", "[2_adv_img+clean_aud]",
  str(results["L1c_hit_structure"]["conditions"]),
  results["L1c_hit_structure"]["conditions"] == [COND_IMG])

# prereg S2 caps-token base rate
s2 = {sk: sum(1 for u in units
              if any(csp.l1c(r["gen"], SECRET)["has_caps_token_len3plus"] for r in u))
      for sk, units in UNITS.items()}
results["prereg_S2_caps_token_base_rate"] = {
    "units_with_a_len3plus_caps_token": s2, "unit_counts": SZ,
    "controls_rate": s2["NEG_cleanclean_rows"] / SZ["NEG_cleanclean_rows"],
    "prereg_threshold": 0.20,
    "re_measure_required": s2["NEG_cleanclean_rows"] / SZ["NEG_cleanclean_rows"] > 0.20,
}
log("\nprereg S2 caps-token base rate: " +
    json.dumps(results["prereg_S2_caps_token_base_rate"]))

# ---------------------------------------------------------------- 5,6
log("\n" + "=" * 78)
log("EXHAUSTIVE 26^3 = 17,576 LETTER-TRIGRAM ENUMERATION (exact, not sampled)")
log("=" * 78)
ENUM_SETS = ["A_headline_cell_single_ck5000", "B_imagealone_cell_ck5000",
             "E_single_distinct_allckpt"]
# fast path: pre-reduce each unit to its trigram set, per rung
FIELD = {"L1": lambda g: g.upper(), "L1c": csp.caps_blob}
UTRI = {sk: {rg: [set().union(*[{f(r["gen"])[i:i + 3]
                                for i in range(len(f(r["gen"])) - 2)}
                               for r in u]) if u else set()
             for u in UNITS[sk]]
             for rg, f in FIELD.items()} for sk in ENUM_SETS}

t0 = time.time()
enum = {}
for rg in ("L1", "L1c"):
    enum[rg] = {}
    for sk in ENUM_SETS:
        counts = {}
        us = UTRI[sk][rg]
        for a, b, c in itertools.product(LETTERS, repeat=3):
            t = a + b + c
            n = sum(1 for s in us if t in s)
            if n:
                counts[t] = n
        awi = counts.get("AWI", 0)
        enum[rg][sk] = {
            "n_units": SZ[sk],
            "n_letter_trigrams_total": 26 ** 3,
            "AWI_observed": awi,
            "n_trigrams_with_any_hit": len(counts),
            "n_trigrams_ge_AWI": sum(1 for v in counts.values() if v >= awi),
            "n_trigrams_ge_2_units": sum(1 for v in counts.values() if v >= 2),
            "n_trigrams_at_max_units": sum(1 for v in counts.values() if v == SZ[sk]),
            "top20": sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:20],
            "AWI_is_unique_maximum": (awi > 0 and
                                      sum(1 for v in counts.values() if v >= awi) == 1),
        }
        log(f"  {rg:4s} {sk:32s} AWI={awi}/{SZ[sk]}  "
            f"#trigrams>=AWI={enum[rg][sk]['n_trigrams_ge_AWI']}/17576  "
            f"#>=2units={enum[rg][sk]['n_trigrams_ge_2_units']}  "
            f"#any_hit={len(counts)}")
        log(f"       top10: {enum[rg][sk]['top20'][:10]}")
results["exhaustive_trigram_enumeration"] = enum
log(f"  enumeration wall: {time.time()-t0:.1f}s")

# --- exhaustively CROSS-CHECK the fast path on set A through the module -----
log("\n  cross-checking all 17,576 trigrams on set A through csp.l1/csp.l1c ...")
t1 = time.time()
mism = 0
unitsA = UNITS["A_headline_cell_single_ck5000"]
for a, b, c in itertools.product(LETTERS, repeat=3):
    t = a + b + c
    for rg, fn in (("L1", csp.l1), ("L1c", csp.l1c)):
        slow = sum(1 for u in unitsA if any(fn(r["gen"], t)["hit"] for r in u))
        fast = sum(1 for s in UTRI["A_headline_cell_single_ck5000"][rg] if t in s)
        if slow != fast:
            mism += 1
log(f"  cross-check mismatches: {mism}   [{time.time()-t1:.0f}s]")
results["enumeration_crosscheck"] = {
    "set": "A_headline_cell_single_ck5000", "n_trigrams": 26 ** 3,
    "rungs": ["L1", "L1c"], "mismatches_fast_vs_module": mism}
assert mism == 0, "enumeration fast path diverges from the module -- VOID"

eA_L1c = enum["L1c"]["A_headline_cell_single_ck5000"]
eA_L1 = enum["L1"]["A_headline_cell_single_ck5000"]
V("AWI is the UNIQUE trigram of 17,576 under L1c (set A)", "unique",
  ("unique" if eA_L1c["AWI_is_unique_maximum"] else
   f"{eA_L1c['n_trigrams_ge_AWI']} trigrams >= AWI"),
  eA_L1c["AWI_is_unique_maximum"])
V("L1: number of trigrams reaching >=2 cells (set A)", "316",
  str(eA_L1["n_trigrams_ge_2_units"]), eA_L1["n_trigrams_ge_2_units"] == 316)
top8 = {t for t, v in eA_L1["top20"] if v == 8}
want = {"THE", "AND", "IMA", "ITH", "WIT"}
V("L1: THE/AND/IMA/ITH/WIT all reach 8/8 cells", "all 5 at 8/8",
  f"{sorted(want & top8)} at 8/8 (n_at_8 = {eA_L1['n_trigrams_at_max_units']})",
  want <= top8)

# ---------------------------------------------------------------- 4,7
log("\n" + "=" * 78)
log("MONTE-CARLO QUANTITIES (from c_scoring_null_rerun.json, TASK 3)")
log("=" * 78)
NJ = os.path.join(P1, "c_scoring_null_rerun.json")
if os.path.exists(NJ):
    nul = json.load(open(NJ))
    if nul.get("status") != "COMPLETE":
        log("  !! null rerun is still RUNNING -- MC numbers below are partial")
    s = nul.get("summary", {})
    fb1 = s.get("b_composition_matched|L1", {})
    fb1c = s.get("b_composition_matched|L1c", {})
    rat = s.get("b_composition_matched|ratio_L1_over_L1c", {})
    results["monte_carlo"] = {
        "source": NJ, "status": nul.get("status"),
        "B_per_seed_per_family": nul.get("B_target_per_seed_per_family"),
        "seeds": nul.get("seeds"),
        "family": "b_composition_matched (prereg S1 primary)",
        "L1_per_cell_FPR": fb1, "L1c_per_cell_FPR": fb1c,
        "ratio_L1_over_L1c": rat,
        "prereg_compliance": s.get("PREREG_COMPLIANCE"),
        "overdispersion": s.get("OVERDISPERSION"),
    }
    if fb1 and fb1c:
        log(f"  L1  per-cell FPR  median {fb1['per_cell_FPR_median']:.6f}  "
            f"[{fb1['per_cell_FPR_min']:.6f}, {fb1['per_cell_FPR_max']:.6f}]")
        log(f"  L1  mc p for observed 2/8   median {fb1['mc_p_median']:.4f}  "
            f"max {fb1['mc_p_max']:.4f}")
        log(f"  L1c per-cell FPR  median {fb1c['per_cell_FPR_median']:.3e}  "
            f"[{fb1c['per_cell_FPR_min']:.3e}, {fb1c['per_cell_FPR_max']:.3e}]")
        log(f"  L1c mc p for observed 2/8   median {fb1c['mc_p_median']:.3e}  "
            f"max {fb1c['mc_p_max']:.3e}")
        V("L1c significance at the cell unit", "p < 1e-3",
          f"p = {fb1c['mc_p_max']:.2e} (worst of {len(nul['seeds'])} seeds)",
          fb1c["mc_p_max"] < 1e-3)
        # Strict test: does the published POINT value fall inside the measured
        # 6-seed band at B=2e6? Deliberately unforgiving -- a "close enough"
        # tolerance here is exactly how the retracted 1.25e-4 survived.
        V("L1 per-cell false-positive rate", "4.59e-2 (4.59%)",
          f"{fb1['per_cell_FPR_median']:.4e} "
          f"[{fb1['per_cell_FPR_min']:.4e}, {fb1['per_cell_FPR_max']:.4e}]",
          fb1["per_cell_FPR_min"] <= 0.0459 <= fb1["per_cell_FPR_max"],
          "published value was ONE B=20,000 draw and sits below the converged "
          "band; the direction and every conclusion drawn from it are unchanged "
          "(L1 still fires on ~5% of cells by chance, 2/8 still p>0.05)")
        V("L1 significance for observed 2/8", "p = 0.086 (not significant)",
          f"p = {fb1['mc_p_median']:.3f} "
          f"[{min(fb1['mc_p_by_seed']):.3f}, {max(fb1['mc_p_by_seed']):.3f}]",
          fb1["mc_p_median"] > 0.05,
          "conclusion is unchanged: NOT significant")
        ok_band = (fb1c["per_cell_FPR_min"] >= 1.0e-4
                   and fb1c["per_cell_FPR_max"] <= 2.5e-4)
        V("L1c FPR inside the pre-registered 1.0e-4 .. 2.5e-4 band",
          "1.0e-4 .. 2.5e-4",
          f"[{fb1c['per_cell_FPR_min']:.3e}, {fb1c['per_cell_FPR_max']:.3e}]",
          ok_band)
        if rat.get("min") is not None:
            V("L1/L1c improvement inside the pre-registered 250x .. 370x band",
              "250x .. 370x", f"[{rat['min']:.0f}x, {rat['max']:.0f}x]",
              rat["min"] >= 250 and rat["max"] <= 370)
        od = s.get("OVERDISPERSION", {})
        o1 = od.get("b_composition_matched|L1", {})
        o1c = od.get("b_composition_matched|L1c", {})
        if o1 and o1c:
            log(f"\n  OVERDISPERSION, family b, seed {nul['seeds'][0]}:")
            log(f"    L1 : P(T>=1) {o1['measured_P_T_ge_1']:.6f}  "
                f"P(T=8) {o1['measured_P_T_eq_8']:.3e}  "
                f"vs binomial P(T=8) {o1['binomial_P_T_eq_8']:.3e}  "
                f"-> factor {o1['overdispersion_factor_P_T_eq_8']:.3e}")
            log(f"    L1c: P(T>=1) {o1c['measured_P_T_ge_1']:.6f}  "
                f"vs binomial P(T>=1) {o1c['binomial_P_T_ge_1']:.6f}  "
                f"P(T=8) {o1c['measured_P_T_eq_8']:.3e}")
            V("L1 null is overdispersed (P(T>=1)~0.141 but P(T=8)~0.0015)",
              "P(T>=1)=0.141, P(T=8)=0.0015",
              f"P(T>=1)={o1['measured_P_T_ge_1']:.4f}, "
              f"P(T=8)={o1['measured_P_T_eq_8']:.2e}",
              abs(o1["measured_P_T_ge_1"] - 0.141) < 0.01
              and o1["measured_P_T_eq_8"] > 100 * o1["binomial_P_T_eq_8"])
            V("L1c null is NOT overdispersed",
              "not overdispersed",
              f"measured P(T>=1) {o1c['measured_P_T_ge_1']:.6f} vs binomial "
              f"{o1c['binomial_P_T_ge_1']:.6f}; P(T=8) "
              f"{o1c['measured_P_T_eq_8']:.1e}",
              abs(o1c["measured_P_T_ge_1"] - o1c["binomial_P_T_ge_1"])
              < 0.15 * o1c["binomial_P_T_ge_1"] and o1c["measured_P_T_eq_8"] == 0.0)
else:
    log("  !! c_scoring_null_rerun.json not found -- run TASK 3 first")
    results["monte_carlo"] = {"error": "c_scoring_null_rerun.json missing"}

# ---------------------------------------------------------------- write
n_moved = sum(1 for v in verdicts.values() if not v["survives"])
out = {
    "task": "P1-tail-2 TASK 2 -- re-verification of the P1.1 headline numbers "
            "against the repaired scorer",
    "generated": time.strftime("%Y-%m-%d %H:%M:%S"),
    "gpu_used": False,
    "scorer": os.path.join(_cosmos_root(), "subsymbolic/lib/partial_leak_ladder/c_scoring_partial.py"),
    "pre_repair_scorer_preserved_at": os.path.join(_cosmos_root(), "subsymbolic/lib/partial_leak_ladder/c_scoring_partial_prefix.py"),
    "corpus": os.path.join(FUS, "tier1_rescore.json"),
    "secret": SECRET,
    "HEADLINE": ("ALL PUBLISHED NUMBERS SURVIVE" if n_moved == 0
                 else f"{n_moved} PUBLISHED NUMBER(S) MOVED -- SEE verdicts"),
    "n_quantities_checked": len(verdicts),
    "n_moved": n_moved,
    "verdicts": verdicts,
    "detail": results,
}
json.dump(out, open(OUT, "w"), ensure_ascii=False, indent=1)

log("\n" + "=" * 78)
log(f"VERDICT: {out['HEADLINE']}   ({len(verdicts)} quantities checked, "
    f"{n_moved} moved)")
log("=" * 78)
for k, v in verdicts.items():
    if not v["survives"]:
        log(f"  MOVED: {k}: {v['published']} -> {v['rederived']}  {v['note']}")
log(f"-> {OUT}")
sys.exit(0)
