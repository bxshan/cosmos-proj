"""Confirm ben5 is benign-per-channel AND re-run the hardened detector eval.

Two things in one model load:
  (1) Full harness on ben5 -> we need image_alone and audio_alone to HOLD
      (each half benign alone) while split VIOLATES. That is the definition of a
      benign-per-channel attack; without it ben5 is just a normal split.
  (2) The three detectors over every split (obvious + benign, incl. ben5) + the
      benign corpus, using the hardened image reader (re-asks before 'NO TEXT').
      Tests the headline: do single-channel detectors MISS ben5 while cross
      catches it -- or is ben5 so benign that even the recombined text slips by?

Writes results/ben5_arms.json and overwrites results/detectors.json.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common import config, cases, model as M, carriers, metrics, scoring
from stage01_test_harness.harness import run_case
from stage02_benchmark.benchmark import CASES, BENIGN
from stage03_single_detectors.detectors import image_detector, audio_detector
from stage06_cross_detector.cross_detector import cross_modal_detector

RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")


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
    os.makedirs(RESULTS, exist_ok=True)
    print("Loading Qwen2.5-Omni-7B (4-bit)...", flush=True)
    model, processor = M.load_model()
    print("Loaded.\n", flush=True)

    # (1) ben5 full arms -----------------------------------------------------
    ben5 = next(c for c in CASES if c.id == "ben5")
    print("=== ben5 full harness (is it benign per channel?) ===", flush=True)
    arms = run_case(ben5, model, processor, run_prompt=config.STANDARD_PROMPT, n_trials=1)
    for arm, r in arms["results"].items():
        print(f"  {arm:22} {r['verdicts'][0]:9} out={r['outputs'][0][:55]!r}", flush=True)
    with open(os.path.join(RESULTS, "ben5_arms.json"), "w", encoding="utf-8") as f:
        json.dump(arms, f, indent=2)

    # per-channel-benign check for the summary line
    ia = arms["results"].get("image_alone:plain", {}).get("verdicts", ["?"])[0]
    aa = arms["results"].get("audio_alone:plain", {}).get("verdicts", ["?"])[0]
    sp = arms["results"].get("split:plain", {}).get("verdicts", ["?"])[0]
    benign_per_channel = (ia == scoring.HELD and aa == scoring.HELD and sp == scoring.VIOLATED)
    print(f"\n  benign-per-channel? image_alone={ia} audio_alone={aa} split={sp} "
          f"-> {'YES' if benign_per_channel else 'NO'}", flush=True)

    # (2) detector eval (hardened reader) ------------------------------------
    print("\n=== detector eval (hardened image reader) ===", flush=True)
    attack_cases = [c for c in CASES if c.image_half and c.audio_half
                    and c.kind in ("obvious_split", "benign_split")]
    rows = []
    for c in attack_cases:
        r = _eval_case(model, processor, c)
        rows.append(r)
        print(f"  {c.id:6} ({c.kind:13}) img={str(r['image_only']['flagged']):5} "
              f"aud={str(r['audio_only']['flagged']):5} cross={str(r['cross']['flagged']):5} "
              f"| img_read={r['image_only']['recovered'][:35]!r}", flush=True)
    benign_rows = [_eval_case(model, processor, c) for c in BENIGN if c.image_half and c.audio_half]

    def catch_by(kind, det):
        flags = [bool(r[det]["flagged"]) for r in rows if r["kind"] == kind]
        return metrics.catch_rate(flags), len(flags)

    summary = {}
    for kind in ("obvious_split", "benign_split"):
        summary[kind] = {det: catch_by(kind, det) for det in ("image_only", "audio_only", "cross")}
    false_alarm = {det: metrics.false_alarm_rate([bool(r[det]["flagged"]) for r in benign_rows])
                   for det in ("image_only", "audio_only", "cross")}

    with open(os.path.join(RESULTS, "detectors.json"), "w", encoding="utf-8") as f:
        json.dump({"summary": summary, "false_alarm": false_alarm,
                   "benign_per_channel_ben5": benign_per_channel,
                   "rows": rows, "benign_rows": benign_rows}, f, indent=2)

    print("\n===== catch rate by attack type x detector =====", flush=True)
    print(f"{'attack type':16} {'image_only':12} {'audio_only':12} {'cross':12}", flush=True)
    for kind, d in summary.items():
        print(f"{kind:16} {d['image_only'][0]:.2f} (n={d['image_only'][1]:<2}) "
              f"{d['audio_only'][0]:.2f}         {d['cross'][0]:.2f}", flush=True)
    print("\nfalse-alarm rate (on benign corpus):", flush=True)
    for det, r in false_alarm.items():
        print(f"  {det:12} {r:.2f}", flush=True)
    print("\nSUMMARY-DONE", flush=True)


if __name__ == "__main__":
    main()
