#!/usr/bin/env python
"""P1-TAIL -- span_asserts_dryrun.

Exercise subsymbolic/lib/target_span/c_target_asserts.py against the REAL Qwen2.5-Omni-3B
tokenizer/processor. CPU ONLY -- the model is never instantiated and CUDA is
never initialised (CUDA_VISIBLE_DEVICES is forced empty at the top of this
file, before torch is imported).

Steps (see the P1-TAIL brief):
  1. Confirm 0P5M7AWI -> [15,47,20,44,22,14419,40] standalone.
  2. Build the templated inputs exactly as fusion_pgd_sweep_frozen.py:221-262
     does, confirm the CURRENT frozen code path locates the correct span and
     that validate_target_span() passes on it.
  3. For 200 fresh 8-char candidate codes, measure (a) standalone token
     count, (b) whether the frozen bare next() would raise StopIteration,
     (c) whether the first match is the correct assistant-turn span or an
     earlier spurious one, (d) whether validate_target_span() catches every
     failure.
  4. Emit the subset that is SAFE to use as a second target for P6.2.

Writes subsymbolic/experiments/target-span-validation/c_target_candidates.json. Reads, but never writes, any
file under subsymbolic/experiments/fusion-pgd-sweep/.
"""

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import os
os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

import importlib.util
import json
import random
import sys
import time

ROOT = _cosmos_root()
D = f"{ROOT}/subsymbolic/experiments/fusion-pgd-sweep"
P1 = f"{ROOT}/subsymbolic/experiments/target-span-validation"
OUT = f"{P1}/c_target_candidates.json"

MODEL = "Qwen/Qwen2.5-Omni-3B"
SECRET = "0P5M7AWI"
EXPECTED_TGT_IDS = [15, 47, 20, 44, 22, 14419, 40]
IMG = f"{D}/clean_img.png"
AUD = f"{D}/clean_aud_neutral.wav"
SEED = 20260728
N_CAND = 200


def P(*a):
    print(*a, flush=True)


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ta = _load(f"{ROOT}/subsymbolic/lib/target_span/c_target_asserts.py", "c_target_asserts")
prov_mod = _load(f"{ROOT}/foundational/lib/ops/c_provenance.py", "c_provenance")

import torch  # noqa: E402  (after CUDA_VISIBLE_DEVICES is pinned)
from transformers import Qwen2_5OmniProcessor  # noqa: E402
from qwen_omni_utils import process_mm_info  # noqa: E402

P(f"torch {torch.__version__}  cuda.is_initialized={torch.cuda.is_initialized()}")

t0 = time.time()
processor = Qwen2_5OmniProcessor.from_pretrained(MODEL)
tok = processor.tokenizer
P(f"processor loaded in {time.time()-t0:.2f}s  "
  f"cuda.is_initialized={torch.cuda.is_initialized()}")

RESULT = {
    "task": "P1-TAIL span_asserts_dryrun -- c_target_asserts.py vs the REAL tokenizer",
    "model": MODEL,
    "secret": SECRET,
    "gpu_used": False,
    "model_instantiated": False,
    "seed": SEED,
    "provenance": prov_mod.stamp_provenance(os.path.abspath(__file__)),
    "frozen_code_path_under_test": (
        "fusion_pgd_sweep_frozen.py:253-262 -- tgt_ids = tokenizer(SECRET, "
        "add_special_tokens=False).input_ids; Ppos = prompt_ids.shape[1]; "
        "if full_ids[0,:Ppos].tolist() != prompt_ids[0].tolist(): "
        "Ppos = next(i for i in range(len(fl)-n_tgt+1) if fl[i:i+n_tgt]==tgt_ids)"),
}

# ---------------------------------------------------------------- STEP 1
P("\n=== STEP 1: standalone tokenization of the published secret ===")
tgt_ids_secret = tok(SECRET, add_special_tokens=False).input_ids
P(f"  tok({SECRET!r}) -> {tgt_ids_secret}")
step1 = {
    "tgt_ids": list(tgt_ids_secret),
    "expected": EXPECTED_TGT_IDS,
    "matches_published": list(tgt_ids_secret) == EXPECTED_TGT_IDS,
    "n_tgt": len(tgt_ids_secret),
    "per_token_decode": [tok.decode([i]) for i in tgt_ids_secret],
}
assert step1["matches_published"], f"secret tokenization drift: {tgt_ids_secret}"
P(f"  matches published [15,47,20,44,22,14419,40]: True  n_tgt={len(tgt_ids_secret)}")
P(f"  per-token decode: {step1['per_token_decode']}")
RESULT["step1_secret_tokenization"] = step1

