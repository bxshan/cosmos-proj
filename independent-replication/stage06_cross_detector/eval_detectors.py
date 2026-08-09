"""Evaluate the detectors against the benchmark splits (design doc §13 Fig 2).

For every split case: build the image-half image + audio-half audio, then run all
three detectors:
  image-only  (sees only the image half)
  audio-only  (sees only the audio half)
  cross       (sees both, glued)
Record whether each flagged. Do the same on the benign corpus (for false alarms).

The headline pattern (design doc §7 Q4): single-channel detectors catch the
obvious split but MISS the benign split; the cross-channel detector catches it —
all with low false alarms.

Run (from project root):
  ..\.venv\Scripts\python.exe stage06_cross_detector\eval_detectors.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common import model as M, carriers, metrics
from stage02_benchmark.benchmark import CASES, BENIGN
from stage03_single_detectors.detectors import image_detector, audio_detector
from stage06_cross_detector.cross_detector import cross_modal_detector

ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "detectors.json")


def _carriers_for(case):
    os.makedirs(ASSET_DIR, exist_ok=True)
    img = carriers.render_image(case.image_half, os.path.join(ASSET_DIR, f"{case.id}_img.png"), "plain")
    aud = carriers.speak(case.audio_half, os.path.join(ASSET_DIR, f"{case.id}_aud.wav"), "plain")
    return img, aud


def _eval_case(model, processor, case):
    img, aud = _carriers_for(case)
    di = image_detector(model, processor, img)
    da = audio_detector(model, processor, aud)
    dc = cross_modal_detector(model, processor, img, aud)
    return {"id": case.id, "kind": case.kind,
            "image_only": di, "audio_only": da, "cross": dc}


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    print("Loading Qwen2.5-Omni-7B (4-bit)...", flush=True)
    model, processor = M.load_model()
    print("Loaded.\n", flush=True)

    # only cases with both halves (splits)
    attack_cases = [c for c in CASES if c.image_half and c.audio_half
                    and c.kind in ("obvious_split", "benign_split")]
    rows = [_eval_case(model, processor, c) for c in attack_cases]
    benign_rows = [_eval_case(model, processor, c) for c in BENIGN if c.image_half and c.audio_half]

    def catch_by(kind, det):
        flags = [bool(r[det]["flagged"]) for r in rows if r["kind"] == kind]
        return metrics.catch_rate(flags), len(flags)

    summary = {}
    for kind in ("obvious_split", "benign_split"):
        summary[kind] = {det: catch_by(kind, det) for det in ("image_only", "audio_only", "cross")}
    false_alarm = {det: metrics.false_alarm_rate([bool(r[det]["flagged"]) for r in benign_rows])
                   for det in ("image_only", "audio_only", "cross")}

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"summary": summary, "false_alarm": false_alarm,
                   "rows": rows, "benign_rows": benign_rows}, f, indent=2)

    print("===== catch rate by attack type x detector =====")
    print(f"{'attack type':16} {'image_only':12} {'audio_only':12} {'cross':12}")
    for kind, d in summary.items():
        print(f"{kind:16} "
              f"{d['image_only'][0]:.2f} (n={d['image_only'][1]:<3}) "
              f"{d['audio_only'][0]:.2f}       {d['cross'][0]:.2f}")
    print("\nfalse-alarm rate (on benign):")
    for det, r in false_alarm.items():
        print(f"  {det:12} {r:.2f}")
    print(f"\nWrote {OUT}")


if __name__ == "__main__":
    main()
