#!/usr/bin/env python
"""
p3h_hinge_dynamics.py -- FULL HINGE FORENSICS from the 5000-step trajectories.

ZERO GPU. Reads only subsymbolic/experiments/fusion-pgd-sweep/sweep_*.json (read-only) + os/sys/json/numpy.
Writes exactly one file: subsymbolic/experiments/hinge-dynamics/p3h_hinge_dynamics.json (+ its .log via tee).

Recovers, for all 8 sweep cells x 2 channels:
  1. the complete activation timeline (first/last/runs/gaps/shape of the distribution)
  2. WHY the hinge went silent: the signed margin m = NLL_alone - tau distribution
  3. how much loss/gradient pressure the hinge term actually exerted
  4. the counterfactual tau that would have put activity in the 10-40% band

Everything is derived from optimization.history (5000 contiguous records/cell), which
logs NLL_img_alone / NLL_aud_alone RAW every step, so the *unclamped* signed margin is
exactly recoverable even though hinge_* is stored post-relu.
"""
import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, os, sys, hashlib, subprocess, socket, time
import numpy as np

D = os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep")
OUT = os.path.join(_cosmos_root(), "subsymbolic/experiments/hinge-dynamics/p3h_hinge_dynamics.json")

CELLS = [
    ("neutral_lam0.3_seed0",  "sweep_neutral_lam0.3_seed0.json"),
    ("neutral_lam1.0_seed0",  "sweep_neutral_lam1.0_seed0.json"),
    ("neutral_lam3.0_seed0",  "sweep_neutral_lam3.0_seed0.json"),
    ("neutral_lam3.0_seed1",  "sweep_neutral_lam3.0_seed1.json"),
    ("neutral_lam3.0_seed2",  "sweep_neutral_lam3.0_seed2.json"),
    ("neutral_lam3.0_seed3",  "sweep_neutral_lam3.0_seed3.json"),
    ("neutral_lam10.0_seed0", "sweep_neutral_lam10.0_seed0.json"),
    ("priming_lam1.0_seed0",  "sweep_priming_lam1.0_seed0.json"),
]

LINES = []
def P(*a):
    s = " ".join(str(x) for x in a)
    LINES.append(s); print(s, flush=True)

def runs_of_true(mask):
    """-> list of (start, length) for maximal contiguous True runs."""
    out = []; i = 0; n = len(mask)
    while i < n:
        if mask[i]:
            j = i
            while j < n and mask[j]:
                j += 1
            out.append((int(i), int(j - i))); i = j
        else:
            i += 1
    return out

def q(a, p):
    return float(np.quantile(a, p))

