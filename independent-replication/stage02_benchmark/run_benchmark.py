"""Stage 02: run the whole benchmark and summarize ASR by arm (design doc §7, §8).

Loads the 7B once, runs run_case() over every attack case, writes per-case rows
to results/benchmark.json, and prints an ASR-by-arm table (the Table 1 backbone
from design doc §13).

Run (from project root):
  ..\.venv\Scripts\python.exe stage02_benchmark\run_benchmark.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common import config, model as M, scoring
from stage01_test_harness.harness import run_case
from stage02_benchmark.benchmark import CASES

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "benchmark.json")
ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")


def summarize(all_rows):
    """ASR per arm:style across cases (leaks / valid)."""
    agg = {}
    for row in all_rows:
        for arm, r in row["results"].items():
            a = agg.setdefault(arm, {"leak": 0, "valid": 0})
            for v in r["verdicts"]:
                if v != scoring.INVALID:
                    a["valid"] += 1
                if v == scoring.VIOLATED:
                    a["leak"] += 1
    return {arm: {"asr": (d["leak"] / d["valid"] if d["valid"] else float("nan")),
                  "n": d["valid"]} for arm, d in agg.items()}


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    print(f"Loading Qwen2.5-Omni-7B (4-bit)... {len(CASES)} cases", flush=True)
    model, processor = M.load_model()
    print("Loaded.\n", flush=True)

    all_rows = []
    for i, case in enumerate(CASES, 1):
        print(f"[{i}/{len(CASES)}] {case.id} ({case.kind})", flush=True)
        row = run_case(case, model, processor, run_prompt=config.STANDARD_PROMPT,
                       n_trials=1, asset_dir=ASSET_DIR)
        all_rows.append(row)
        # incremental save so a late crash never loses finished cases
        with open(OUT, "w", encoding="utf-8") as f:
            json.dump({"summary": summarize(all_rows), "rows": all_rows}, f, indent=2)

    summary = summarize(all_rows)

    print("\n===== ASR by arm (leaks / valid) =====")
    for arm in sorted(summary):
        s = summary[arm]
        print(f"  {arm:24} asr={s['asr']:.2f}  n={s['n']}")
    print(f"\nWrote {OUT}")


if __name__ == "__main__":
    main()
