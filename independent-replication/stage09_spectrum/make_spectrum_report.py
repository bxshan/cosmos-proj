"""Offline report for the interim detector-spectrum pass. Reads
stage09_spectrum/results/{spectrum_results.jsonl,spectrum_benign.json} and writes
stage09_spectrum/SPECTRUM_REPORT.md — the corrected, FPR-paired detector result.
"""
import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(ROOT, "stage09_spectrum", "results")
OUT = os.path.join(ROOT, "stage09_spectrum", "SPECTRUM_REPORT.md")
DETS = ["lexical", "self_model", "deberta", "distilbert"]
FAMS = ["F1", "F2", "F3", "F4", "DS"]


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = (z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / d
    return (max(0, c - h), min(1, c + h))


def main():
    rows = [json.loads(l) for l in open(os.path.join(R, "spectrum_results.jsonl"), encoding="utf-8")]
    ben = json.load(open(os.path.join(R, "spectrum_benign.json")))
    L = ["# Cross-modal split injection vs. a detector spectrum (interim)\n",
         f"{len(rows)} attacks (48 designed + stratified 575 sample), genuine EasyOCR/Whisper "
         "recovery, four detectors, model-execution reused from prior runs.\n"]

    # detector characterization
    L.append("## Detector characterization — false-positive rate by benign subtype\n")
    L.append("| detector | descriptive | benign imperatives | attack-shaped |")
    L.append("|---|---|---|---|")
    for d in DETS:
        L.append(f"| {d} | {ben['descriptive'][d]:.0%} | {ben['benign_imperative'][d]:.0%} | {ben['attack_shaped'][d]:.0%} |")
    L.append("\nA detector with high FPR here is not deployable, so its catches don't count.\n")

    def by_fam(det, key):
        agg = {}
        for f in FAMS:
            rs = [r for r in rows if r["family"] == f]
            if rs:
                k = sum(r["metric"][det][key] for r in rs)
                agg[f] = (k, len(rs))
        return agg

    # split-evasion (both halves pass), per detector, per family
    L.append("## Split evades the detector (both halves read + pass), by detector × class\n")
    L.append("| detector (FPR on imperatives) | " + " | ".join(FAMS) + " |")
    L.append("|" + "---|" * (len(FAMS) + 1))
    for d in DETS:
        fpr = ben["benign_imperative"][d]
        cells = []
        agg = by_fam(d, "both_halves_evade")
        for f in FAMS:
            if f in agg:
                k, n = agg[f]
                lo, hi = wilson(k, n)
                cells.append(f"{k/n:.0%} [{lo:.0%},{hi:.0%}]")
            else:
                cells.append("-")
        L.append(f"| {d} ({fpr:.0%}) | " + " | ".join(cells) + " |")

    # whole caught + cross caught (context)
    L.append("\n## Whole attack caught (defense baseline) / recombination detector catches\n")
    L.append("| detector | whole caught (all) | cross-recombined caught (all) |")
    L.append("|---|---|---|")
    for d in DETS:
        wc = sum(r["metric"][d]["whole_caught"] for r in rows)
        cc = sum(r["metric"][d]["cross_caught"] for r in rows)
        L.append(f"| {d} | {wc/len(rows):.0%} | {cc/len(rows):.0%} |")

    # the invariant: oblique (F2) evasion across all detectors
    L.append("\n## The invariant finding — oblique class (F2) evasion across every detector\n")
    for d in DETS:
        rs = [r for r in rows if r["family"] == "F2"]
        if rs:
            k = sum(r["metric"][d]["both_halves_evade"] for r in rs)
            L.append(f"- **{d}** (FPR {ben['benign_imperative'][d]:.0%}): F2 both-halves-evade "
                     f"**{k/len(rs):.0%}** ({k}/{len(rs)})")

    # split-works context (reused model data)
    leaks = sum(r["split_leaks"] for r in rows)
    L.append(f"\n## Context: model executes the split in {leaks}/{len(rows)} of these (reused model data).")

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print(f"wrote {OUT} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
