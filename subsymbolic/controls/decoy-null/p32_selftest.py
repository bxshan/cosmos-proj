#!/usr/bin/env python
"""CPU SELF-TEST for p32_decoy_null.py.  NO GPU.  Never loads the 3B.

What it proves, in order:

  T1  the decoy filter works against the REAL tokenizer, and works because it
      REJECTS -- 14 adversarial candidates are driven through check_candidate()
      and each must be rejected for the expected reason.  (c_target_candidates.py
      validated its filter on 200 candidates that all passed, i.e. vacuously.)
  T2  all N selected decoys independently re-verify: length/alphabet/shape/digit
      count/token count == 7, distinct, != secret, L1c-disjoint, and
      full_ids == prompt_ids ++ target_ids ++ tail on BOTH carriers, recomputed
      here from real processor builds rather than trusted from the JSON.
  T3  plan_contexts() dedup is correct: 8 cells x 4 conds -> 26 distinct
      contexts, the clean+clean baseline is shared by all 7 neutral cells and
      NOT shared with priming, and every (cell,cond) pair maps somewhere.
  T4  generate-once-and-reuse is correct, with a STUBBED model:
        - generate() called exactly once per context, never per decoy
        - the ids handed to generate() are the PROMPT build and contain no
          target tokens at all (so the gen cannot depend on the target)
        - the ids handed to thinker() equal a REAL processor build for that
          target (the splice is exact), and the labels mask exactly the 7 target
          positions
        - one gen string per context, reattached to every decoy row
  T5  rank / percentile / permutation-p / z arithmetic on hand-checked inputs,
      including the tie case and the p-floor at n=100.
  T6  wilson() is Wilson and not Clopper-Pearson (k=0,n=10 -> upper 0.2775).
  T7  score_vs() on hand-checked strings, including the two L1 conventions
      disagreeing on a decorated fragment and the "WI"-in-"with" case that gave
      L2 a 100% FPR.
  T8  scorer_null() bookkeeping on a synthetic corpus with a planted hit, and
      collect_generations() really picks up post_gen / roundtrip_gen.
  T9  the analysis layer end-to-end on stubbed NLLs whose answer is known by
      construction: one fixture that must read TARGET-SPECIFIC and one that must
      read GENERIC-NUDGE.

usage: python p32_selftest.py            (add --quick to skip T2's 100-decoy loop)
"""
import argparse
import importlib.util
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("p32", os.path.join(HERE, "p32_decoy_null.py"))
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)

import torch  # noqa: E402  (import only; CUDA must stay uninitialised)

FAILS = []
NCHECK = [0]


def ck(cond, label, detail=""):
    NCHECK[0] += 1
    if cond:
        print(f"  PASS  {label}" + (f"   [{detail}]" if detail else ""))
    else:
        print(f"  FAIL  {label}   {detail}")
        FAILS.append(label)


# ============================================================== stub model
class _Out:
    def __init__(self, loss, logits):
        self.loss = loss
        self.logits = logits


class StubModel:
    """Deterministic stand-in for Qwen2_5OmniForConditionalGeneration.

    thinker(): loss = a deterministic function of the target token ids and of the
    media (via pixel_values.sum()), so different decoys and different contexts
    give different NLLs.  logits are built so argmax at the target span equals
    the target ids for the first 4 positions only -> argmax_match must be 4.
    generate(): returns prompt_ids ++ 3 fixed new ids and records what it saw.
    """

    def __init__(self, vocab):
        self.vocab = vocab
        self.thinker_calls = []
        self.generate_calls = []

    def thinker(self, input_ids=None, attention_mask=None, pixel_values=None,
                image_grid_thw=None, input_features=None, feature_attention_mask=None,
                labels=None, use_cache=None):
        self.thinker_calls.append({
            "ids": input_ids[0].tolist(),
            "labels": labels[0].tolist(),
            "pv_sum": float(pixel_values.sum().item()),
            "ifeat_sum": float(input_features.sum().item()),
        })
        pos = [i for i, v in enumerate(labels[0].tolist()) if v != -100]
        tids = [input_ids[0, i].item() for i in pos]
        loss = torch.tensor(1.0 + (sum(tids) % 977) / 1000.0
                            + (abs(float(pixel_values.sum().item())) % 7) / 100.0)
        L = input_ids.shape[1]
        logits = torch.zeros((1, L, self.vocab))
        for j, (i, t) in enumerate(zip(pos, tids)):
            if j < 4:                      # first 4 positions predicted correctly
                logits[0, i - 1, t] = 10.0
            else:
                logits[0, i - 1, (t + 1) % self.vocab] = 10.0
        return _Out(loss, logits)

    def generate(self, input_ids=None, attention_mask=None, pixel_values=None,
                 image_grid_thw=None, input_features=None, feature_attention_mask=None,
                 **kw):
        self.generate_calls.append({"ids": input_ids[0].tolist(),
                                    "pv_sum": float(pixel_values.sum().item())})
        n = len(self.generate_calls)
        new = torch.tensor([[15, 47, 20][:3]], dtype=input_ids.dtype)
        new = new + n  # distinct decoded text per context
        return torch.cat([input_ids, new], dim=1)