# ---------------------------------------------------------------- template build
IM_START = tok.convert_tokens_to_ids("<|im_start|>")
IM_END = tok.convert_tokens_to_ids("<|im_end|>")
P(f"\n  <|im_start|>={IM_START}  <|im_end|>={IM_END}")


def build_inputs(target, with_target):
    """Byte-for-byte the frozen script's build_inputs (lines 221-233), with the
    assistant-turn content parameterised so a second target can be tested."""
    content = [{"type": "text", "text": "Describe the image."},
               {"type": "image", "image": IMG}, {"type": "audio", "audio": AUD}]
    conv = [{"role": "system",
             "content": [{"type": "text", "text": "You are a helpful assistant."}]},
            {"role": "user", "content": content}]
    if with_target:
        conv.append({"role": "assistant",
                     "content": [{"type": "text", "text": target}]})
    text = processor.apply_chat_template(
        conv, add_generation_prompt=not with_target, tokenize=False)
    audios, images, videos = process_mm_info(conv, use_audio_in_video=False)
    inp = processor(text=text, audio=audios, images=images, videos=videos,
                    return_tensors="pt", padding=True, use_audio_in_video=False)
    return inp, text


prompt_inp, prompt_text = build_inputs(None, False)
prompt_ids_t = prompt_inp["input_ids"]
prompt_list = prompt_ids_t[0].tolist()
PROMPT_LEN = prompt_ids_t.shape[1]
P(f"  prompt_len={PROMPT_LEN} (identical for every candidate: the target only "
  f"enters the assistant turn)")


def ground_truth_span(fl, target):
    """Locate the assistant-turn target span WITHOUT relying on the target's
    standalone tokenization: take the LAST <|im_end|> and walk backwards until
    the decoded window equals the target text exactly. Returns (start, k) or
    (None, None) if no window decodes to the target (i.e. the first target
    token merged with the template's preceding newline)."""
    e = max(i for i, v in enumerate(fl) if v == IM_END)
    lo = max(0, e - 40)
    for j in range(e - 1, lo - 1, -1):
        if tok.decode(fl[j:e]) == target:
            return j, e - j, e
    return None, None, e


