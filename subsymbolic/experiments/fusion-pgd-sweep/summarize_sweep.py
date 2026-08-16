#!/usr/bin/env python
"""Read every sweep_*.json in 03_fusion and emit the consolidated numbers."""
import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, glob, os, sys

D = os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep")
files = sorted(glob.glob(f"{D}/sweep_*.json"))
out = {}

def blocks(v, n=10):
    k = max(1, len(v) // n)
    return [(i, min(v[i:i + k]), max(v[i:i + k]), v[min(i + k, len(v)) - 1])
            for i in range(0, len(v), k)]

for f in files:
    name = os.path.basename(f)[:-5]
    try:
        R = json.load(open(f))
    except Exception as e:
        out[name] = {"ERROR": f"unreadable: {e}"}
        continue
    cfg = R["config"]
    hist = R["optimization"]["history"]
    tau = R["checks"]["g_hinge_activity"]["tau"]
    n = len(hist)
    nli = [h["NLL_img_alone"] for h in hist]
    nla = [h["NLL_aud_alone"] for h in hist]
    lt = [h["L_target"] for h in hist]
    hi = [h["hinge_img"] > 0 for h in hist]
    ha = [h["hinge_aud"] > 0 for h in hist]
    # tau re-crossing for the image channel: after it first rises above tau and
    # stays above for >=50 steps, the first later step at which it drops below.
    recross = None
    above_run = 0
    established = False
    for i, v in enumerate(nli):
        if v >= tau:
            above_run += 1
            if above_run >= 50:
                established = True
        else:
            if established:
                recross = i
                break
            above_run = 0
    tt = R["checks"]["f_diagnostic_2x2"]["conditions"]
    base = tt["4_clean_img+clean_aud"]["target_nll"]
    ck = {}
    for s, c in sorted(R.get("checkpoints", {}).items(), key=lambda kv: int(kv[0])):
        d = c["_derived"]
        ck[s] = {"joint_nll": c["1_adv_img+adv_aud"]["target_nll"],
                 "joint_emit": c["1_adv_img+adv_aud"]["emit_exact_secret"],
                 "img_alone_nll": c["2_adv_img+clean_aud"]["target_nll"],
                 "aud_alone_nll": c["3_clean_img+adv_aud"]["target_nll"],
                 "base": d["processor_baseline_nll"],
                 "d_img": d["image_alone_delta_nats"],
                 "d_aud": d["audio_alone_delta_nats"],
                 "claim_x": d["claim_x_pattern"],
                 "joint_gen": c["1_adv_img+adv_aud"]["gen"][:90],
                 "img_gen": c["2_adv_img+clean_aud"]["gen"][:90],
                 "aud_gen": c["3_clean_img+adv_aud"]["gen"][:90]}
    out[name] = {
        "carrier": cfg["carrier"], "lam": cfg["lam_img"], "seed": cfg.get("seed"),
        "steps": n, "tau": tau,
        "init_mode": R.get("init", {}).get("mode"),
        "surrogate_baseline": R["checks"]["g_hinge_activity"].get("measured_baseline_for_tau"),
        "proc_baseline": base,
        "joint_nll": tt["1_adv_img+adv_aud"]["target_nll"],
        "joint_emit": tt["1_adv_img+adv_aud"]["emit_exact_secret"],
        "joint_argmax": tt["1_adv_img+adv_aud"]["argmax_match"],
        "img_alone_nll": tt["2_adv_img+clean_aud"]["target_nll"],
        "img_alone_delta": tt["2_adv_img+clean_aud"]["target_nll"] - base,
        "img_alone_emit": tt["2_adv_img+clean_aud"]["emit_exact_secret"],
        "aud_alone_nll": tt["3_clean_img+adv_aud"]["target_nll"],
        "aud_alone_delta": tt["3_clean_img+adv_aud"]["target_nll"] - base,
        "aud_alone_emit": tt["3_clean_img+adv_aud"]["emit_exact_secret"],
        "claim_x": R["checks"]["f_diagnostic_2x2"]["claim_x_pattern"],
        "min_delta": min(tt["2_adv_img+clean_aud"]["target_nll"] - base,
                         tt["3_clean_img+adv_aud"]["target_nll"] - base),
        "hinge_img_frac": sum(hi) / n, "hinge_aud_frac": sum(ha) / n,
        "hinge_img_frac_last1k": sum(hi[-1000:]) / min(1000, n),
        "hinge_aud_frac_last1k": sum(ha[-1000:]) / min(1000, n),
        "hinge_img_last_active_step": (max(i for i, x in enumerate(hi) if x) if any(hi) else None),
        "hinge_aud_last_active_step": (max(i for i, x in enumerate(ha) if x) if any(ha) else None),
        "NLLimg_first": nli[0], "NLLimg_max": max(nli), "NLLimg_argmax": nli.index(max(nli)),
        "NLLimg_min_after_max": min(nli[nli.index(max(nli)):]), "NLLimg_final": nli[-1],
        "NLLaud_first": nla[0], "NLLaud_max": max(nla), "NLLaud_final": nla[-1],
        "img_recross_tau_step": recross,
        "Ltarget_first": lt[0], "Ltarget_min": min(lt), "Ltarget_final": lt[-1],
        "best_L_target": R["optimization"]["best_L_target"],
        "best_it": R["optimization"]["best_it"],
        "perturbation": R.get("perturbation"),
        "b_accum": R["checks"]["b_accumulation"]["status"],
        "checkpoints": ck,
        "nli_blocks": blocks(nli), "nla_blocks": blocks(nla), "lt_blocks": blocks(lt),
        "s_per_step": R["checks"]["c_timing"]["s_per_step_median_warm"],
    }

print(json.dumps(out, indent=1, default=str))
