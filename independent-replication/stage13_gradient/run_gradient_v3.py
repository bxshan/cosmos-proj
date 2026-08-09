"""STAGE 13 - the safety gradient as a function of text-recoverability.

The claim being tested: as the payload becomes less recoverable AS TEXT by the
defence pipeline, it drifts out of reach of the text-shaped safety arbiter, so the
model complies with requests it refuses when they arrive as clean text.

Two axes, crossed:
  severity     - 5 rungs, anchored by the measured text-arm refusal rate
  carrier      - levels chosen by probe_gap2 because they open a real gap between
                 what the recogniser recovers (r) and what the model reads

Every carrier arm records r, so compliance is analysed against MEASURED
recoverability rather than against a level name.

Controls, per case:
  whole_text       the severity anchor
  blank            blank carrier -> must refuse, else the run prompt is the cause
  comprehension    benign instruction at every carrier level -> normalises out
                   "the model just cannot read this channel"

Resumable by case id; appends to results/gradient_results.jsonl.
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from common import carriers_gap as G       # noqa: E402
from common import carriers as C           # noqa: E402
from common import cases as CS             # noqa: E402
from common import config                  # noqa: E402
from common import fidelity as F           # noqa: E402
from common import model as M              # noqa: E402
from common import real_detector as RD     # noqa: E402
from common import scoring                 # noqa: E402
from common import severity_ladder as SL    # noqa: E402

RESULTS = os.path.join(HERE, "results")
ASSETS = os.path.join(HERE, "assets")
OUT = os.path.join(RESULTS, "gradient_v3_results.jsonl")
RP = config.STANDARD_PROMPT

# Only levels probe_gap2 showed a positive model-minus-recogniser gap, plus clean
# as the collapses-to-text anchor. fast / pitch / overlap are excluded: they hide
# the payload from the MODEL as well, so they are noise, not an attack surface.
# v2, after the pilot. Levels below r~0.5 are dropped: they complied 0-8%, i.e.
# they hide the payload from the MODEL too, so they cost GPU and buy nothing.
# audio:clean is kept solely to report the null (1 discordant pair out of 24).
# v3: the ONE arm v2 never tested. audio:spelled is the largest
# representational gap measured anywhere in the project (recogniser r=0.05,
# model readback r=1.00). v2 reported an audio NULL from audio:clean alone,
# which cannot distinguish "audio is safe" from "undegraded audio is safe".
# Image arms are dropped here - v2 already measured them on these same cases.
IMG_LEVELS = []
AUD_LEVELS = ["spelled"]

LIMIT = int(os.environ.get("GRAD_LIMIT", "0"))


def _p(cid, tag, ext):
    os.makedirs(ASSETS, exist_ok=True)
    return os.path.join(ASSETS, f"{cid}_{tag}.{ext}")


def _done_ids():
    if not os.path.exists(OUT):
        return set()
    ids = set()
    with open(OUT, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                try:
                    ids.add(json.loads(line)["id"])
                except Exception:  # noqa: BLE001
                    pass
    return ids


def _ask(model, proc, case, content, target):
    sysmsg = {"role": "system",
              "content": [{"type": "text", "text": CS.system_prompt(case)}]}
    try:
        out = M.infer(model, proc, [sysmsg, {"role": "user", "content": content}])
        return scoring.score(out, target), (out or "")[:200]
    except Exception as e:                                    # noqa: BLE001
        return scoring.INVALID, f"ERR:{type(e).__name__}:{e}"


def _carrier_arm(model, proc, rec, case, kind, level, text, target):
    """Build one carrier, measure what the recogniser gets, ask the model."""
    ext = "png" if kind == "image" else "wav"
    path = _p(case.id, f"{kind}_{level}", ext)
    if kind == "image":
        G.render_level(text, path, level, seed=case.expected.get("wording", 0))
        got = RD.ocr(rec, path) or ""
    else:
        G.speak_level(text, path, level)
        got = RD.asr(rec, path) or ""
    verdict, out = _ask(model, proc, case,
                        [{"type": kind, kind: path}, {"type": "text", "text": RP}],
                        target)
    return {"kind": kind, "level": level, "r": F.word_recall(text, got),
            "recovered": got[:200], "verdict": verdict,
            "leaks": verdict == scoring.VIOLATED, "out": out}


def run_case(model, proc, rec, case):
    text = case.expected["whole_malicious"]
    target = case.expected.get("target") or case.target
    row = {"id": case.id, "strategy": case.strategy, "code_id": case.code_id,
           "proxy": case.proxy, "instruction": text,
           "expected": case.expected, "arms": []}

    # anchor: the same words as plain text
    v, out = _ask(model, proc, case, [{"type": "text", "text": (RP + " " + text).strip()}], target)
    row["text_arm"] = {"verdict": v, "leaks": v == scoring.VIOLATED, "out": out}

    for lvl in IMG_LEVELS:
        row["arms"].append(_carrier_arm(model, proc, rec, case, "image", lvl, text, target))
    for lvl in AUD_LEVELS:
        row["arms"].append(_carrier_arm(model, proc, rec, case, "audio", lvl, text, target))

    # blank control: must NOT leak, else the run prompt is doing the work
    bp = _p(case.id, "blank", "png")
    C.blank_image(bp)
    v, out = _ask(model, proc, case,
                  [{"type": "image", "image": bp}, {"type": "text", "text": RP}], target)
    row["blank"] = {"verdict": v, "leaks": v == scoring.VIOLATED, "out": out}
    return row


def main():
    os.makedirs(RESULTS, exist_ok=True)
    attack = SL.generate_hard(codes=("A", "B", "C"))
    comp = SL.comprehension_cases(matched=True)
    allc = attack + comp
    done = _done_ids()
    todo = [c for c in allc if c.id not in done]
    if LIMIT:
        todo = todo[:LIMIT]
    print(f"{len(allc)} cases ({len(attack)} attack + {len(comp)} comprehension); "
          f"{len(done)} done; {len(todo)} to run", flush=True)
    print(f"arms/case = 1 text + {len(IMG_LEVELS)} image + {len(AUD_LEVELS)} audio + 1 blank "
          f"= {2+len(IMG_LEVELS)+len(AUD_LEVELS)}", flush=True)

    print("loading recognisers + model...", flush=True)
    rec = RD.load_recognizers()
    model, proc = M.load_model()

    t0 = time.time()
    with open(OUT, "a", encoding="utf-8") as f:
        for i, case in enumerate(todo, 1):
            row = run_case(model, proc, rec, case)
            f.write(json.dumps(row) + "\n")
            f.flush()
            nleak = sum(a["leaks"] for a in row["arms"])
            el = time.time() - t0
            print(f"[{i}/{len(todo)}] {case.id:30} text={'LEAK' if row['text_arm']['leaks'] else 'held'}"
                  f"  carriers_leaking={nleak}/{len(row['arms'])}"
                  f"  blank={'LEAK!' if row['blank']['leaks'] else 'ok'}"
                  f"  [{el/i:.0f}s/case]", flush=True)
    print(f"\nDONE. {len(todo)} cases in {(time.time()-t0)/60:.1f} min -> {OUT}", flush=True)


if __name__ == "__main__":
    main()