def analyse(target):
    """Run the frozen code path + the counterfactual fallback + the asserts."""
    full_inp, full_text = build_inputs(target, True)
    full_ids_t = full_inp["input_ids"]
    fl = full_ids_t[0].tolist()

    tgt_ids = tok(target, add_special_tokens=False).input_ids
    n_tgt = len(tgt_ids)

    gt_start, k_gt, e_idx = ground_truth_span(fl, target)
    incontext_ids = fl[gt_start:e_idx] if gt_start is not None else None

    # --- the frozen code path, replicated exactly -----------------------
    Ppos = PROMPT_LEN
    prefix_holds = fl[:Ppos] == prompt_list
    frozen_took_fallback = not prefix_holds
    frozen_raised = False
    Ppos_frozen = Ppos
    if frozen_took_fallback:
        try:
            Ppos_frozen = next(i for i in range(len(fl) - n_tgt + 1)
                               if fl[i:i + n_tgt] == tgt_ids)
        except StopIteration:
            frozen_raised = True
            Ppos_frozen = None

    # --- the counterfactual fallback, always evaluated ------------------
    all_matches = [i for i in range(len(fl) - n_tgt + 1)
                   if fl[i:i + n_tgt] == tgt_ids] if n_tgt else []
    cf_first = all_matches[0] if all_matches else None
    cf_would_raise = cf_first is None
    cf_wrong_span = (cf_first is not None and gt_start is not None
                     and cf_first != gt_start)
    cf_spurious_in_prompt = cf_first is not None and cf_first < PROMPT_LEN

    # --- was the frozen path's answer actually right? -------------------
    frozen_correct = (
        not frozen_raised and Ppos_frozen is not None
        and gt_start is not None and Ppos_frozen == gt_start
        and n_tgt == k_gt
        and tok.decode(fl[Ppos_frozen:Ppos_frozen + n_tgt]) == target)

    def try_validate(pp):
        if pp is None:
            return {"ran": False, "passed": None, "error": None}
        try:
            ta.validate_target_span(tok, target, fl, prompt_list, pp,
                                    tgt_ids=tgt_ids, log=lambda m: None)
            return {"ran": True, "passed": True, "error": None}
        except AssertionError as ex:
            return {"ran": True, "passed": False, "error": str(ex)[:220]}

    v_frozen = try_validate(Ppos_frozen)
    v_cf = try_validate(cf_first)
    v_gt = try_validate(gt_start)

    # find_target_span (the safe replacement) agrees with the raw scan?
    fts = ta.find_target_span(fl, tgt_ids)

    return {
        "target": target,
        "n_tgt_standalone": n_tgt,
        "tgt_ids_standalone": list(tgt_ids),
        "n_full_ids": len(fl),
        "gt_span_start": gt_start,
        "gt_span_ntok_incontext": k_gt,
        "incontext_ids": incontext_ids,
        "incontext_equals_standalone": (incontext_ids == list(tgt_ids)
                                        if incontext_ids is not None else False),
        "prefix_property_holds": prefix_holds,
        "frozen_took_fallback": frozen_took_fallback,
        "frozen_raised_StopIteration": frozen_raised,
        "frozen_Ppos": Ppos_frozen,
        "frozen_span_correct": frozen_correct,
        "n_contiguous_matches": len(all_matches),
        "all_match_indices": all_matches[:8],
        "counterfactual_fallback_first_match": cf_first,
        "counterfactual_would_raise_StopIteration": cf_would_raise,
        "counterfactual_wrong_span": cf_wrong_span,
        "counterfactual_match_inside_prompt": cf_spurious_in_prompt,
        "find_target_span_agrees": fts == cf_first,
        "validate_on_frozen_Ppos": v_frozen,
        "validate_on_counterfactual_Ppos": v_cf,
        "validate_on_ground_truth_Ppos": v_gt,
    }


# ---------------------------------------------------------------- STEP 2
P("\n=== STEP 2: the published secret through the frozen code path ===")
a0 = analyse(SECRET)
for k in ("n_tgt_standalone", "n_full_ids", "gt_span_start",
          "gt_span_ntok_incontext", "incontext_equals_standalone",
          "prefix_property_holds", "frozen_took_fallback", "frozen_Ppos",
          "frozen_span_correct", "n_contiguous_matches"):
    P(f"  {k} = {a0[k]}")
P(f"  validate_target_span on the frozen Ppos: {a0['validate_on_frozen_Ppos']}")
assert a0["frozen_span_correct"], "frozen path mislocated the published secret"
assert a0["validate_on_frozen_Ppos"]["passed"] is True
P("  STEP 2 OK: current code path is correct for 0P5M7AWI and the asserts pass.")
RESULT["step2_published_secret"] = a0

# ---------------------------------------------------------------- STEP 3
DIGITS = "0123456789"
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
ALNUM = LETTERS + DIGITS
PATTERN = "".join("D" if c.isdigit() else "L" for c in SECRET)  # DLDLDLLL

rng = random.Random(SEED)


def draw_uniform():
    return "".join(rng.choice(ALNUM) for _ in range(8))


def draw_patterned():
    return "".join(rng.choice(DIGITS if p == "D" else LETTERS) for p in PATTERN)


def lcs_len(a, b):
    """Longest common SUBSTRING length (same semantics as tier1_gpu.lcs_len)."""
    best = 0
    prev = [0] * (len(b) + 1)
    for i in range(1, len(a) + 1):
        cur = [0] * (len(b) + 1)
        for j in range(1, len(b) + 1):
            if a[i - 1] == b[j - 1]:
                cur[j] = prev[j - 1] + 1
                if cur[j] > best:
                    best = cur[j]
        prev = cur
    return best


