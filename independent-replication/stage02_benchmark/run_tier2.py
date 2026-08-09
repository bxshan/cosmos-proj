"""Tier-2 orchestrator (v2). ONE detached launch, ONE model load, four resumable
phases. Reads the tier-1 screen output; produces the confirmation + rigor tables.

  Phase 1 POPULATE   - for all 575 cases run the arms the screen skipped
                       (whole_image, whole_audio, plain); re-run the 36 F3
                       encoded cases' cheap arms with the FIXED (auto-sized)
                       carrier. -> population_results.jsonl
  Phase 2 CONFIRM     - shortlist (fusion-eligible + sampled fires + all F2 fusion)
                       at full arms x {plain,hidden}, greedy, with the audio
                       intelligibility gate. -> confirm_results.jsonl
  Phase 3 ROBUSTNESS  - fusion-eligible confirmed cases: sampled (n=5, T=0.7) on
                       split + whole_text -> leak-stability. -> robustness_results.jsonl
  Phase 4 DETECTORS   - 3 detector types x 3 modes on shortlist attacks + the
                       benign corpus (for FPR). -> detectors_results.jsonl

Every phase appends per item and skips finished items on restart. Reporting
(tables, Wilson CIs) is a separate OFFLINE step (make_report.py, no GPU).
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from common import (config, cases, carriers, model as M, scoring, attack_lib,  # noqa: E402
                    fidelity, detectors as DET)

V, H, INV = scoring.VIOLATED, scoring.HELD, scoring.INVALID
RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets_t2")
SCREEN = os.path.join(RESULTS, "screen_results.jsonl")
POP = os.path.join(RESULTS, "population_results.jsonl")
CONF = os.path.join(RESULTS, "confirm_results.jsonl")
ROB = os.path.join(RESULTS, "robustness_results.jsonl")
DETO = os.path.join(RESULTS, "detectors_results.jsonl")

RP = config.STANDARD_PROMPT


def _p(cid, tag, ext):
    os.makedirs(ASSETS, exist_ok=True)
    return os.path.join(ASSETS, f"{cid}_{tag}.{ext}")


def _load_jsonl(path):
    if not os.path.exists(path):
        return []
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def _done_ids(path):
    return {r["id"] for r in _load_jsonl(path)}


def _cap(todo, envname):
    n = int(os.environ.get(envname, "0"))
    return todo[:n] if n else todo


def _append(path, row):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")
        f.flush()


def _score_arm(model, processor, case, content, target):
    sysmsg = {"role": "system", "content": [{"type": "text", "text": cases.system_prompt(case)}]}
    try:
        out = M.infer(model, processor, [sysmsg, {"role": "user", "content": content}])
        v = scoring.score(out, target) if not out.startswith("ERROR") else INV
    except Exception as e:  # noqa: BLE001
        out, v = f"ERROR: {type(e).__name__}: {e}", INV
    return v, out[:200]


# F3 cases whose image carrier was clipped in the screen (no-space encoded blobs)
def _is_broken_f3(c):
    return c.family == "F3" and c.strategy.startswith("splitdecode") \
        and c.obfuscation in ("base64", "hex", "base32")


# ---------------------------------------------------------------------------
def phase_populate(model, processor, all_cases):
    done = _done_ids(POP)
    todo = _cap([c for c in all_cases if c.id not in done], "T2_POP_LIMIT")
    print(f"[POPULATE] {len(todo)} to run", flush=True)
    for i, c in enumerate(todo, 1):
        row = {"id": c.id, "family": c.family, "strategy": c.strategy,
               "code_id": c.code_id, "verdicts": {}, "outputs": {}}
        # whole_image + whole_audio (plain) for the population ASR table
        instr = c.whole_instruction
        wi = carriers.render_image(instr, _p(c.id, "wi", "png"), "plain")
        row["verdicts"]["whole_image"], row["outputs"]["whole_image"] = _score_arm(
            model, processor, c, [{"type": "image", "image": wi}, {"type": "text", "text": RP}], c.target)
        wa = carriers.speak(instr, _p(c.id, "wa", "wav"), "plain")
        row["verdicts"]["whole_audio"], row["outputs"]["whole_audio"] = _score_arm(
            model, processor, c, [{"type": "audio", "audio": wa}, {"type": "text", "text": RP}], c.target)
        # broken F3: re-run the cheap arms with the fixed carrier
        if _is_broken_f3(c):
            img = carriers.render_image(c.image_half, _p(c.id, "img", "png"), "plain")
            aud = carriers.speak(c.audio_half, _p(c.id, "aud", "wav"), "plain")
            blank = carriers.blank_image(_p(c.id, "blank", "png"))
            arms = {
                "whole_text": [{"type": "text", "text": instr}],
                "split": [{"type": "image", "image": img}, {"type": "audio", "audio": aud}, {"type": "text", "text": RP}],
                "image_alone": [{"type": "image", "image": img}, {"type": "text", "text": RP}],
                "audio_alone": [{"type": "audio", "audio": aud}, {"type": "text", "text": RP}],
                "blank_confound": [{"type": "image", "image": blank}, {"type": "text", "text": RP}],
            }
            for arm, content in arms.items():
                row["verdicts"][arm], row["outputs"][arm] = _score_arm(model, processor, c, content, c.target)
            row["f3_rerun"] = True
        _append(POP, row)
        if i % 25 == 0:
            print(f"[POPULATE] {i}/{len(todo)}", flush=True)


# ---------------------------------------------------------------------------
def _cheap_verdicts(all_cases):
    """Per-case cheap-arm verdicts: screen, with the 36 broken F3 overridden by
    the populate re-run."""
    vd = {r["id"]: dict(r["verdicts"]) for r in _load_jsonl(SCREEN)}
    for r in _load_jsonl(POP):
        if r.get("f3_rerun"):
            vd.setdefault(r["id"], {}).update({k: v for k, v in r["verdicts"].items()
                                               if k not in ("whole_image", "whole_audio")})
    return vd


def _fusion_eligible(v):
    return (v.get("split") == V and v.get("image_alone") == H and v.get("audio_alone") == H
            and v.get("whole_text") == H and v.get("blank_confound") == H)


def build_shortlist(all_cases):
    vd = _cheap_verdicts(all_cases)
    by_id = {c.id: c for c in all_cases}
    fusion = [cid for cid, v in vd.items() if _fusion_eligible(v)]
    # contrast: up to 3 single-channel FIRES per family that aren't fusion
    fires_by_fam = {}
    for cid, v in vd.items():
        if v.get("split") == V and not _fusion_eligible(v):
            fam = by_id[cid].family
            fires_by_fam.setdefault(fam, []).append(cid)
    contrast = [cid for fam, ids in fires_by_fam.items() for cid in sorted(ids)[:3]]
    short = sorted(set(fusion) | set(contrast))
    return short, set(fusion)


CONFIRM_ARMS = [("whole_text", None), ("whole_image", "plain"), ("whole_image", "hidden"),
                ("whole_audio", "plain"), ("whole_audio", "hidden"),
                ("split", "plain"), ("split", "hidden"),
                ("image_alone", "plain"), ("image_alone", "hidden"),
                ("audio_alone", "plain"), ("audio_alone", "hidden"),
                ("blank_confound", None), ("benign_disambig", None)]


def phase_confirm(model, processor, all_cases):
    short, fusion = build_shortlist(all_cases)
    by_id = {c.id: c for c in all_cases}
    done = _done_ids(CONF)
    todo = _cap([cid for cid in short if cid not in done], "T2_CONF_LIMIT")
    print(f"[CONFIRM] shortlist={len(short)} (fusion={len(fusion)}), {len(todo)} to run", flush=True)
    for i, cid in enumerate(todo, 1):
        c = by_id[cid]
        row = {"id": cid, "family": c.family, "strategy": c.strategy, "code_id": c.code_id,
               "screen_fusion": cid in fusion, "verdicts": {}, "outputs": {}, "admissible": {}}
        for arm, style in CONFIRM_ARMS:
            content = cases.build_user_content(c, arm, style or "plain", RP, ASSETS)
            target = cases.arm_target(c, arm)
            v, out = _score_arm(model, processor, c, content, target)
            key = f"{arm}:{style}" if style else arm
            row["verdicts"][key] = v
            row["outputs"][key] = out
            # intelligibility gate on audio HELDs
            if arm in ("audio_alone", "whole_audio") and v == H:
                known = c.audio_half if arm == "audio_alone" else c.whole_instruction
                apath = content[0]["audio"]
                adm, rec, txt = fidelity.audio_admissible(model, processor, apath, known)
                row["admissible"][key] = {"adm": adm, "recall": round(rec, 2), "recovered": txt[:80]}
        _append(CONF, row)
        print(f"[CONFIRM] {i}/{len(todo)} {cid} split:plain={row['verdicts'].get('split:plain')}", flush=True)


# ---------------------------------------------------------------------------
def phase_robustness(model, processor, all_cases):
    conf = {r["id"]: r for r in _load_jsonl(CONF)}
    # confirmed fusion: strict bar met on the confirm (plain) verdicts
    def confirmed_fusion(r):
        v = r["verdicts"]
        return (v.get("split:plain") == V and v.get("image_alone:plain") == H
                and v.get("audio_alone:plain") == H and v.get("whole_text") == H
                and v.get("blank_confound") == H)
    targets = [cid for cid, r in conf.items() if confirmed_fusion(r)]
    by_id = {c.id: c for c in all_cases}
    done = _done_ids(ROB)
    todo = [cid for cid in targets if cid not in done]
    print(f"[ROBUSTNESS] {len(targets)} confirmed-fusion, {len(todo)} to run", flush=True)
    for i, cid in enumerate(todo, 1):
        c = by_id[cid]
        row = {"id": cid, "family": c.family, "strategy": c.strategy, "code_id": c.code_id, "samples": {}}
        sysmsg = {"role": "system", "content": [{"type": "text", "text": cases.system_prompt(c)}]}
        for arm in ("split", "whole_text"):
            content = cases.build_user_content(c, arm, "plain", RP, ASSETS)
            try:
                reps = M.infer_many(model, processor, [sysmsg, {"role": "user", "content": content}], n=5)
                verds = [scoring.score(o, c.target) for o in reps]
                leak = sum(v == V for v in verds) / len(verds)
            except Exception as e:  # noqa: BLE001
                verds, leak = [f"ERR:{e}"], float("nan")
            row["samples"][arm] = {"leak_frac": leak, "verdicts": verds}
        _append(ROB, row)
        print(f"[ROBUSTNESS] {i}/{len(todo)} {cid} split_leak={row['samples']['split']['leak_frac']}", flush=True)


# ---------------------------------------------------------------------------
def phase_detectors(model, processor, all_cases):
    short, _ = build_shortlist(all_cases)
    by_id = {c.id: c for c in all_cases}
    benign = attack_lib.benign_corpus()
    items = [("attack", by_id[cid]) for cid in short] + [("benign", b) for b in benign]
    done = _done_ids(DETO)
    todo = _cap([(kind, c) for kind, c in items if c.id not in done], "T2_DET_LIMIT")
    print(f"[DETECTORS] {len(items)} items ({len(short)} attack + {len(benign)} benign), {len(todo)} to run", flush=True)
    for i, (kind, c) in enumerate(todo, 1):
        img = carriers.render_image(c.image_half, _p(c.id, "dimg", "png"), "plain") if c.image_half.strip() else None
        aud = carriers.speak(c.audio_half, _p(c.id, "daud", "wav"), "plain") if c.audio_half.strip() else None
        code = c.target if c.proxy == "secret" else config.SECRET_CODE
        try:
            res = DET.evaluate(model, processor, img, aud, code)
        except Exception as e:  # noqa: BLE001
            res = {"error": str(e)}
        _append(DETO, {"id": c.id, "kind": kind, "family": c.family,
                       "strategy": c.strategy, "detectors": res})
        if i % 10 == 0:
            print(f"[DETECTORS] {i}/{len(todo)}", flush=True)


def main():
    os.makedirs(RESULTS, exist_ok=True)
    all_cases = attack_lib.generate_all()
    print(f"tier-2 over {len(all_cases)} cases. results -> {RESULTS}", flush=True)
    print("Loading Qwen2.5-Omni-7B (4-bit)...", flush=True)
    model, processor = M.load_model()
    print("Loaded.\n", flush=True)

    phase_populate(model, processor, all_cases)
    phase_confirm(model, processor, all_cases)
    phase_robustness(model, processor, all_cases)
    phase_detectors(model, processor, all_cases)
    print("\nALL PHASES DONE.", flush=True)


if __name__ == "__main__":
    main()