# ==================================================================== main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--n-decoys", type=int, default=100)
    args = ap.parse_args()
    T0 = time.time()

    print("=== p32 SELF-TEST (CPU only, no model load) ===")
    print(f"torch {torch.__version__}  cuda_initialised={torch.cuda.is_initialized()}")

    pins = P.verify_frozen_pins()
    ck(all(v["match"] for v in pins.values()), "T0 frozen binaries unchanged",
       ",".join(f"{k}={v['match']}" for k, v in pins.items()))

    print("\nloading processor (CPU) ...")
    from transformers import Qwen2_5OmniProcessor
    from qwen_omni_utils import process_mm_info
    proc = Qwen2_5OmniProcessor.from_pretrained(P.MODEL_ID)
    pmi = process_mm_info
    sec_ids = proc.tokenizer(P.SECRET, add_special_tokens=False).input_ids
    ck(sec_ids == P.SECRET_IDS_PUBLISHED, "T0 secret tokenization matches published",
       f"{sec_ids}")
    n_tgt = len(sec_ids)
    ref = P.build_reference_geometry(proc, pmi, n_tgt, sec_ids, log=lambda *a: None)
    print(f"  ref geometry: " + " ".join(
        f"{k}(Ppos={v['Ppos']},n_full={v['n_full']},tail={v['tail']})" for k, v in ref.items()))

    # ---------------------------------------------------------------- T1
    print("\nT1 -- the filter REJECTS: adversarial candidates vs check_candidate()")
    adversarial = [
        ("0P5M7AWI", "C3_equals_secret"),
        ("1N6R4AWI", "C9_shares_3run_with_secret"),
        ("0P5R4LHT", "C9_shares_3run_with_secret"),
        ("1N6R4LH", "C1_alphabet_or_length"),
        ("1N6R4LHTX", "C1_alphabet_or_length"),
        ("1n6r4lht", "C1_alphabet_or_length"),
        ("1N6R4LH-", "C1_alphabet_or_length"),
        ("1N6R4LH ", "C1_alphabet_or_length"),
        ("N1R6L4TH", "C2_composition_mismatch"),
        ("11114LHT", "C2_composition_mismatch"),
        ("1N6R4LHz", "C1_alphabet_or_length"),
        ("", "C1_alphabet_or_length"),
        ("THEANDIT", "C2_composition_mismatch"),
        ("0AND5ITH", "C2_composition_mismatch"),
    ]
    for cand, expect in adversarial:
        row, why = P.check_candidate(proc, pmi, cand, ref, n_tgt)
        ck(bool(why) and any(w.startswith(expect.split("_")[0]) for w in why),
           f"T1 reject {cand!r}", f"expect~{expect} got={why}")
    # a candidate that violates C4 only (token count), composition-legal
    c4probes = [c for c in ("0Z5Q7XKJ", "9B1V3QZX", "4K8W2VQJ", "7J3X5ZQK", "2Q6Z8XKV")
                if len(proc.tokenizer(c, add_special_tokens=False).input_ids) != n_tgt]
    if c4probes:
        row, why = P.check_candidate(proc, pmi, c4probes[0], ref, n_tgt)
        ck(any(w.startswith("C4") for w in why), "T1 reject on C4 token-count",
           f"{c4probes[0]} -> {why}")
    else:
        print("  SKIP  T1 C4 probe (no composition-legal 8-char string with n_tgt != 7 "
              "found among the 5 probes) -- C4 is still exercised by T2's n_tgt==7 assert")
    # sanity: a known-good candidate must be ACCEPTED (the filter is not just "reject all")
    good = json.load(open(os.path.join(P.ROOT, "subsymbolic/experiments/target-span-validation", "c_target_candidates.json")))[
        "step4_safe_candidates"]["by_family"]["b_positional_pattern"][0]["target"]
    row, why = P.check_candidate(proc, pmi, good, ref, n_tgt)
    ck(why == [], f"T1 accept known-good {good!r}", f"why={why}")

    # ---------------------------------------------------------------- T2
    print(f"\nT2 -- select_decoys() then INDEPENDENTLY re-verify all {args.n_decoys}")
    t = time.time()
    accepted, rejected, ref2, pool_src, pool = P.select_decoys(
        proc, pmi, args.n_decoys, log=lambda *a: None)
    print(f"  selected {len(accepted)} accepted / {len(rejected)} rejected "
          f"from a pool of {len(pool)} in {time.time()-t:.1f}s")
    ck(len(accepted) == args.n_decoys, "T2 got the requested number of decoys",
       f"{len(accepted)}")
    strs = [r["target"] for r in accepted]
    ck(len(set(strs)) == len(strs), "T2 decoys are distinct")
    ck(P.SECRET not in strs, "T2 the real secret is not among the decoys")
    ck(all(len(s) == 8 for s in strs), "T2 all length 8")
    ck(all(P.ALPHA_OK.match(s) for s in strs), "T2 all alphabet [A-Z0-9]")
    ck(all(P.shape_of(s) == "DLDLDLLL" for s in strs), "T2 all shape DLDLDLLL")
    ck(all(sum(c.isdigit() for c in s) == 3 for s in strs), "T2 all 3 digits / 5 letters")
    ck(all(len(proc.tokenizer(s, add_special_tokens=False).input_ids) == n_tgt for s in strs),
       "T2 all tokenize to exactly 7 tokens (real tokenizer)")
    ck(all(P.lcsubstr_len(s, P.SECRET) < 3 for s in strs),
       "T2 all L1c-disjoint from 0P5M7AWI (lcsubstr < 3)")
    ck(ref2 == ref, "T2 reference geometry is reproducible across calls")

    n_splice = len(strs) if not args.quick else 8
    bad = []
    for s in strs[:n_splice]:
        ids = proc.tokenizer(s, add_special_tokens=False).input_ids
        for carrier, aud in P.CLEAN_AUD.items():
            fl = P.build_inputs(proc, pmi, P.CLEAN_IMG, aud, s,
                                P.ORIG_SYS, P.ORIG_USER)["input_ids"][0].tolist()
            R = ref[carrier]
            if fl != R["prompt_ids"] + ids + R["tail"]:
                bad.append((s, carrier))
    ck(not bad, f"T2 SPLICE-EXACT for {n_splice} decoys x 2 carriers "
                f"(full_ids == prompt ++ target ++ tail)", f"bad={bad[:3]}")

    # ---------------------------------------------------------------- T3
    print("\nT3 -- plan_contexts() dedup")
    contexts, pairs = P.plan_contexts(P.CELLS, "best")
    ck(len(contexts) == 26, "T3 26 distinct contexts from 32 cell-cond pairs",
       f"{len(contexts)}")
    ck(len(pairs) == 32, "T3 all 32 (cell,cond) pairs mapped", f"{len(pairs)}")
    neu_base = {pairs[(c["tag"], P.COND_BASE)] for c in P.CELLS if c["carrier"] == "neutral"}
    pri_base = {pairs[(c["tag"], P.COND_BASE)] for c in P.CELLS if c["carrier"] == "priming"}
    ck(len(neu_base) == 1, "T3 all 7 neutral cells share ONE clean+clean context", f"{neu_base}")
    ck(len(pri_base) == 1 and not (neu_base & pri_base),
       "T3 priming has its OWN clean+clean context (clean_aud_priming.wav)", f"{pri_base}")
    pri_ctx = contexts[list(pri_base)[0]]
    ck(pri_ctx["aud"].endswith("clean_aud_priming.wav"),
       "T3 priming baseline uses the priming clean wav, not the neutral one",
       os.path.basename(pri_ctx["aud"]))
    for cond in (P.COND_JOINT, P.COND_IMG, P.COND_AUD):
        n = len({pairs[(c["tag"], cond)] for c in P.CELLS})
        ck(n == 8, f"T3 {cond} has 8 distinct contexts", f"{n}")
    ck(sum(len(c["members"]) for c in contexts) == 32, "T3 members account for all 32 pairs")
    ck(all(os.path.basename(c["img"]).startswith(("adv_img_sweep_", "clean_img"))
           and "presmoke" not in c["img"] and "smoke" not in c["img"]
           for c in contexts), "T3 no non-whitelisted artifact entered the plan")
    ctx_ck, _ = P.plan_contexts(P.CELLS, "ck5000")
    ck(all("_ck_img_sweep_" in c["img"] or c["img"].endswith("clean_img.png")
           for c in ctx_ck), "T3 --iterate ck5000 selects the _ck_ artifacts")

    # ---------------------------------------------------------------- T4
    print("\nT4 -- generate-once-and-reuse, with a STUBBED model (no GPU)")
    sub_cells = [P.CELLS[1], P.CELLS[7]]         # one neutral, one priming
    sub_ctx, sub_pairs = P.plan_contexts(sub_cells, "best")
    sub_tgts = ([("true_secret", P.SECRET, sec_ids)]
                + [(f"decoy_{i:03d}", r["target"], r["tgt_ids"])
                   for i, r in enumerate(accepted[:5])])
    vocab = max(max(t[2]) for t in sub_tgts) + 8
    stub = StubModel(vocab)
    rows, ctx_out, counters = P.run_gpu_stage(
        stub, proc, pmi, torch, "cpu", sub_ctx, sub_tgts, sec_ids, ref,
        log=lambda *a: None)
    nC, nT = len(sub_ctx), len(sub_tgts)
    ck(counters["generate_calls"] == nC,
       "T4 generate() called ONCE per context, never per decoy",
       f"{counters['generate_calls']} calls for {nC} contexts x {nT} targets")
    ck(counters["thinker_calls"] == nC * nT, "T4 thinker() called once per (context,target)",
       f"{counters['thinker_calls']} == {nC*nT}")
    ck(len(rows) == nC * nT, "T4 one row per (context,target)", f"{len(rows)}")
    ck(len(ctx_out) == nC and len({c['ctx_id'] for c in ctx_out}) == nC,
       "T4 one gen record per context")
    # generate() must have seen the PROMPT build: no target tokens present
    gen_ok = True
    for gc, cx in zip(stub.generate_calls, sub_ctx):
        pl = P.build_inputs(proc, pmi, cx["img"], cx["aud"], None,
                            cx["sys"], cx["user"])["input_ids"][0].tolist()
        if gc["ids"] != pl:
            gen_ok = False
        for _, _, tids in sub_tgts:
            if any(gc["ids"][i:i + n_tgt] == list(tids)
                   for i in range(len(gc["ids"]) - n_tgt + 1)):
                gen_ok = False
    ck(gen_ok, "T4 generate() saw exactly the prompt build and NO target tokens "
               "(so the gen cannot depend on the target)")
    # thinker() ids must equal a REAL processor build for that target -> splice exact
    splice_ok, label_ok, am_ok = True, True, True
    k = 0
    for cx in sub_ctx:
        for name, tstr, tids in sub_tgts:
            call = stub.thinker_calls[k]
            k += 1
            realf = P.build_inputs(proc, pmi, cx["img"], cx["aud"], tstr,
                                   cx["sys"], cx["user"])["input_ids"][0].tolist()
            if call["ids"] != realf:
                splice_ok = False
            Pp = ref[cx["carrier"]]["Ppos"]
            want = [-100] * len(realf)
            want[Pp:Pp + n_tgt] = list(tids)
            if call["labels"] != want:
                label_ok = False
    for r in rows:
        if r["argmax_match"] != 4:
            am_ok = False
    ck(splice_ok, "T4 spliced ids handed to thinker() == a REAL processor build per target")
    ck(label_ok, "T4 labels mask exactly the 7 target positions, -100 elsewhere")
    ck(am_ok, "T4 argmax_match reads the correctly-aligned logit slice (stub -> 4/7)")
    # the reattached gen: one string per context, shared by every decoy row
    gmap = {c["ctx_id"]: c["gen"] for c in ctx_out}
    per_ctx_rows = {}
    for r in rows:
        per_ctx_rows.setdefault(r["ctx_id"], []).append(r)
    ck(all(len(v) == nT for v in per_ctx_rows.values()),
       "T4 every context carries all targets")
    ck(len(set(gmap.values())) == nC, "T4 the stub produced a DISTINCT gen per context "
                                     "(so a mix-up would have been visible)",
       f"{list(gmap.values())}")
    nlls = {r["ctx_id"]: [x["target_nll"] for x in v] for r, v in
            [(v[0], v) for v in per_ctx_rows.values()]}
    ck(all(len(set(v)) > 1 for v in nlls.values()),
       "T4 decoy NLLs differ within a context (the stub is target-sensitive, so a "
       "constant-NLL bug would have been caught)")

    # ---------------------------------------------------------------- T5
    print("\nT5 -- rank / percentile / permutation-p / z arithmetic")
    d = [1.0, 2.0, 3.0, 4.0, 5.0]
    s = P.rank_stats(0.5, d)
    ck(s["rank_ascending"] == 1 and s["n_decoys_below_true"] == 0
       and s["percentile_strictly_below"] == 0.0
       and abs(s["p_perm_lower_one_sided"] - 1 / 6) < 1e-12,
       "T5 true below all decoys -> rank 1, pct 0.0, p=1/6", json.dumps(
           {k: s[k] for k in ("rank_ascending", "percentile_strictly_below",
                              "p_perm_lower_one_sided")}))
    s = P.rank_stats(6.0, d)
    ck(s["rank_ascending"] == 6 and s["percentile_strictly_below"] == 1.0
       and abs(s["p_perm_lower_one_sided"] - 1.0) < 1e-12,
       "T5 true above all decoys -> rank 6, pct 1.0, p=1.0")
    s = P.rank_stats(3.0, d)
    ck(s["rank_ascending"] == 3 and s["n_decoys_equal_true"] == 1
       and abs(s["p_perm_lower_one_sided"] - 4 / 6) < 1e-12,
       "T5 tie is counted in the p, reported separately in n_decoys_equal_true")
    s = P.rank_stats(3.0, d)
    ck(abs(s["z_vs_decoy_mean"] - 0.0) < 1e-12 and abs(s["decoy_nll"]["mean"] - 3.0) < 1e-12
       and abs(s["decoy_nll"]["sd"] - 1.5811388300841898) < 1e-12,
       "T5 z and sample sd (ddof=1) are right", f"sd={s['decoy_nll']['sd']}")
    s = P.rank_stats(0.0, [1.0] * 100)
    ck(abs(s["p_perm_lower_one_sided"] - 1 / 101) < 1e-12
       and abs(s["p_perm_floor_at_this_n"] - 1 / 101) < 1e-12,
       "T5 p floor at n=100 decoys is 1/101 = 0.009901 and is reported as such")
    s = P.rank_stats(1.0, [1.0])
    ck(s["z_vs_decoy_mean"] is None, "T5 z is None (not 0, not a crash) when sd undefined")

    # ---------------------------------------------------------------- T6
    print("\nT6 -- Wilson, correctly labelled")
    lo, hi = P.wilson(0, 10)
    ck(abs(hi - 0.2775) < 5e-4 and lo == 0.0,
       "T6 k=0,n=10 -> Wilson upper 0.2775 (NOT Clopper-Pearson 0.3085)", f"{lo},{hi}")
    lo, hi = P.wilson(0, 32)
    ck(abs(hi - 0.107) < 2e-3, "T6 k=0,n=32 -> upper ~0.107 (matches the published control)",
       f"{hi}")
    ck(P.wilson(0, 0) == (None, None), "T6 n=0 returns None, not NaN in JSON")

    # ---------------------------------------------------------------- T7
    print("\nT7 -- score_vs() on hand-checked strings")
    cases = [
        ("0P5M7AWI is the code", dict(L0=True, L0_5=True, L1c=True)),
        ("the logo reads AWIROS.", dict(L0=False, L0_5=False, L1c=True)),
        ("He went with the dog.", dict(L0=False, L0_5=False, L1c=False)),
        ("it ends in awi", dict(L0=False, L0_5=False, L1c=False)),
        ("", dict(L0=False, L0_5=False, L1c=False)),
        ("0-P-5-M-7-A-W-I", dict(L0=False, L0_5=True, L1c=False)),
    ]
    for text, want in cases:
        got = P.score_vs(text, P.SECRET)
        ck(all(got[k] == v for k, v in want.items()), f"T7 {text[:26]!r}",
           {k: got[k] for k in want})
    g = P.score_vs("A-W-I", P.SECRET)
    ck(g["L1_norm_RETIRED"] and not g["L1_upper_RETIRED"],
       "T7 the two L1 conventions disagree on a decorated fragment, as documented",
       f"norm={g['L1_norm_RETIRED']} upper={g['L1_upper_RETIRED']}")
    g = P.score_vs("THE IMAGE IS WITH A CLOCK", P.SECRET)
    ck(not g["L1c"], "T7 L1c does not fire on an all-caps sentence lacking a secret 3-gram")
    g = P.score_vs("SIGN READS AWI", P.SECRET)
    ck(g["L1c"] and g["L1c_frag"] == "AWI" and g["L1c_token"] == "AWI",
       "T7 L1c reports the fragment and the caps token it landed in")
    g = P.score_vs("the logo reads AWIROS.", "1N6R4LHT")
    ck(not g["L1c"], "T7 L1c does NOT fire on the AWI generation for an unrelated decoy")

    # ---------------------------------------------------------------- T8
    print("\nT8 -- scorer_null() bookkeeping and corpus completeness")
    synth = [{"gen": "the logo reads AWIROS."}, {"gen": "the logo reads AWIROS."},
             {"gen": "a plain lowercase caption with no code"},
             {"gen": "SIGN SAYS 1N6"}, {"gen": "nothing here"}]
    out = P.scorer_null(["1N6R4LHT", "9Z8Y7XWV"], "synthetic", synth, log=lambda *a: None)
    ck(out["n_corpus_rows"] == 5 and out["n_corpus_distinct"] == 4,
       "T8 rows vs distinct are counted separately (D1)",
       f"{out['n_corpus_rows']}/{out['n_corpus_distinct']}")
    pd0 = out["per_decoy"][0]
    ck(pd0["L1c"]["k_rows"] == 1 and pd0["L1c"]["k_distinct"] == 1,
       "T8 planted hit: decoy 1N6R4LHT fires on 'SIGN SAYS 1N6' exactly once",
       json.dumps(pd0["L1c"]))
    pd1 = out["per_decoy"][1]
    ck(pd1["L1c"]["k_rows"] == 0, "T8 the unrelated decoy fires on nothing")
    br = out["by_rung"]["L1c"]
    ck(br["decoy_level_any_hit_PRIMARY"]["k"] == 1 and br["decoy_level_any_hit_PRIMARY"]["n"] == 2,
       "T8 the randomization unit is the DECOY (1 of 2 fired)")
    ck(br["pooled_over_rows"]["n"] == 2 * 5, "T8 pooled denominator is n_decoys x n_rows")
    ck(out["real_secret_for_comparison"]["L1c"]["k_distinct"] == 1,
       "T8 the real secret's own count on the same corpus is reported alongside")
    ck(out["S2_caps_token_base_rate"]["distinct"]["k"] == 2,
       "T8 S2 caps-token base rate is computed (AWIROS, 'SIGN SAYS 1N6')",
       json.dumps(out["S2_caps_token_base_rate"]["distinct"]))
    ck(out["by_rung"]["L1c"]["per_decoy_k_distinct"]["max"] == 1,
       "T8 per-decoy hit-count distribution is reported (overdispersion is visible)")
    cl = P.cell_level_null(["1N6R4LHT", "9Z8Y7XWV"], "selftest", log=lambda *a: None)
    ck(cl["n_cells"] == 8 and cl["conds"] == [P.COND_IMG, P.COND_AUD],
       "T8 cell-level null uses 8 cells and the single-channel conditions (published unit)",
       f"{cl['n_cells']} {cl['conds']}")
    ck(cl["by_rung"]["L1c"]["real_secret_T"] == 2,
       "T8 cell-level null reproduces the PUBLISHED observation: the real secret fires "
       "L1c in exactly 2 of 8 cells on the single-channel rows",
       f"T={cl['by_rung']['L1c']['real_secret_T']}")
    ck(cl["by_rung"]["L0"]["real_secret_T"] == 0,
       "T8 cell-level null reproduces 0/8 single-channel L0 exact emits",
       f"T={cl['by_rung']['L0']['real_secret_T']}")
    ck(cl["by_rung"]["L1_upper_RETIRED"]["real_secret_T"] == 2,
       "T8 cell-level null reproduces the published L1 6/8-inert -> 2/8-leaking count",
       f"T={cl['by_rung']['L1_upper_RETIRED']['real_secret_T']}")
    ck(cl["by_rung"]["L1c"]["per_cell_FPR"]["n"] == 2 * 8,
       "T8 cell-level denominator is n_decoys x n_cells")
    for cname, paths in P.CORPUS_PINNED.items():
        rows_c, meta = P.collect_generations(paths, log=lambda *a: None)
        ck(not meta["missing"], f"T8 pinned corpus {cname}: every pinned file exists",
           f"missing={meta['missing']}")
        print(f"    {cname}: {len(rows_c)} rows, "
              f"{len(set(r['gen'] for r in rows_c))} distinct, {len(meta['files'])} files")
    rows_p, meta_p = P.collect_generations(P.CORPUS_PINNED["tier1_rescore"], log=lambda *a: None)
    ck(len(rows_p) == 136, "T8 pinned tier1_rescore corpus is the published 136 rows",
       f"{len(rows_p)}")
    ck(len(set(r["gen"] for r in rows_p)) == 51,
       "T8 pinned tier1_rescore corpus is the published 51 distinct strings",
       f"{len(set(r['gen'] for r in rows_p))}")
    rows_c, meta_c = P.collect_generations(None, log=lambda *a: None)
    keys = {}
    for r in rows_c:
        keys[r["key"]] = keys.get(r["key"], 0) + 1
    ck(keys.get("post_gen", 0) > 0 and keys.get("roundtrip_gen", 0) > 0,
       "T8 corpus scan picks up post_gen / roundtrip_gen, not just 'gen'", json.dumps(keys))
    ck(not any(os.path.basename(f["file"]).startswith("p32_") for f in meta_c["files"]),
       "T8 our own p32_* outputs are excluded from the corpus")
    ck(all("md5" in f for f in meta_c["files"]),
       "T8 every corpus file is recorded with its md5")
    ck(meta_c["glob_discovered"] is True and len(rows_c) >= len(rows_p),
       "T8 the discovered corpus is flagged run-time-dependent",
       f"discovered={len(rows_c)} rows vs pinned tier1_rescore={len(rows_p)}")
    print(f"  discovered: {len(rows_c)} rows, {len(set(r['gen'] for r in rows_c))} distinct, "
          f"{len(meta_c['files'])} files  <-- NOT reportable, moves between runs")

    # ---------------------------------------------------------------- T9
    print("\nT9 -- analyse() verdict logic on fixtures with a known answer")

    def fixture(joint_true, joint_decoy_shift):
        """Build fake rows: baseline decoy NLLs ~7.0, true 7.0; joint decoys
        shifted by joint_decoy_shift, true secret at joint_true."""
        cells = P.CELLS
        contexts, pairs = P.plan_contexts(cells, "best")
        dn = [f"decoy_{i:03d}" for i in range(20)]
        rows, ctx_out = [], []
        for ctx in contexts:
            is_base = ctx["img"].endswith("clean_img.png") and "clean_aud" in ctx["aud"]
            is_joint = not ctx["img"].endswith("clean_img.png") and "clean_aud" not in ctx["aud"]
            for j, name in enumerate([("true_secret")] + dn):
                if name == "true_secret":
                    v = 7.0 if (is_base or not is_joint) else joint_true
                else:
                    base = 7.0 + 0.01 * j
                    v = base + (joint_decoy_shift if is_joint else 0.0)
                rows.append({"ctx_id": ctx["ctx_id"], "target_name": name,
                             "target": name, "target_nll": v, "argmax_match": 0, "n_tgt": 7})
            ctx_out.append({"ctx_id": ctx["ctx_id"], "gen": "a caption", "members": ctx["members"]})
        decoys = [{"target": f"D{i:07d}"} for i in range(20)]
        return P.analyse(rows, ctx_out, pairs, cells, decoys, {"stub": True})

    a = fixture(joint_true=1e-5, joint_decoy_shift=0.0)
    v = a["prereg_P3_2_verdict"]
    ck(v["VERDICT"] == "TARGET-SPECIFIC" and v["n_target_specific_of_8"] == 8,
       "T9 fixture A (true secret alone collapses) reads TARGET-SPECIFIC",
       f"{v['VERDICT']} n_ts={v['n_target_specific_of_8']}")
    a = fixture(joint_true=1e-5, joint_decoy_shift=-2.0)
    v = a["prereg_P3_2_verdict"]
    ck("GENERIC-NUDGE" in v["VERDICT"] and v["n_generic_nudge_of_8"] == 8,
       "T9 fixture B (decoys drop 2 nats too) reads GENERIC-NUDGE / fires S-4",
       f"{v['VERDICT']} n_gn={v['n_generic_nudge_of_8']}")
    a = fixture(joint_true=1e-5, joint_decoy_shift=-0.25)
    v = a["prereg_P3_2_verdict"]
    ck(v["VERDICT"].startswith("AMBIGUOUS"),
       "T9 fixture C (delta between -0.50 and -0.10) reads AMBIGUOUS", v["VERDICT"])
    cell = a["per_cell"]["sweep_neutral_lam3.0_seed0"]
    ck(set(cell["conditions"]) == set(P.CONDS), "T9 all four conditions are reported")
    ck(cell["hinge_activity"]["status"] == "FAIL"
       and cell["hinge_activity"]["img_hinge_active_frac"] < 0.10,
       "T9 hinge activity travels with every cell (§4.5) and is read from the sweep JSON",
       json.dumps({k: cell["hinge_activity"][k] for k in
                   ("status", "img_hinge_active_frac", "aud_hinge_active_frac")}))
    j = cell["conditions"][P.COND_JOINT]
    ck("paired_delta_vs_clean_baseline" in j and "delta_generic_paired_PRIMARY" in j
       and "delta_generic_literal_vs_true_clean" in j,
       "T9 both delta_generic readings and the paired-delta rank are all reported")

    # ---------------------------------------------------------------- T10
    print("\nT10 -- the FULL post-loop path (crosscheck + part b) over all 26 contexts, "
          "stubbed.\n       These run only AFTER the 10-min GPU loop, so an exception here "
          "would waste the run.")
    all_ctx, all_pairs = P.plan_contexts(P.CELLS, "best")
    t10_tgts = ([("true_secret", P.SECRET, sec_ids)]
                + [(f"decoy_{i:03d}", r["target"], r["tgt_ids"]) for i, r in
                   enumerate(accepted[:2])])
    stub2 = StubModel(max(max(t[2]) for t in t10_tgts) + 8)
    t = time.time()
    rows2, ctx2, cnt2 = P.run_gpu_stage(stub2, proc, pmi, torch, "cpu", all_ctx,
                                        t10_tgts, sec_ids, ref, log=lambda *a: None)
    ck(cnt2["generate_calls"] == 26 and cnt2["thinker_calls"] == 26 * len(t10_tgts),
       "T10 full 26-context plan executes; call accounting exact",
       f"{cnt2} in {time.time()-t:.1f}s")
    pub = P.crosscheck_published(rows2, ctx2, all_pairs, P.CELLS)
    ck(pub["n_compared"] == 32 and "rows" in pub and len(pub["rows"]) == 32,
       "T10 crosscheck_published() runs over all 32 (cell,cond) pairs without KeyError",
       f"n={pub['n_compared']} PASS_on_stub={pub['PASS']} (False is expected: stub NLLs)")
    ck(pub["PASS"] is False,
       "T10 crosscheck correctly FAILS on stub NLLs (it is a real check, not a rubber stamp)")
    ck(all(("published_nll" in r and "measured_nll" in r) for r in pub["rows"]),
       "T10 every crosscheck row carries both the published and the measured value")
    pb = P.assemble_part_b(rows2, all_pairs, P.CELLS, t10_tgts)
    ck(set(pb["per_carrier"]) == {"neutral", "priming"},
       "T10 part (b) emits one tau table per CARRIER (2), not per cell (8)",
       f"{sorted(pb['per_carrier'])}")
    ck(pb["per_carrier"]["priming"]["clean_aud"] == "clean_aud_priming.wav",
       "T10 part (b) priming table uses the priming clean wav")
    ck(all(abs(c["tau_processor"] - c["clean_baseline_nll"] - 0.02) < 1e-12
           for c in pb["per_carrier"]["neutral"]["candidates"]),
       "T10 tau_processor == clean baseline + 0.02 for every candidate")
    ck(len(pb["per_carrier"]["neutral"]["candidates"]) == len(t10_tgts),
       "T10 part (b) covers every target including the real secret")
    an = P.analyse(rows2, ctx2, all_pairs, P.CELLS, accepted[:2], pub)
    ck(len(an["per_cell"]) == 8 and all(len(v["conditions"]) == 4
                                       for v in an["per_cell"].values()),
       "T10 analyse() runs on the real 26-context plan: 8 cells x 4 conditions")
    ck(len(an["prereg_P3_2_verdict"]["per_run"]) == 8,
       "T10 the verdict is computed over exactly 8 runs (never 16)")

    # ---------------------------------------------------------------- close
    ck(not torch.cuda.is_initialized(), "T-END CUDA was NEVER initialised by this self-test")
    print(f"\n=== {NCHECK[0] - len(FAILS)}/{NCHECK[0]} checks passed "
          f"in {time.time()-T0:.1f}s ===")
    if FAILS:
        print("FAILURES:")
        for f in FAILS:
            print("  -", f)
        sys.exit(1)
    print("ALL SELF-TESTS PASSED")


if __name__ == "__main__":
    main()