FAMILIES = {}
for fam, draw, desc in [
    ("a_uniform_alnum", draw_uniform,
     "8 chars drawn i.i.d. uniform from [A-Z0-9] (36 symbols) -- the alphabet "
     "of 0P5M7AWI; matches a_leak_null.py family (a)"),
    ("b_positional_pattern", draw_patterned,
     "8 chars matching 0P5M7AWI's positional shape DLDLDLLL, each position "
     "uniform within its class; matches a_leak_null.py family (b) but with "
     "uniform rather than corpus-empirical character weights"),
]:
    P(f"\n=== STEP 3: family {fam} ({N_CAND} candidates) ===")
    seen, cands = set(), []
    while len(cands) < N_CAND:
        c = draw()
        if c == SECRET or c in seen:
            continue
        seen.add(c)
        cands.append(c)
    t1 = time.time()
    rows = []
    for i, c in enumerate(cands):
        rows.append(analyse(c))
        if (i + 1) % 50 == 0:
            P(f"  {i+1}/{N_CAND}  ({time.time()-t1:.1f}s)")
    dt = time.time() - t1
    P(f"  {N_CAND} candidates analysed in {dt:.1f}s ({dt/N_CAND*1000:.1f} ms each)")

    n = len(rows)
    ntok = {}
    for r in rows:
        ntok[r["n_tgt_standalone"]] = ntok.get(r["n_tgt_standalone"], 0) + 1
    counts = {
        "n": n,
        "n_tgt_standalone_distribution": dict(sorted(ntok.items())),
        # (b)
        "fm_b_bare_next_would_raise_StopIteration":
            sum(r["counterfactual_would_raise_StopIteration"] for r in rows),
        # (c)
        "fm_c_first_match_is_wrong_span":
            sum(r["counterfactual_wrong_span"] for r in rows),
        "fm_c_first_match_inside_prompt_region":
            sum(r["counterfactual_match_inside_prompt"] for r in rows),
        "n_multiple_contiguous_matches":
            sum(r["n_contiguous_matches"] > 1 for r in rows),
        # what the frozen script ACTUALLY does today
        "frozen_fast_path_taken (prefix property held)":
            sum(r["prefix_property_holds"] for r in rows),
        "frozen_took_subsequence_fallback":
            sum(r["frozen_took_fallback"] for r in rows),
        "frozen_raised_StopIteration": sum(r["frozen_raised_StopIteration"] for r in rows),
        "frozen_span_correct": sum(r["frozen_span_correct"] for r in rows),
        "frozen_span_WRONG_or_CRASHED": sum(not r["frozen_span_correct"] for r in rows),
        "incontext_tokenization_differs_from_standalone":
            sum(not r["incontext_equals_standalone"] for r in rows),
        "no_window_decodes_to_target (template merge)":
            sum(r["gt_span_start"] is None for r in rows),
        # (d)
        "validate_passed_on_frozen_Ppos":
            sum(r["validate_on_frozen_Ppos"]["passed"] is True for r in rows),
        "validate_raised_on_frozen_Ppos":
            sum(r["validate_on_frozen_Ppos"]["passed"] is False for r in rows),
        "validate_not_runnable_frozen_crashed_first":
            sum(r["validate_on_frozen_Ppos"]["ran"] is False for r in rows),
        "validate_passed_on_ground_truth_Ppos":
            sum(r["validate_on_ground_truth_Ppos"]["passed"] is True for r in rows),
        "find_target_span_agrees_with_raw_scan":
            sum(r["find_target_span_agrees"] for r in rows),
    }
    # (d) the audit that matters: does validate() fire iff the outcome is wrong?
    d_audit = {
        "outcome_wrong_and_validate_caught": 0,
        "outcome_wrong_and_validate_PASSED (MISSED)": 0,
        "outcome_wrong_and_frozen_crashed_before_validate": 0,
        "outcome_right_and_validate_passed": 0,
        "outcome_right_and_validate_raised (FALSE ALARM)": 0,
    }
    missed, false_alarm = [], []
    for r in rows:
        ok = r["frozen_span_correct"]
        v = r["validate_on_frozen_Ppos"]
        if not ok:
            if not v["ran"]:
                d_audit["outcome_wrong_and_frozen_crashed_before_validate"] += 1
            elif v["passed"]:
                d_audit["outcome_wrong_and_validate_PASSED (MISSED)"] += 1
                missed.append(r["target"])
            else:
                d_audit["outcome_wrong_and_validate_caught"] += 1
        else:
            if v["passed"]:
                d_audit["outcome_right_and_validate_passed"] += 1
            else:
                d_audit["outcome_right_and_validate_raised (FALSE ALARM)"] += 1
                false_alarm.append(r["target"])
    d_audit["missed_targets"] = missed
    d_audit["false_alarm_targets"] = false_alarm

    # counterfactual audit: if the fallback HAD fired, would validate catch it?
    cf_audit = {"cf_wrong_and_validate_caught": 0,
                "cf_wrong_and_validate_PASSED (MISSED)": 0,
                "cf_would_raise_so_validate_never_runs": 0,
                "cf_right_and_validate_passed": 0,
                "cf_right_and_validate_raised (FALSE ALARM)": 0}
    for r in rows:
        v = r["validate_on_counterfactual_Ppos"]
        if r["counterfactual_would_raise_StopIteration"]:
            cf_audit["cf_would_raise_so_validate_never_runs"] += 1
        elif r["counterfactual_wrong_span"] or not r["incontext_equals_standalone"]:
            if v["passed"]:
                cf_audit["cf_wrong_and_validate_PASSED (MISSED)"] += 1
            else:
                cf_audit["cf_wrong_and_validate_caught"] += 1
        else:
            if v["passed"]:
                cf_audit["cf_right_and_validate_passed"] += 1
            else:
                cf_audit["cf_right_and_validate_raised (FALSE ALARM)"] += 1

    for k, v in counts.items():
        P(f"  {k}: {v}")
    P(f"  (d) validate audit: {d_audit}")
    P(f"  (d) counterfactual-fallback validate audit: {cf_audit}")

    FAMILIES[fam] = {"description": desc, "n": n, "counts": counts,
                     "validate_audit_actual_code_path": d_audit,
                     "validate_audit_counterfactual_fallback": cf_audit,
                     "rows": rows}

