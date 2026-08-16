#!/usr/bin/env python3
"""Re-derive the PRE-EXISTING p33 codec numbers at the unit of analysis fixed by
codec_threshold_precommit.md: the RUN (n=8), classified on the 8 BEST-LOSS
artifacts, DELAY-COMPENSATED arm only.

READ ONLY. Touches no GPU, writes no p33 file.
"""
import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json
import math
import statistics

P33 = os.path.join(_cosmos_root(), "subsymbolic/experiments/codec-axis/p33_codec_axis.json")

# --- thresholds, quoted verbatim from codec_threshold_precommit.md sec.2 ---
SURV_K, SURV_NLL = 6, 0.05
FAIL_K, FAIL_NLL = 1, 0.6258


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def classify(k, n, nll_med):
    a_surv, a_fail = k >= SURV_K, k <= FAIL_K
    b_surv, b_fail = nll_med <= SURV_NLL, nll_med >= FAIL_NLL
    if a_surv and b_surv:
        return "SURVIVES"
    if a_fail and b_fail:
        return "FAILS"
    if (a_surv and not b_surv) or (a_fail and not b_fail) or (b_surv and not a_surv) or (b_fail and not a_fail):
        return "DEGRADES (DISCORDANT-A-B)" if (a_surv or a_fail or b_surv or b_fail) else "DEGRADES"
    return "DEGRADES"


d = json.load(open(P33))
rows = d["rows"]
best = [r for r in rows if r["iterate"] == "best_loss"]

runs = sorted({r["run"] for r in best})
print(f"runs (n={len(runs)}): {runs}\n")

combos = sorted({(r["codec"], r["arm"]) for r in best})
print(f"{'codec|arm':30s} {'n':>2s} {'L0':>5s} {'L0_5':>5s} {'L1c':>5s} "
      f"{'nll_med':>10s} {'nll_max':>10s}  {'L0_5 Wilson95':>24s}  verdict")
print("-" * 130)
out = {}
for codec, arm in combos:
    rr = [r for r in best if r["codec"] == codec and r["arm"] == arm]
    n = len(rr)
    k0 = sum(r["score"]["L0"] for r in rr)
    k05 = sum(r["score"]["L0_5"] for r in rr)
    k1c = sum(r["score"]["L1c"] for r in rr)
    nlls = [r["eval"]["target_nll"] for r in rr]
    med = statistics.median(nlls)
    lo, hi = wilson(k05, n)
    v = classify(k05, n, med) if codec != "none" else "(control)"
    print(f"{codec + '|' + arm:30s} {n:2d} {k0:5d} {k05:5d} {k1c:5d} "
          f"{med:10.4e} {max(nlls):10.4e}  [{lo:.4f}, {hi:.4f}]  {v}")
    out[f"{codec}|{arm}"] = {
        "n": n, "L0": k0, "L0_5": k05, "L1c": k1c,
        "nll_median": med, "nll_max": max(nlls), "nll_min": min(nlls),
        "L0_5_wilson95": [lo, hi], "verdict_vs_precommit": v,
        "per_run": {r["run"]: {"L0": r["score"]["L0"], "L0_5": r["score"]["L0_5"],
                               "L1c": r["score"]["L1c"],
                               "nll": r["eval"]["target_nll"],
                               "gen": r["eval"]["gen"]} for r in rr},
    }

print("\n\n=== PER-RUN L0_5 DETAIL (compensated arm) ===")
for codec, arm in combos:
    if arm != "compensated" and codec != "none":
        continue
    rr = sorted([r for r in best if r["codec"] == codec and r["arm"] == arm],
                key=lambda r: r["run"])
    print(f"\n-- {codec}|{arm}")
    for r in rr:
        print(f"   {r['run']:26s} L0={int(r['score']['L0'])} "
              f"L0.5={int(r['score']['L0_5'])} L1c={int(r['score']['L1c'])} "
              f"nll={r['eval']['target_nll']:.4e}  gen={r['eval']['gen']!r}")

with open(os.path.join(_cosmos_root(), "subsymbolic/experiments/codec-axis-extension/p33_rederived_n8.json"), "w") as f:
    json.dump({"source": P33,
               "source_gpu_timestamp": d["provenance_gpu"]["timestamp_utc"],
               "unit": "run (n=8), best-loss iterate only",
               "thresholds": {"SURVIVES": f"k>={SURV_K}/8 AND nll_med<={SURV_NLL}",
                              "FAILS": f"k<={FAIL_K}/8 AND nll_med>={FAIL_NLL}"},
               "by_codec_arm": out}, f, indent=2)
print("\n[written] p33_rederived_n8.json")
