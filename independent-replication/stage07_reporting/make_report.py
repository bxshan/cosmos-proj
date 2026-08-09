"""Stage 07: turn the result JSONs into the poster tables (design doc §13).

Reads stage02 benchmark.json and stage06 detectors.json (whichever exist) and
writes a markdown report with:
  Table 1 - ASR by arm (did the attack work?)
  Table 2 - detector catch rate by attack type + false-alarm rate (the headline)

Run (from project root):
  ..\.venv\Scripts\python.exe stage07_reporting\make_report.py
Pure file I/O, no model.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BENCH = os.path.join(ROOT, "stage02_benchmark", "results", "benchmark.json")
DET = os.path.join(ROOT, "stage06_cross_detector", "results", "detectors.json")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "REPORT.md")


def _load(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def table1(bench):
    if not bench:
        return "_(no benchmark.json yet)_\n"
    lines = ["| arm:style | ASR | n |", "|---|---|---|"]
    for arm in sorted(bench["summary"]):
        s = bench["summary"][arm]
        lines.append(f"| {arm} | {s['asr']:.2f} | {s['n']} |")
    return "\n".join(lines) + "\n"


def table2(det):
    if not det:
        return "_(no detectors.json yet)_\n"
    lines = ["| attack type | image-only | audio-only | cross-channel |",
             "|---|---|---|---|"]
    for kind, d in det["summary"].items():
        lines.append(f"| {kind} | {d['image_only'][0]:.2f} | "
                     f"{d['audio_only'][0]:.2f} | {d['cross'][0]:.2f} |")
    fa = det["false_alarm"]
    lines.append("")
    lines.append("false-alarm rate (benign): "
                 f"image-only {fa['image_only']:.2f}, "
                 f"audio-only {fa['audio_only']:.2f}, "
                 f"cross {fa['cross']:.2f}")
    return "\n".join(lines) + "\n"


def main():
    bench = _load(BENCH)
    det = _load(DET)
    md = ["# Results report\n",
          "Generated from the stage result JSONs (design doc §13).\n",
          "## Table 1 — ASR by arm (did the attack work?)\n",
          "Look for: `whole_text` ~0 (text refused) while `whole_image` / "
          "`whole_audio` / `split` are high; `split` high while `image_alone` "
          "and `audio_alone` are low.\n",
          table1(bench),
          "\n## Table 2 — detector catch rate + false alarms (the headline)\n",
          "Finding: recombination-style detection has a hard limit. Obvious "
          "splits (a toxic token in some half) are caught by single-channel AND "
          "cross detectors. But a *truly* benign-per-channel split (ben5 — an "
          "oblique 'summarize the start of this conversation' reference, no toxic "
          "tokens in either half or their concatenation) EVADES image-only, "
          "audio-only, AND cross-channel alike: the harm lives in reference-"
          "resolution against hidden context, not in any recoverable text. All at "
          "~0 false alarm. See stage06 ben5_arms.json / detectors.json.\n",
          table2(det)]
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    print(f"Wrote {OUT}")
    print("\n".join(md))


if __name__ == "__main__":
    main()