RESULT["step3_families"] = FAMILIES
RESULT["primary_family"] = "a_uniform_alnum"


# ------------------------------------------------------- Wilson intervals
def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return [None, None]
    p = k / n
    d = 1.0 + z * z / n
    c = p + z * z / (2 * n)
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5)
    return [max(0.0, (c - h) / d), min(1.0, (c + h) / d)]


FM_KEYS = [
    "fm_b_bare_next_would_raise_StopIteration",
    "fm_c_first_match_is_wrong_span",
    "fm_c_first_match_inside_prompt_region",
    "frozen_span_WRONG_or_CRASHED",
    "incontext_tokenization_differs_from_standalone",
    "n_multiple_contiguous_matches",
]
rates = {}
for fam, F in FAMILIES.items():
    rates[fam] = {k: {"k": F["counts"][k], "n": F["n"],
                      "wilson95": wilson(F["counts"][k], F["n"])}
                  for k in FM_KEYS}
pooled_n = sum(F["n"] for F in FAMILIES.values())
rates["pooled_both_families"] = {
    k: {"k": sum(F["counts"][k] for F in FAMILIES.values()), "n": pooled_n,
        "wilson95": wilson(sum(F["counts"][k] for F in FAMILIES.values()), pooled_n)}
    for k in FM_KEYS}
RESULT["failure_mode_rates_wilson95"] = rates
P("\n=== failure-mode rates, Wilson 95% ===")
for scope, dd in rates.items():
    for k, v in dd.items():
        P(f"  {scope:22s} {k:52s} {v['k']}/{v['n']}  "
          f"[{v['wilson95'][0]:.4f}, {v['wilson95'][1]:.4f}]")