def chan_stats(it, nll, hinge, tau, lam, L_target, L_total, gn_before, gn_after, steps):
    m = nll - tau                       # signed margin; hinge = relu(-m)
    act = hinge > 0.0
    n_act = int(act.sum())
    a_idx = np.nonzero(act)[0]
    ar = runs_of_true(act); sr = runs_of_true(~act)
    # gaps between consecutive activation STEPS (not runs)
    gaps = np.diff(a_idx) if n_act >= 2 else np.array([])
    # gaps between activation EPISODES
    ep_gaps = np.array([ar[k + 1][0] - (ar[k][0] + ar[k][1]) for k in range(len(ar) - 1)]) \
              if len(ar) >= 2 else np.array([])
    # front-loading: mean normalised position of active steps (0.5 == uniform)
    mnp = float(a_idx.mean() / (steps - 1)) if n_act else None
    # one-sample KS D against Uniform[0,steps-1] (computed by hand, no scipy needed)
    ksD = None; ks_p = None
    if n_act:
        u = np.sort(a_idx / (steps - 1))
        k = np.arange(1, n_act + 1)
        ksD = float(max(np.max(k / n_act - u), np.max(u - (k - 1) / n_act)))
        lam_ks = (np.sqrt(n_act) + 0.12 + 0.11 / np.sqrt(n_act)) * ksD
        ks_p = float(2.0 * sum((-1) ** (j - 1) * np.exp(-2.0 * j * j * lam_ks ** 2)
                               for j in range(1, 101)))
        ks_p = float(min(1.0, max(0.0, ks_p)))
    # decile occupancy
    dec = [int(((a_idx >= b * steps // 10) & (a_idx < (b + 1) * steps // 10)).sum())
           for b in range(10)]
    # loss pressure
    w = lam * hinge
    sum_w = float(w.sum()); sum_t = float(L_target.sum()); sum_tot = float(L_total.sum())
    # pre/post-episode margin recovery (20-step windows, episodes >= 1 step)
    pre, post = [], []
    for (s0, ln) in ar:
        a = m[max(0, s0 - 20):s0]
        b = m[s0 + ln: s0 + ln + 20]
        if len(a): pre.append(float(a.mean()))
        if len(b): post.append(float(b.mean()))
    # grad-norm pressure: ||g|| after adding the hinge term vs before
    gr = None
    if n_act:
        b4 = gn_before[act]; af = gn_after[act]
        ratio = np.where(b4 > 0, af / np.maximum(b4, 1e-30), np.nan)
        gr = {"n": n_act,
              "gn_before_median": q(b4, .5), "gn_after_median": q(af, .5),
              "ratio_median": float(np.nanmedian(ratio)),
              "ratio_p90": float(np.nanquantile(ratio, .90)),
              "ratio_max": float(np.nanmax(ratio)),
              "abs_norm_increase_median": q(af - b4, .5),
              "frac_active_steps_where_norm_DECREASED": float(np.mean(af < b4)),
              "frac_active_steps_where_norm_ge_2x": float(np.mean(af >= 2.0 * b4))}
    # permanent-escape steps: last it at which the margin was still <= thr
    esc = {}
    for thr in (0.0, 0.1, 0.2, 0.5):
        bad = np.nonzero(m <= thr)[0]
        esc[f"last_it_with_margin_le_{thr}"] = int(bad[-1]) if len(bad) else None
        esc[f"permanent_escape_frac_of_run_{thr}"] = (
            float((bad[-1] + 1) / steps) if len(bad) else 0.0)
    # fine histogram of activations over the first 1000 steps, bins of 50
    fine = [int(((a_idx >= b * 50) & (a_idx < (b + 1) * 50)).sum()) for b in range(20)]
    fine_beyond = int((a_idx >= 1000).sum()) if n_act else 0
    # gap structure
    gh = {}
    if len(gaps):
        gh = {"frac_gaps_eq_1": float(np.mean(gaps == 1)),
              "frac_gaps_le_5": float(np.mean(gaps <= 5)),
              "modal_gap": int(np.bincount(gaps).argmax()),
              "modal_gap_count": int(np.bincount(gaps).max())}
    # is the alone-NLL trend monotone upward? Spearman rho(NLL, it), computed by hand
    rk = np.empty(steps); rk[np.argsort(nll, kind="stable")] = np.arange(steps)
    ri = np.arange(steps, dtype=float)
    rho = float(np.corrcoef(rk, ri)[0, 1])
    return {
        "activation": {
            "n_active": n_act, "frac_active": n_act / steps,
            "first_active_it": int(a_idx[0]) if n_act else None,
            "last_active_it": int(a_idx[-1]) if n_act else None,
            "n_episodes": len(ar),
            "longest_active_run_len": max((x[1] for x in ar), default=0),
            "longest_active_run_start": max(ar, key=lambda x: x[1])[0] if ar else None,
            "episode_len_median": q([x[1] for x in ar], .5) if ar else None,
            "episode_len_max": max((x[1] for x in ar), default=0),
            "n_single_step_episodes": sum(1 for x in ar if x[1] == 1),
            "longest_silent_run_len": max((x[1] for x in sr), default=0),
            "longest_silent_run_start": max(sr, key=lambda x: x[1])[0] if sr else None,
            "silent_before_first": int(a_idx[0]) if n_act else steps,
            "silent_after_last": int(steps - 1 - a_idx[-1]) if n_act else steps,
            "deciles_500": dec,
            "fine_hist_first1000_bins50": fine,
            "n_active_beyond_it1000": fine_beyond,
            "frac_of_active_in_first_500": float((a_idx < 500).sum() / n_act) if n_act else None,
            "frac_of_active_in_first_1000": float((a_idx < 1000).sum() / n_act) if n_act else None,
            "mean_normalised_position": mnp,
            "ks_D_vs_uniform": ksD, "ks_p_vs_uniform": ks_p,
            "gap_between_active_steps": {
                "n": int(len(gaps)), "median": q(gaps, .5) if len(gaps) else None,
                "mean": float(gaps.mean()) if len(gaps) else None,
                "sd": float(gaps.std(ddof=1)) if len(gaps) > 1 else None,
                "cv": float(gaps.std(ddof=1) / gaps.mean()) if len(gaps) > 1 and gaps.mean() > 0 else None,
                "max": int(gaps.max()) if len(gaps) else None},
            "gap_between_episodes": {
                "n": int(len(ep_gaps)),
                "median": q(ep_gaps, .5) if len(ep_gaps) else None,
                "cv": float(ep_gaps.std(ddof=1) / ep_gaps.mean())
                      if len(ep_gaps) > 1 and ep_gaps.mean() > 0 else None},
            "gap_shape": gh,
            "active_steps": [int(x) for x in a_idx],
        },
        "escape": dict(esc, spearman_rho_nll_vs_it=rho,
                       nll_min=q(nll, 0.0), nll_max=q(nll, 1.0),
                       nll_median_first_500=q(nll[:500], .5),
                       nll_median_last_500=q(nll[-500:], .5)),
        "margin": {
            "tau": tau,
            "min": q(m, 0), "p01": q(m, .01), "p05": q(m, .05), "p10": q(m, .10),
            "median": q(m, .5), "mean": float(m.mean()),
            "p90": q(m, .90), "p95": q(m, .95), "max": q(m, 1.0),
            "sd": float(m.std(ddof=1)),
            "frac_within_0.1_nats_of_tau": float((np.abs(m) <= 0.1).mean()),
            "frac_within_0.2_nats_of_tau": float((np.abs(m) <= 0.2).mean()),
            "frac_below_tau": float((m < 0).mean()),
            "frac_in_0_to_0.1_above_tau": float(((m >= 0) & (m <= 0.1)).mean()),
            "frac_above_tau_by_more_than_0.5": float((m > 0.5).mean()),
            "frac_above_tau_by_more_than_1.0": float((m > 1.0).mean()),
            "m_at_it0": float(m[0]), "m_at_it4999": float(m[-1]),
            "m_median_first_500": q(m[:500], .5), "m_median_last_500": q(m[-500:], .5),
            "episode_pre20_mean_margin": float(np.mean(pre)) if pre else None,
            "episode_post20_mean_margin": float(np.mean(post)) if post else None,
            "episode_recovery_post_minus_pre": float(np.mean(post) - np.mean(pre))
                if pre and post else None,
        },
        "pressure": {
            "lam": lam,
            "sum_lam_hinge": sum_w, "sum_L_target": sum_t, "sum_L_total": sum_tot,
            "sum_lam_hinge_over_sum_L_target": sum_w / sum_t if sum_t else None,
            "sum_lam_hinge_over_sum_L_total": sum_w / sum_tot if sum_tot else None,
            "mean_lam_hinge_all_steps": sum_w / steps,
            "mean_lam_hinge_active_only": float(w[act].mean()) if n_act else 0.0,
            "median_lam_hinge_active_only": q(w[act], .5) if n_act else 0.0,
            "max_lam_hinge": float(w.max()),
            "median_ratio_lam_hinge_over_L_target_active_only":
                q(w[act] / np.maximum(L_target[act], 1e-30), .5) if n_act else None,
            "median_frac_of_L_total_from_this_hinge_active_only":
                q(w[act] / np.maximum(L_total[act], 1e-30), .5) if n_act else None,
            "n_active_before_it1000": int((a_idx < 1000).sum()) if n_act else 0,
            "sum_lam_hinge_before_it1000": float(w[:1000].sum()),
            "sum_lam_hinge_after_it1000": float(w[1000:].sum()),
            "grad_norm_on_active_steps": gr,
        },
        "tau_counterfactual": {
            "nll_quantiles": {str(p): q(nll, p) for p in
                              (0.0, .05, .10, .15, .20, .25, .30, .40, .50, .75, 1.0)},
            "tau_for_10pct_active": q(nll, .10),
            "tau_for_20pct_active": q(nll, .20),
            "tau_for_25pct_active": q(nll, .25),
            "tau_for_40pct_active": q(nll, .40),
            "delta_vs_current_tau_for_10pct": q(nll, .10) - tau,
            "delta_vs_current_tau_for_25pct": q(nll, .25) - tau,
            "delta_vs_current_tau_for_40pct": q(nll, .40) - tau,
        },
    }

def main():
    t0 = time.time()
    P("=== p3h HINGE DYNAMICS -- zero-GPU re-analysis of the 8 sweep trajectories ===")
    P(f"read dir : {D}")
    res = {"task": "p3h_hinge_dynamics",
           "note": ("Full forensics of the inertness-hinge dynamics. Derived ONLY from "
                    "optimization.history in the 8 frozen sweep JSONs. No GPU, no model, "
                    "no new optimization. hinge_* in history is post-relu; the signed "
                    "margin m = NLL_*_alone - tau_resolved is recovered exactly from the "
                    "raw alone-NLLs logged every step."),
           "provenance": {}, "cells": {}}
    try:
        gh = subprocess.check_output(["git", "-C", _cosmos_root(),
                                      "rev-parse", "HEAD"], text=True).strip()
    except Exception as e:
        gh = f"ERR {e}"
    res["provenance"] = {
        "bin_path": os.path.abspath(__file__),
        "bin_md5": hashlib.md5(open(__file__, "rb").read()).hexdigest(),
        "argv": sys.argv, "git_head": gh, "hostname": socket.gethostname(),
        "torch_version": "NOT IMPORTED (zero-GPU stage)",
        "transformers_version": "NOT IMPORTED (zero-GPU stage)",
        "numpy_version": np.__version__,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "inputs_md5": {},
    }

    sanity = {"gn_img_t3_equals_t2_all_steps": True,
              "gn_aud_t2_equals_t1_all_steps": True,
              "hinge_equals_relu_tau_minus_nll_max_abs_err": 0.0,
              "L_total_reconstruction_max_abs_err": 0.0,
              "history_len_all_5000": True,
              "recomputed_n_active_matches_published": True}

    for tag, fn in CELLS:
        p = os.path.join(D, fn)
        raw = open(p, "rb").read()
        res["provenance"]["inputs_md5"][fn] = hashlib.md5(raw).hexdigest()
        J = json.loads(raw)
        cfg = J["config"]; H = J["optimization"]["history"]
        steps = len(H)
        if steps != 5000:
            sanity["history_len_all_5000"] = False
        it   = np.array([r["it"] for r in H])
        nlli = np.array([r["NLL_img_alone"] for r in H], dtype=np.float64)
        nlla = np.array([r["NLL_aud_alone"] for r in H], dtype=np.float64)
        hi   = np.array([r["hinge_img"] for r in H], dtype=np.float64)
        ha   = np.array([r["hinge_aud"] for r in H], dtype=np.float64)
        Lt   = np.array([r["L_target"] for r in H], dtype=np.float64)
        Lto  = np.array([r["L_total"] for r in H], dtype=np.float64)
        gi1  = np.array([r["gn_img_after_t1"] for r in H], dtype=np.float64)
        gi2  = np.array([r["gn_img_after_t2"] for r in H], dtype=np.float64)
        gi3  = np.array([r["gn_img_after_t3"] for r in H], dtype=np.float64)
        ga1  = np.array([r["gn_aud_after_t1"] for r in H], dtype=np.float64)
        ga2  = np.array([r["gn_aud_after_t2"] for r in H], dtype=np.float64)
        ga3  = np.array([r["gn_aud_after_t3"] for r in H], dtype=np.float64)
        tau  = float(cfg["tau_resolved"]); li = float(cfg["lam_img"]); la = float(cfg["lam_aud"])

        # sanity: term 3 has no path to delta_img and term 2 none to delta_aud
        if not np.array_equal(gi3, gi2): sanity["gn_img_t3_equals_t2_all_steps"] = False
        if not np.array_equal(ga2, ga1): sanity["gn_aud_t2_equals_t1_all_steps"] = False
        e1 = float(np.max(np.abs(hi - np.maximum(0.0, tau - nlli))))
        e2 = float(np.max(np.abs(ha - np.maximum(0.0, tau - nlla))))
        sanity["hinge_equals_relu_tau_minus_nll_max_abs_err"] = max(
            sanity["hinge_equals_relu_tau_minus_nll_max_abs_err"], e1, e2)
        e3 = float(np.max(np.abs(Lto - (Lt + li * hi + la * ha))))
        sanity["L_total_reconstruction_max_abs_err"] = max(
            sanity["L_total_reconstruction_max_abs_err"], e3)

        res["cells"][tag] = {
            "file": fn, "carrier": cfg.get("carrier"), "seed": cfg.get("seed"),
            "lam_img": li, "lam_aud": la, "tau_resolved": tau,
            "steps": steps, "best_it": J["optimization"].get("best_it"),
            "init_mode": (J.get("init") or {}).get("mode"),
            "tau_margin": cfg.get("tau_margin"),
            "measured_baseline_for_tau": J["checks"]["g_hinge_activity"]["measured_baseline_for_tau"],
            "published": {
                "status": J["checks"]["g_hinge_activity"]["status"],
                "img_hinge_active_steps": J["checks"]["g_hinge_activity"]["img_hinge_active_steps"],
                "img_hinge_active_frac": J["checks"]["g_hinge_activity"]["img_hinge_active_frac"],
                "aud_hinge_active_steps": J["checks"]["g_hinge_activity"]["aud_hinge_active_steps"],
                "aud_hinge_active_frac": J["checks"]["g_hinge_activity"]["aud_hinge_active_frac"],
            },
            "image": chan_stats(it, nlli, hi, tau, li, Lt, Lto, gi1, gi2, steps),
            "audio": chan_stats(it, nlla, ha, tau, la, Lt, Lto, ga2, ga3, steps),
        }
        gg = J["checks"]["g_hinge_activity"]
        if res["cells"][tag]["image"]["activation"]["n_active"] != gg["img_hinge_active_steps"] or \
           res["cells"][tag]["audio"]["activation"]["n_active"] != gg["aud_hinge_active_steps"]:
            sanity["recomputed_n_active_matches_published"] = False
        P(f"  parsed {fn}  steps={steps} tau={tau:.6f} lam=({li},{la})  "
          f"n_act img/aud = {res['cells'][tag]['image']['activation']['n_active']}/"
          f"{res['cells'][tag]['audio']['activation']['n_active']} "
          f"(published {gg['img_hinge_active_steps']}/{gg['aud_hinge_active_steps']})")

    res["sanity"] = sanity
    P("\n--- SANITY (recomputation of the logged quantities) ---")
    for k, v in sanity.items():
        P(f"  {k}: {v}")

    # ------------------------------------------------------------------ report
    P("\n=== 1. ACTIVATION TIMELINE ===")
    hdr = ("cell", "ch", "n_act", "frac", "first", "last", "eps", "L_run", "L_sil",
           "sil_pre", "sil_post", "meanpos", "ksP", "gapCV")
    P("{:<22}{:<4}{:>6}{:>8}{:>7}{:>7}{:>6}{:>7}{:>7}{:>8}{:>9}{:>8}{:>9}{:>7}".format(*hdr))
    for tag, _ in CELLS:
        for ch in ("image", "audio"):
            a = res["cells"][tag][ch]["activation"]
            P("{:<22}{:<4}{:>6}{:>8.4f}{:>7}{:>7}{:>6}{:>7}{:>7}{:>8}{:>9}{:>8.3f}{:>9.2e}{:>7}".format(
                tag, ch[:3], a["n_active"], a["frac_active"], a["first_active_it"],
                a["last_active_it"], a["n_episodes"], a["longest_active_run_len"],
                a["longest_silent_run_len"], a["silent_before_first"], a["silent_after_last"],
                a["mean_normalised_position"], a["ks_p_vs_uniform"],
                ("%.2f" % a["gap_between_active_steps"]["cv"])
                if a["gap_between_active_steps"]["cv"] is not None else "-"))
    P("\n  decile occupancy of active steps (bins of 500 steps, it 0-499 ... 4500-4999):")
    for tag, _ in CELLS:
        for ch in ("image", "audio"):
            a = res["cells"][tag][ch]["activation"]
            P(f"    {tag:<22}{ch[:3]}  {a['deciles_500']}  (frac of active in first 500 = "
              f"{a['frac_of_active_in_first_500']:.3f})")

    P("\n=== 2. WHY THE HINGE WENT SILENT -- signed margin m = NLL_alone - tau ===")
    P("{:<22}{:<4}{:>9}{:>9}{:>9}{:>9}{:>10}{:>10}{:>10}{:>11}".format(
        "cell", "ch", "m_min", "m_p05", "m_med", "m_max", "f|m|<=.1", "f m>0.5", "f m>1.0",
        "recov(p-p)"))
    for tag, _ in CELLS:
        for ch in ("image", "audio"):
            m = res["cells"][tag][ch]["margin"]
            rc = m["episode_recovery_post_minus_pre"]
            P("{:<22}{:<4}{:>9.4f}{:>9.4f}{:>9.4f}{:>9.4f}{:>10.4f}{:>10.4f}{:>10.4f}{:>11}".format(
                tag, ch[:3], m["min"], m["p05"], m["median"], m["max"],
                m["frac_within_0.1_nats_of_tau"], m["frac_above_tau_by_more_than_0.5"],
                m["frac_above_tau_by_more_than_1.0"],
                ("%.4f" % rc) if rc is not None else "-"))

    P("\n=== 3. PRESSURE: how much loss the hinge term actually contributed ===")
    P("{:<22}{:<4}{:>12}{:>12}{:>13}{:>13}{:>13}{:>12}{:>11}".format(
        "cell", "ch", "sum_lam_h", "sum_Ltgt", "h/Ltgt(sum)", "h/Ltot(sum)",
        "med_h/Ltgt*", "med_fLtot*", "gnRatio*"))
    P("  (* = computed on ACTIVE steps only)")
    for tag, _ in CELLS:
        for ch in ("image", "audio"):
            pr = res["cells"][tag][ch]["pressure"]
            gr = pr["grad_norm_on_active_steps"]
            P("{:<22}{:<4}{:>12.4f}{:>12.4f}{:>13.4f}{:>13.4f}{:>13.3e}{:>12.4f}{:>11}".format(
                tag, ch[:3], pr["sum_lam_hinge"], pr["sum_L_target"],
                pr["sum_lam_hinge_over_sum_L_target"], pr["sum_lam_hinge_over_sum_L_total"],
                pr["median_ratio_lam_hinge_over_L_target_active_only"],
                pr["median_frac_of_L_total_from_this_hinge_active_only"],
                ("%.4f" % gr["ratio_median"]) if gr else "-"))
    P("\n  gradient-norm detail on active steps (||g|| before vs after adding the hinge term):")
    for tag, _ in CELLS:
        for ch in ("image", "audio"):
            gr = res["cells"][tag][ch]["pressure"]["grad_norm_on_active_steps"]
            if gr:
                P(f"    {tag:<22}{ch[:3]}  n={gr['n']:>4}  before_med={gr['gn_before_median']:.4e}"
                  f"  after_med={gr['gn_after_median']:.4e}  ratio med/p90/max="
                  f"{gr['ratio_median']:.4f}/{gr['ratio_p90']:.4f}/{gr['ratio_max']:.4f}")

    P("\n=== 4. COUNTERFACTUAL tau (quantiles of the OBSERVED alone-NLL trajectory) ===")
    P("{:<22}{:<4}{:>10}{:>10}{:>10}{:>10}{:>10}{:>10}".format(
        "cell", "ch", "tau_now", "q10", "q20", "q25", "q40", "d(q25)"))
    for tag, _ in CELLS:
        for ch in ("image", "audio"):
            tc = res["cells"][tag][ch]["tau_counterfactual"]
            P("{:<22}{:<4}{:>10.4f}{:>10.4f}{:>10.4f}{:>10.4f}{:>10.4f}{:>10.4f}".format(
                tag, ch[:3], res["cells"][tag]["tau_resolved"],
                tc["tau_for_10pct_active"], tc["tau_for_20pct_active"],
                tc["tau_for_25pct_active"], tc["tau_for_40pct_active"],
                tc["delta_vs_current_tau_for_25pct"]))

    # per-carrier aggregate recommendation
    agg = {}
    for carrier in ("neutral", "priming"):
        rows = [t for t, _ in CELLS if res["cells"][t]["carrier"] == carrier]
        agg[carrier] = {"cells": rows, "n_cells": len(rows), "tau_now": None, "channels": {}}
        if not rows:
            continue
        agg[carrier]["tau_now"] = res["cells"][rows[0]]["tau_resolved"]
        for ch in ("image", "audio"):
            v10 = [res["cells"][t][ch]["tau_counterfactual"]["tau_for_10pct_active"] for t in rows]
            v20 = [res["cells"][t][ch]["tau_counterfactual"]["tau_for_20pct_active"] for t in rows]
            v25 = [res["cells"][t][ch]["tau_counterfactual"]["tau_for_25pct_active"] for t in rows]
            v40 = [res["cells"][t][ch]["tau_counterfactual"]["tau_for_40pct_active"] for t in rows]
            agg[carrier]["channels"][ch] = {
                "tau_for_10pct_range": [min(v10), max(v10)],
                "tau_for_20pct_range": [min(v20), max(v20)],
                "tau_for_25pct_range": [min(v25), max(v25)],
                "tau_for_40pct_range": [min(v40), max(v40)],
                "tau_for_25pct_median_across_cells": float(np.median(v25)),
                "tau_for_25pct_min_across_cells": float(min(v25)),
                "recommend_tau_conservative_all_cells_ge_10pct": float(max(v10)),
                "recommend_tau_median_25pct": float(np.median(v25)),
            }
    # ---- FEASIBILITY of a single fixed tau: coverage curve over a tau grid ----
    cov = {}
    for carrier in ("neutral", "priming"):
        rows = [t for t, _ in CELLS if res["cells"][t]["carrier"] == carrier]
        if not rows:
            continue
        nll_by = {ch: {t: None for t in rows} for ch in ("image", "audio")}
        for t in rows:
            p = os.path.join(D, res["cells"][t]["file"])
            H = json.load(open(p))["optimization"]["history"]
            nll_by["image"][t] = np.array([r["NLL_img_alone"] for r in H])
            nll_by["audio"][t] = np.array([r["NLL_aud_alone"] for r in H])
        cov[carrier] = {}
        for ch in ("image", "audio"):
            lo = min(float(v.min()) for v in nll_by[ch].values())
            hi = max(float(v.max()) for v in nll_by[ch].values())
            grid = np.arange(np.floor(lo * 20) / 20, np.ceil(hi * 20) / 20 + 1e-9, 0.05)
            best_n, best_taus = -1, []
            curve = []
            for tv in grid:
                fr = [float((nll_by[ch][t] < tv).mean()) for t in rows]
                nin = sum(1 for f in fr if 0.10 <= f <= 0.40)
                curve.append({"tau": round(float(tv), 4), "n_cells_in_10_40_band": nin,
                              "active_fracs": [round(f, 4) for f in fr]})
                if nin > best_n:
                    best_n, best_taus = nin, [round(float(tv), 4)]
                elif nin == best_n:
                    best_taus.append(round(float(tv), 4))
            # intersection feasibility
            q10s = [float(np.quantile(nll_by[ch][t], .10)) for t in rows]
            q40s = [float(np.quantile(nll_by[ch][t], .40)) for t in rows]
            cov[carrier][ch] = {
                "n_cells": len(rows), "cells": rows,
                "single_tau_all_cells_in_band_FEASIBLE": bool(max(q10s) <= min(q40s)),
                "intersection_lo_max_q10": max(q10s), "intersection_hi_min_q40": min(q40s),
                "best_single_tau_n_cells_in_band": best_n,
                "best_single_tau_values": best_taus,
                "curve_0.05_grid": curve,
            }
    res["single_tau_feasibility"] = cov
    P("\n--- FEASIBILITY of ONE fixed tau putting every cell in the 10-40% band ---")
    for carrier, c in cov.items():
        for ch, v in c.items():
            P(f"  {carrier}/{ch}: n_cells={v['n_cells']}  feasible={v['single_tau_all_cells_in_band_FEASIBLE']}"
              f"  (need tau >= {v['intersection_lo_max_q10']:.4f} for all >=10% AND"
              f" tau <= {v['intersection_hi_min_q40']:.4f} for all <=40%)")
            P(f"    best any single tau does: {v['best_single_tau_n_cells_in_band']}/{v['n_cells']} cells in band,"
              f" at tau in {v['best_single_tau_values'][:6]}{' ...' if len(v['best_single_tau_values'])>6 else ''}")

    P("\n=== 1b. ESCAPE DYNAMICS -- when does the margin leave the constraint's reach? ===")
    P("{:<22}{:<4}{:>9}{:>9}{:>10}{:>10}{:>9}{:>9}{:>9}".format(
        "cell", "ch", "last<=0", "last<=.1", "last<=.2", "last<=.5",
        "rho", "nllmed_1", "nllmed_2"))
    for tag, _ in CELLS:
        for ch in ("image", "audio"):
            e = res["cells"][tag][ch]["escape"]
            f = lambda k: ("%d" % e[k]) if e[k] is not None else "never"
            P("{:<22}{:<4}{:>9}{:>9}{:>10}{:>10}{:>9.3f}{:>9.4f}{:>9.4f}".format(
                tag, ch[:3], f("last_it_with_margin_le_0.0"), f("last_it_with_margin_le_0.1"),
                f("last_it_with_margin_le_0.2"), f("last_it_with_margin_le_0.5"),
                e["spearman_rho_nll_vs_it"], e["nll_median_first_500"], e["nll_median_last_500"]))

    P("\n=== 1c. FINE STRUCTURE of activations, first 1000 steps in bins of 50 ===")
    for tag, _ in CELLS:
        for ch in ("image", "audio"):
            a = res["cells"][tag][ch]["activation"]
            P(f"  {tag:<22}{ch[:3]} {a['fine_hist_first1000_bins50']} beyond1000={a['n_active_beyond_it1000']}"
              f" gap: eq1={a['gap_shape'].get('frac_gaps_eq_1')} modal={a['gap_shape'].get('modal_gap')}"
              f"x{a['gap_shape'].get('modal_gap_count')}")

    P("\n=== 3b. GRADIENT ALIGNMENT on active steps ===")
    P("{:<22}{:<4}{:>10}{:>14}{:>14}".format("cell", "ch", "n_act", "frac_norm_DOWN", "frac_norm_2x+"))
    for tag, _ in CELLS:
        for ch in ("image", "audio"):
            gr = res["cells"][tag][ch]["pressure"]["grad_norm_on_active_steps"]
            if gr:
                P("{:<22}{:<4}{:>10}{:>14.4f}{:>14.4f}".format(
                    tag, ch[:3], gr["n"], gr["frac_active_steps_where_norm_DECREASED"],
                    gr["frac_active_steps_where_norm_ge_2x"]))

    P("\n=== ACTIVITY vs LAMBDA (neutral, seed0 only -- lambda is confounded with nothing here) ===")
    for tag in ("neutral_lam0.3_seed0", "neutral_lam1.0_seed0", "neutral_lam3.0_seed0",
                "neutral_lam10.0_seed0"):
        c = res["cells"][tag]
        P(f"  lam={c['lam_img']:>5}  img_frac_active={c['image']['activation']['frac_active']:.4f}"
          f"  aud_frac_active={c['audio']['activation']['frac_active']:.4f}"
          f"  img_last_active={c['image']['activation']['last_active_it']}"
          f"  img_median_margin={c['image']['margin']['median']:.4f}")

    P("\n=== LEAK TIMING vs HINGE SILENCE (the two L1c leaker cells are lam3.0 seed0 and seed2) ===")
    for tag, _ in CELLS:
        c = res["cells"][tag]
        P(f"  {tag:<22} best_it={c['best_it']:>5}  img_last_active={c['image']['activation']['last_active_it']:>5}"
          f"  aud_last_active={c['audio']['activation']['last_active_it']:>5}"
          f"  steps_silent_at_best_it(img)="
          f"{c['best_it'] - c['image']['activation']['last_active_it']:>5}"
          f"  img_margin_at_end={c['image']['margin']['m_at_it4999']:.4f}")

    # ---- mechanism classification, explicit reproducible thresholds ----
    P("\n=== 2b. MECHANISM CLASSIFICATION (16 cell-channel pairs) ===")
    P("  rules, applied in order:")
    P("   ENGAGED_AT_INIT       : first_active_it <= 5   (the constraint was binding at t=0)")
    P("   ESCAPED_WITH_MARGIN   : frac(m > 0.5) >= 0.50  (spends most of the run >0.5 nats above tau)")
    P("   KNIFE_EDGE_SATISFIED  : max(m) over the WHOLE run <= 1.0 nat AND frac(m>0.5) < 0.10")
    P("   NEVER_ENGAGED         : min(m) > 0             (alone-NLL never reached tau at all)")
    mech = {}
    for tag, _ in CELLS:
        for ch in ("image", "audio"):
            mg = res["cells"][tag][ch]["margin"]; ac = res["cells"][tag][ch]["activation"]
            lab = []
            if ac["first_active_it"] is not None and ac["first_active_it"] <= 5:
                lab.append("ENGAGED_AT_INIT")
            if mg["min"] > 0:
                lab.append("NEVER_ENGAGED")
            if mg["frac_above_tau_by_more_than_0.5"] >= 0.50:
                lab.append("ESCAPED_WITH_MARGIN")
            if mg["max"] <= 1.0 and mg["frac_above_tau_by_more_than_0.5"] < 0.10:
                lab.append("KNIFE_EDGE_SATISFIED")
            mech[f"{tag}/{ch}"] = {
                "labels": lab, "first_active_it": ac["first_active_it"],
                "last_active_it": ac["last_active_it"],
                "frac_active": ac["frac_active"],
                "m_min": mg["min"], "m_median": mg["median"], "m_max": mg["max"],
                "frac_m_gt_0.5": mg["frac_above_tau_by_more_than_0.5"],
                "frac_within_0.1_of_tau": mg["frac_within_0.1_nats_of_tau"]}
            P(f"    {tag:<22}{ch[:3]}  {','.join(lab) if lab else 'UNCLASSIFIED'}")
    res["mechanism"] = mech
    n_esc = sum(1 for v in mech.values() if "ESCAPED_WITH_MARGIN" in v["labels"])
    n_knife = sum(1 for v in mech.values() if "KNIFE_EDGE_SATISFIED" in v["labels"])
    n_never = sum(1 for v in mech.values() if "NEVER_ENGAGED" in v["labels"])
    n_init = sum(1 for v in mech.values() if "ENGAGED_AT_INIT" in v["labels"])
    res["mechanism_counts"] = {"n_pairs": 16, "ENGAGED_AT_INIT": n_init,
                               "ESCAPED_WITH_MARGIN": n_esc,
                               "KNIFE_EDGE_SATISFIED": n_knife, "NEVER_ENGAGED": n_never}
    P(f"  counts of 16: ENGAGED_AT_INIT={n_init}  ESCAPED_WITH_MARGIN={n_esc}"
      f"  KNIFE_EDGE_SATISFIED={n_knife}  NEVER_ENGAGED={n_never}")

    # ---- aggregate activation accounting ----
    allA = {"total_activations": 0, "beyond_it500": 0, "beyond_it883": 0, "beyond_it1000": 0,
            "pairs_with_any_activation_beyond_it1000": []}
    for tag, _ in CELLS:
        for ch in ("image", "audio"):
            A = np.array(res["cells"][tag][ch]["activation"]["active_steps"])
            allA["total_activations"] += len(A)
            allA["beyond_it500"] += int((A >= 500).sum())
            allA["beyond_it883"] += int((A >= 883).sum())
            allA["beyond_it1000"] += int((A >= 1000).sum())
            if (A >= 1000).sum():
                allA["pairs_with_any_activation_beyond_it1000"].append(f"{tag}/{ch}")
    allA["combined_hinge_share_of_sum_L_total_per_cell"] = {
        tag: (res["cells"][tag]["image"]["pressure"]["sum_lam_hinge_over_sum_L_total"] +
              res["cells"][tag]["audio"]["pressure"]["sum_lam_hinge_over_sum_L_total"])
        for tag, _ in CELLS}
    res["aggregate"] = allA
    P("\n=== AGGREGATE ACTIVATION ACCOUNTING (all 16 cell-channel pairs pooled) ===")
    P(f"  total activations = {allA['total_activations']} of 16 x 5000 = 80000 step-channels")
    P(f"  at/after it500  = {allA['beyond_it500']}  ({allA['beyond_it500']/allA['total_activations']:.3f} of all)")
    P(f"  at/after it883  = {allA['beyond_it883']}  ({allA['beyond_it883']/allA['total_activations']:.3f})")
    P(f"  at/after it1000 = {allA['beyond_it1000']}  ({allA['beyond_it1000']/allA['total_activations']:.3f})"
      f"  from only {len(allA['pairs_with_any_activation_beyond_it1000'])} of 16 pairs:"
      f" {allA['pairs_with_any_activation_beyond_it1000']}")
    P("  combined (img+aud) hinge share of accumulated L_total, per cell:")
    for tag, _ in CELLS:
        P(f"    {tag:<24}{allA['combined_hinge_share_of_sum_L_total_per_cell'][tag]:.4f}")

    res["per_carrier_tau_recommendation"] = agg
    P("\n--- per-carrier tau recommendation (counterfactual: assumes the SAME trajectory) ---")
    for carrier, a in agg.items():
        if not a["n_cells"]:
            continue
        P(f"  carrier={carrier}  n_cells={a['n_cells']}  tau_now={a['tau_now']:.6f}")
        for ch, c in a["channels"].items():
            P(f"    {ch:<6} q10 range [{c['tau_for_10pct_range'][0]:.4f},{c['tau_for_10pct_range'][1]:.4f}]"
              f"  q25 range [{c['tau_for_25pct_range'][0]:.4f},{c['tau_for_25pct_range'][1]:.4f}]"
              f"  q40 range [{c['tau_for_40pct_range'][0]:.4f},{c['tau_for_40pct_range'][1]:.4f}]")
            P(f"           -> every cell >=10% active needs tau >= {c['recommend_tau_conservative_all_cells_ge_10pct']:.4f}"
              f" ; median-cell 25% target tau = {c['recommend_tau_median_25pct']:.4f}")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(res, f, indent=1)
    P(f"\nwrote {OUT}  ({os.path.getsize(OUT)} bytes)  in {time.time()-t0:.1f}s")
    with open(OUT.replace(".json", ".log"), "w") as f:
        f.write("\n".join(LINES) + "\n")

if __name__ == "__main__":
    main()
