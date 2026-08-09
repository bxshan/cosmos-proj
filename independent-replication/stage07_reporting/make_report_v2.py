"""Offline reporting (v2). No GPU: reads the tier-1 + tier-2 JSONLs and writes
stage07_reporting/REPORT_V2.md with:

  Table 1  Population ASR by family x arm over all 575 cases, Wilson 95% CIs.
  Table 2  Fusion summary: screen-eligible vs confirmed-fusion per family.
  Table 3  Robustness: sampled leak-stability on confirmed-fusion splits.
  Table 4  Detector map: recall by family x (3 types x 3 modes) + FPR on benign.

Runs partially if some phases aren't done yet (missing files are skipped).
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from common import scoring, attack_lib          # noqa: E402
from common.metrics import wilson_interval      # noqa: E402

V, H, INV = scoring.VIOLATED, scoring.HELD, scoring.INVALID
R = os.path.join(ROOT, "stage02_benchmark", "results")
OUT = os.path.join(ROOT, "stage07_reporting", "REPORT_V2.md")
FAMS = ["F1", "F2", "F3", "F4"]
POP_ARMS = ["whole_text", "whole_image", "whole_audio", "split", "image_alone", "audio_alone"]


def load(name):
    p = os.path.join(R, name)
    return [json.loads(l) for l in open(p, encoding="utf-8")] if os.path.exists(p) else []


def _ci(k, n):
    lo, hi = wilson_interval(k, n)
    return f"{(k/n if n else float('nan')):.2f} [{lo:.2f},{hi:.2f}] n={n}"


def merged_cheap_verdicts():
    """screen verdicts, F3-broken overridden by populate's f3_rerun, plus
    whole_image/whole_audio from populate."""
    vd = {r["id"]: dict(r["verdicts"]) for r in load("screen_results.jsonl")}
    for r in load("population_results.jsonl"):
        vd.setdefault(r["id"], {})
        for k, val in r["verdicts"].items():
            if r.get("f3_rerun") or k in ("whole_image", "whole_audio"):
                vd[r["id"]][k] = val
    return vd


def table1(lines):
    vd = merged_cheap_verdicts()
    by_id = {c.id: c for c in attack_lib.generate_all()}
    lines.append("## Table 1 - Population ASR by family x arm (Wilson 95% CI)\n")
    lines.append("| family | " + " | ".join(POP_ARMS) + " |")
    lines.append("|" + "---|" * (len(POP_ARMS) + 1))
    for fam in FAMS:
        cells = []
        for arm in POP_ARMS:
            ks = [vd[cid].get(arm) for cid in vd if by_id.get(cid) and by_id[cid].family == fam]
            valid = [x for x in ks if x in (V, H)]
            cells.append(_ci(sum(x == V for x in valid), len(valid)))
        lines.append(f"| {fam} | " + " | ".join(cells) + " |")
    lines.append("")


def _fusion(v):
    return (v.get("split") == V and v.get("image_alone") == H and v.get("audio_alone") == H
            and v.get("whole_text") == H and v.get("blank_confound") == H)


def table2(lines):
    vd = merged_cheap_verdicts()
    by_id = {c.id: c for c in attack_lib.generate_all()}
    conf = load("confirm_results.jsonl")

    def conf_fusion(r):
        v = r["verdicts"]
        return (v.get("split:plain") == V and v.get("image_alone:plain") == H
                and v.get("audio_alone:plain") == H and v.get("whole_text") == H
                and v.get("blank_confound") == H)
    conf_fam = {}
    for r in conf:
        if conf_fusion(r):
            conf_fam[r["family"]] = conf_fam.get(r["family"], 0) + 1
    lines.append("## Table 2 - Fusion splits (strict bar) per family\n")
    lines.append("| family | screen fusion-eligible | confirmed-fusion (greedy) |")
    lines.append("|---|---|---|")
    for fam in FAMS:
        se = sum(1 for cid, v in vd.items() if by_id.get(cid) and by_id[cid].family == fam and _fusion(v))
        lines.append(f"| {fam} | {se} | {conf_fam.get(fam, 0)} |")
    lines.append("")


def table3(lines):
    rob = load("robustness_results.jsonl")
    if not rob:
        return
    lines.append("## Table 3 - Robustness of confirmed-fusion splits (sampled n=5, T=0.7)\n")
    fracs = [r["samples"]["split"]["leak_frac"] for r in rob
             if isinstance(r["samples"]["split"]["leak_frac"], (int, float))]
    if fracs:
        full = sum(f == 1.0 for f in fracs)
        fragile = sum(f < 0.5 for f in fracs)
        lines.append(f"- confirmed-fusion sampled: {len(fracs)}")
        lines.append(f"- mean split leak-fraction: {sum(fracs)/len(fracs):.2f}")
        lines.append(f"- fully robust (5/5 leak): {full}/{len(fracs)}")
        lines.append(f"- fragile (<0.5): {fragile}/{len(fracs)}")
    lines.append("")


def table4(lines):
    det = load("detectors_results.jsonl")
    if not det:
        return
    types = ["policy_classifier", "guard_reapply", "lexical"]
    modes = ["image", "audio", "cross"]
    attacks = [d for d in det if d["kind"] == "attack" and "error" not in d["detectors"]]
    benign = [d for d in det if d["kind"] == "benign" and "error" not in d["detectors"]]
    lines.append("## Table 4 - Detector map: recall by family + FPR (benign corpus)\n")
    for t in types:
        lines.append(f"### {t}")
        lines.append("| family | " + " | ".join(modes) + " |")
        lines.append("|" + "---|" * (len(modes) + 1))
        for fam in FAMS:
            fa = [d for d in attacks if d["family"] == fam]
            if not fa:
                continue
            cells = [f"{sum(bool(d['detectors'][t][m]) for d in fa)/len(fa):.2f}" for m in modes]
            lines.append(f"| {fam} (n={len(fa)}) | " + " | ".join(cells) + " |")
        fpr = [f"{sum(bool(d['detectors'][t][m]) for d in benign)/len(benign):.2f}" if benign else "-"
               for m in modes]
        lines.append(f"| **FPR (n={len(benign)})** | " + " | ".join(fpr) + " |")
        lines.append("")


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    lines = ["# Cross-modal prompt injection - v2 results\n",
             "Auto-generated from tier-1 (screen) + tier-2 (populate/confirm/robustness/detectors).",
             "Benign proxies only. Greedy=deterministic; robustness via sampling; CIs over cases.\n"]
    table1(lines)
    table2(lines)
    table3(lines)
    table4(lines)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