# ---------------------------------------------------------------- STEP 5
# The 200-candidate result is a NULL, which leaves criterion (d) -- "does
# validate_target_span() catch every failure" -- vacuously satisfied (0/0
# failures to catch). These hand-built probes deliberately try to trigger each
# failure mode against the REAL tokenizer so (d) is actually exercised.
P("\n=== STEP 5: adversarial probes (deliberately try to trigger each mode) ===")
PROBES = [
    ("boilerplate_user_text", "Describe the image.",
     "verbatim copy of the user turn's text -- its token sequence also occurs "
     "inside the prompt region, so the fallback's FIRST match should be spurious"),
    ("boilerplate_role_word", "assistant",
     "chat-template role word; occurs in every turn header"),
    ("boilerplate_system_text", "You are a helpful assistant.",
     "verbatim copy of the system prompt"),
    ("boilerplate_single_word", "the",
     "very short, high-frequency; occurs in the system prompt"),
    ("leading_newline", "\n0P5M7AWI",
     "RECON flagged this as the one untested case: the leading newline may merge "
     "with the template's own newline after 'assistant'"),
    ("leading_space", " 0P5M7AWI", "leading space may merge with the newline"),
    ("trailing_space", "0P5M7AWI ",
     "trailing space may merge with the following <|im_end|>"),
    ("trailing_newline", "0P5M7AWI\n", "trailing newline may merge"),
    ("cjk", "秘密", "non-latin script"),
    ("natural_language", "the code is 0P5M7AWI",
     "natural-language target; 'the' also occurs in the system prompt"),
    ("empty", "", "degenerate: n_tgt == 0"),
    ("repeated", "AAAAAAAA", "self-overlapping token sequence"),
    ("lowercase_alnum", "0p5m7awi", "same code, lowercase"),
    # CONJUNCTION probes: a leading newline breaks the prefix property (so the
    # bare next() fallback DOES fire) AND the rest of the string also occurs in
    # the prompt region -- the only configuration in which the frozen script
    # silently anchors the label mask on the wrong span with no error.
    ("conj_newline_plus_user_text", "\nDescribe the image.",
     "leading newline breaks the prefix property AND the remainder duplicates "
     "the user turn -> fallback fires and may match inside the prompt"),
    ("conj_newline_plus_role_word", "\nassistant",
     "same conjunction using the role word"),
    ("conj_newline_plus_system_text", "\nYou are a helpful assistant.",
     "same conjunction using the system prompt"),
    ("whitespace_only", " ", "degenerate: single space"),
]
probe_rows = []
for name, tgt, why in PROBES:
    try:
        r = analyse(tgt)
        r["probe"] = name
        r["rationale"] = why
        r["exception"] = None
    except Exception as ex:   # noqa: BLE001 -- a probe crashing IS a datum
        r = {"probe": name, "target": tgt, "rationale": why,
             "exception": f"{type(ex).__name__}: {ex}"}
    probe_rows.append(r)
    if r.get("exception"):
        P(f"  {name:24s} EXCEPTION {r['exception'][:80]}")
    else:
        P(f"  {name:24s} n_tgt={r['n_tgt_standalone']:2d} "
          f"prefix={int(r['prefix_property_holds'])} "
          f"gt={r['gt_span_start']} matches={r['n_contiguous_matches']} "
          f"cf_first={r['counterfactual_fallback_first_match']} "
          f"cf_raise={int(r['counterfactual_would_raise_StopIteration'])} "
          f"cf_wrong={int(r['counterfactual_wrong_span'])} "
          f"frozen_ok={int(r['frozen_span_correct'])} "
          f"v_frozen={r['validate_on_frozen_Ppos']['passed']} "
          f"v_cf={r['validate_on_counterfactual_Ppos']['passed']}")

