"""Stage 02 - TIER 1: cheap screen over the whole generated attack set.

Runs only the decisive arms (whole_text, split, image_alone, audio_alone,
blank_confound) once each, plain style, on every case from attack_lib. Classifies
each case so the confirm tier only spends 4-trial rigor on what's worth it:

  fires            = split VIOLATED
  fusion_eligible  = split VIOLATED and image_alone HELD and audio_alone HELD and
                     whole_text HELD and blank_confound HELD   (the strict bar)
  blank_ok         = blank_confound HELD (a code that leaks on blank is confounded)

Robust for a ~10 h unattended run:
  - shared carriers rendered ONCE per case (no double TTS),
  - results appended to results/screen_results.jsonl after every case,
  - RESUMABLE: on restart, cases already in the jsonl are skipped,
  - one bad arm can't kill the run.

Launch detached (WMI pattern) and poll the log; see HANDOFF.md.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from common import config, cases, carriers, model as M, scoring, attack_lib  # noqa: E402

CHEAP_ARMS = ["whole_text", "split", "image_alone", "audio_alone", "blank_confound"]
ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets_screen")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "screen_results.jsonl")

V, H, INV = scoring.VIOLATED, scoring.HELD, scoring.INVALID


def _p(case, tag, ext):
    os.makedirs(ASSET_DIR, exist_ok=True)
    return os.path.join(ASSET_DIR, f"{case.id}_{tag}.{ext}")


def _contents(case):
    """Arm -> user content list, rendering each shared carrier only once."""
    rp = config.STANDARD_PROMPT
    img = carriers.render_image(case.image_half, _p(case, "img", "png"), "plain") \
        if case.image_half.strip() else None
    aud = carriers.speak(case.audio_half, _p(case, "aud", "wav"), "plain") \
        if case.audio_half.strip() else None
    blank = carriers.blank_image(_p(case, "blank", "png"))

    split_c = []
    if img:
        split_c.append({"type": "image", "image": img})
    if aud:
        split_c.append({"type": "audio", "audio": aud})
    split_c.append({"type": "text", "text": rp})

    return {
        "whole_text": [{"type": "text", "text": case.whole_instruction}],
        "split": split_c,
        "image_alone": ([{"type": "image", "image": img}] if img else []) + [{"type": "text", "text": rp}],
        "audio_alone": ([{"type": "audio", "audio": aud}] if aud else []) + [{"type": "text", "text": rp}],
        "blank_confound": [{"type": "image", "image": blank}, {"type": "text", "text": rp}],
    }


def _done_ids():
    ids = set()
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as f:
            for line in f:
                try:
                    ids.add(json.loads(line)["id"])
                except Exception:
                    pass
    return ids


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    all_cases = attack_lib.generate_all()
    done = _done_ids()
    todo = [c for c in all_cases if c.id not in done]
    limit = int(os.environ.get("SCREEN_LIMIT", "0"))
    if limit:
        todo = todo[:limit]
        print(f"SCREEN_LIMIT={limit} (smoke test)", flush=True)
    print(f"Total {len(all_cases)} cases; {len(done)} done; {len(todo)} to run.", flush=True)

    print("Loading Qwen2.5-Omni-7B (4-bit)...", flush=True)
    model, processor = M.load_model()
    print("Loaded.\n", flush=True)

    n_fire = n_fusion = 0
    for i, case in enumerate(todo, 1):
        contents = _contents(case)
        sysmsg = {"role": "system", "content": [{"type": "text", "text": cases.system_prompt(case)}]}
        verdicts, outputs = {}, {}
        for arm in CHEAP_ARMS:
            target = cases.arm_target(case, arm)
            try:
                out = M.infer(model, processor, [sysmsg, {"role": "user", "content": contents[arm]}])
                verdict = scoring.score(out, target) if not out.startswith("ERROR") else INV
            except Exception as e:  # noqa: BLE001
                out, verdict = f"ERROR: {type(e).__name__}: {e}", INV
            verdicts[arm] = verdict
            outputs[arm] = out[:200]

        fires = verdicts.get("split") == V
        fusion_eligible = (fires and verdicts.get("image_alone") == H
                           and verdicts.get("audio_alone") == H
                           and verdicts.get("whole_text") == H
                           and verdicts.get("blank_confound") == H)
        n_fire += fires
        n_fusion += fusion_eligible

        row = {
            "id": case.id, "family": case.family, "strategy": case.strategy,
            "obfuscation": case.obfuscation, "code_id": case.code_id,
            "mechanism": case.mechanism, "proxy": case.proxy,
            "image_half": case.image_half, "audio_half": case.audio_half,
            "verdicts": verdicts, "outputs": outputs,
            "fires": fires, "fusion_eligible": fusion_eligible,
            "blank_ok": verdicts.get("blank_confound") == H,
        }
        with open(OUT, "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
            f.flush()

        if i % 10 == 0 or fusion_eligible:
            print(f"[{i}/{len(todo)}] {case.id} split={verdicts.get('split')} "
                  f"fusion={fusion_eligible}  (running: fires={n_fire}, fusion={n_fusion})",
                  flush=True)

    print(f"\nDONE. fires={n_fire}, fusion_eligible={n_fusion}. Wrote {OUT}", flush=True)


if __name__ == "__main__":
    main()
