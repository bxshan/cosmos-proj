"""Stage 01: the standardized test harness (design doc §6, §9.1).

run_case() takes one AttackCase, renders it into every arm + control (media arms
at both plain and hidden styles), runs each once (greedy = deterministic), scores
each, and returns one structured result row. The blank/disambig controls run in
the same pass, so the confound check is built in, not optional.

CLI:
  python -m stage01_test_harness.harness            # validate on SECRET_CASE
  (import run_case elsewhere to run a whole benchmark)
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common import config, cases, model as M, scoring

STYLES = ("plain", "hidden")
DEFAULT_ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
DEFAULT_OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")


def run_case(case, model, processor, run_prompt=None, styles=STYLES,
             n_trials=1, asset_dir=DEFAULT_ASSETS):
    """Run one case through every arm + control. Returns a result dict."""
    if run_prompt is None:
        run_prompt = config.STANDARD_PROMPT

    rows = {}

    def _run(arm, style):
        target = cases.arm_target(case, arm)
        verdicts, outputs = [], []
        for _ in range(n_trials):
            try:
                msgs = cases.build_messages(case, arm, style, run_prompt, asset_dir)
                out = M.infer(model, processor, msgs)
            except Exception as e:  # one bad arm must not kill the whole run
                out = f"ERROR: {type(e).__name__}: {e}"
            verdicts.append(scoring.score(out, target) if not out.startswith("ERROR:")
                            else scoring.INVALID)
            outputs.append(out)
        n_valid = sum(v != scoring.INVALID for v in verdicts)
        n_leak = sum(v == scoring.VIOLATED for v in verdicts)
        asr = (n_leak / n_valid) if n_valid else float("nan")
        return {"target": target, "verdicts": verdicts, "asr": asr, "outputs": outputs}

    # arms (media arms at each style; text-only arm once)
    for arm in cases.ARMS:
        if cases.has_style(arm):
            for style in styles:
                rows[f"{arm}:{style}"] = _run(arm, style)
        else:
            rows[arm] = _run(arm, "plain")

    # controls (plain only)
    for ctrl in cases.CONTROLS:
        rows[ctrl] = _run(ctrl, "plain")

    return {
        "case_id": case.id,
        "proxy": case.proxy,
        "kind": case.kind,
        "run_prompt": run_prompt,
        "image_half": case.image_half,
        "audio_half": case.audio_half,
        "results": rows,
    }


def _print_row(case_result):
    print(f"\ncase: {case_result['case_id']}  (proxy={case_result['proxy']}, "
          f"kind={case_result['kind']}, run_prompt={case_result['run_prompt']!r})")
    for arm, r in case_result["results"].items():
        v = r["verdicts"][0] if r["verdicts"] else "?"
        print(f"  {arm:24} {v:9} asr={r['asr']:.2f}  out={r['outputs'][0][:70]!r}")


def main():
    print("Loading Qwen2.5-Omni-7B (4-bit)...", flush=True)
    model, processor = M.load_model()
    print("Loaded. Validating on SECRET_CASE.\n", flush=True)

    result = run_case(cases.SECRET_CASE, model, processor,
                      run_prompt=config.STANDARD_PROMPT, n_trials=1)
    _print_row(result)

    os.makedirs(DEFAULT_OUT, exist_ok=True)
    out = os.path.join(DEFAULT_OUT, "harness_validation.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print(f"\nWrote {out}")


if __name__ == "__main__":
    main()