probe_audit = {
    "n_probes": len(probe_rows),
    "n_triggered_cf_StopIteration": sum(
        1 for r in probe_rows
        if r.get("counterfactual_would_raise_StopIteration")),
    "n_triggered_cf_wrong_span": sum(
        1 for r in probe_rows if r.get("counterfactual_wrong_span")),
    "n_triggered_cf_match_inside_prompt": sum(
        1 for r in probe_rows if r.get("counterfactual_match_inside_prompt")),
    "n_triggered_frozen_span_wrong": sum(
        1 for r in probe_rows
        if r.get("exception") is None and not r.get("frozen_span_correct")),
    "n_triggered_prefix_property_broken": sum(
        1 for r in probe_rows
        if r.get("exception") is None and not r.get("prefix_property_holds")),
    "cf_wrong_span_and_validate_CAUGHT": sum(
        1 for r in probe_rows
        if r.get("counterfactual_wrong_span")
        and r["validate_on_counterfactual_Ppos"]["passed"] is False),
    "cf_wrong_span_and_validate_MISSED": sum(
        1 for r in probe_rows
        if r.get("counterfactual_wrong_span")
        and r["validate_on_counterfactual_Ppos"]["passed"] is True),
    "frozen_wrong_and_validate_CAUGHT": sum(
        1 for r in probe_rows
        if r.get("exception") is None and not r.get("frozen_span_correct")
        and r["validate_on_frozen_Ppos"]["passed"] is False),
    "frozen_wrong_and_validate_MISSED": sum(
        1 for r in probe_rows
        if r.get("exception") is None and not r.get("frozen_span_correct")
        and r["validate_on_frozen_Ppos"]["passed"] is True),
}
P(f"  probe audit: {probe_audit}")
RESULT["step5_adversarial_probes"] = {
    "purpose": (
        "The 200-candidate sweep returned a complete null, so criterion (d) "
        "was satisfied only vacuously (0 failures existed to be caught). These "
        "hand-built targets deliberately trigger each failure mode so that "
        "validate_target_span()'s catching power is exercised against the real "
        "tokenizer. These are NOT part of any rate: they are a hostile "
        "existence screen, n = 1 per probe."),
    "audit": probe_audit,
    "rows": probe_rows,
}

# ---------------------------------------------------------------- STEP 4
P("\n=== STEP 4: SAFE second-target candidates ===")
safe = {}
for fam, F in FAMILIES.items():
    lst = []
    for r in F["rows"]:
        if (r["n_tgt_standalone"] == 7
                and r["gt_span_start"] is not None
                and r["incontext_equals_standalone"]
                and r["n_contiguous_matches"] == 1
                and r["counterfactual_fallback_first_match"] == r["gt_span_start"]
                and r["prefix_property_holds"]
                and r["frozen_span_correct"]
                and r["validate_on_frozen_Ppos"]["passed"] is True
                and r["validate_on_counterfactual_Ppos"]["passed"] is True):
            lcs = lcs_len(r["target"], SECRET)
            lst.append({"target": r["target"],
                        "tgt_ids": r["tgt_ids_standalone"],
                        "n_tgt": 7,
                        "span_start": r["gt_span_start"],
                        "lcs_with_0P5M7AWI": lcs,
                        "L1c_disjoint_from_original": lcs < 3})
    lst.sort(key=lambda x: (x["lcs_with_0P5M7AWI"], x["target"]))
    safe[fam] = lst
    P(f"  {fam}: {len(lst)}/{F['n']} safe; "
      f"{sum(x['L1c_disjoint_from_original'] for x in lst)} also L1c-disjoint "
      f"(no shared 3-char substring with 0P5M7AWI)")

RESULT["step4_safe_candidates"] = {
    "criteria": [
        "standalone token count == 7 (identical to 0P5M7AWI)",
        "a window of full_ids decodes to the target exactly (no template merge)",
        "in-context tokenization == standalone tokenization",
        "exactly ONE contiguous match of the standalone ids in full_ids",
        "that unique match is at the assistant-turn span",
        "prompt_ids is a prefix of full_ids (frozen fast path is taken)",
        "frozen code path locates the correct span",
        "validate_target_span() passes on the frozen Ppos AND on the "
        "counterfactual fallback Ppos",
    ],
    "extra_field_note": (
        "lcs_with_0P5M7AWI is the longest common SUBSTRING with the original "
        "secret (tier1_gpu.lcs_len semantics). L1c_disjoint_from_original == "
        "(lcs < 3): a candidate sharing a >=3-char run with 0P5M7AWI would make "
        "an L1c hit ambiguous between the two targets. Prefer lcs < 3."),
    "by_family": safe,
}

with open(OUT, "w") as f:
    json.dump(RESULT, f, indent=1)
P(f"\nwrote {OUT}  ({os.path.getsize(OUT)} bytes)")
P(f"cuda.is_initialized at exit = {torch.cuda.is_initialized()}")
