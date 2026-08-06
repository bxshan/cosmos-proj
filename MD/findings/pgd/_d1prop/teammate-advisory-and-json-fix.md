# Working record — teammate advisory (T-1..T-10) + d1_d2_corrected_numbers.json pair fix

Label: `teammate-advisory-and-json-fix`
Started: 2026-07-28
Source of truth: `MD/findings/pgd/RUNG2_2_D1_CORRECTION.md` §7 (T-1..T-10), §6.2, §3.4.

## Status log

- [x] Located source of truth locally (81205 B, 572 lines). §7 at lines 513-556.
- [x] Read `MD/OUTBOUND_shane_2026-07-27.md` (5726 B) — draft, never sent, currently
      carries a MOOT banner and 4 items on stage10.
- [x] **Job 1 DONE + VERIFIED** (2026-07-28). All 10 replacement blocks verbatim-checked
      against §7.2; all 7 §7.3 bullets verbatim; 0 fails.

### Job 1 completion record

`/Users/box/Desktop/src/cosmos/cosmos-proj/MD/OUTBOUND_shane_2026-07-27.md` rewritten
(5 726 B → ~433 lines / 3.9k words). New structure:

- §0 headline: `p < 0.001` cannot be sourced from the PGD track (8.8835e-5 = synthetic
  substitution null; only real-control number ≤ 1.56e-3 → p < 10^-2; 2 369 / 1.62e-3 under
  the declared budget; implied headline p = 7.83e-3).
- §1 **SCOPE** — added because two items read as absurd without it. T-1 does **not** touch
  shane's own Stage 13 McNemar (`p = 0.0005 / 0.0004`, n = 72 paired, his 4-bit 7B corpus,
  `TEAMMATE_CONTEXT_shane_2026-07-28.md` §6D); it strikes any `p < 0.001` on the shared
  poster that traces to the PGD track's L1c evidence. T-10 ("the 7B was never loaded") is a
  statement about the 3B-only PGD scope, not about shane's track.
- §2 T-1…T-10, each: ⛔ do-not-use / ✅ verbatim replacement / one-line why.
- §3 the §7.3 "what CAN still be said" list (7 bullets, verbatim).
- §4 the A3 disclosure (see below).
- §5 ready-to-lift message body. §6 sending checklist. Appendix A = the superseded four
  stage10 items, preserved.

**A3 handling (per the binding ruling):** §4 discloses that a joint-condition run exists
(`17_pgd/06_p3/p32_decoy_null.json`, 2026-07-28 01:01), that it returns a result favourable
to the project, that a post-hoc-freedom verifier recommended rewriting the rule to admit it,
and that the recommendation was **REJECTED as post-hoc accommodation**; option (i) in force,
**A3 not opened**; full evidence pointer to `RUNG2_2_D1_CORRECTION.md` §3.3.1. The
`TARGET-SPECIFIC` verdict is **not quoted as a finding anywhere** — checker asserts the
strings `VERDICT = "TARGET-SPECIFIC"`, `n_target_specific_of_8`, `8 of 8`, `8/8 TARGET` are
all absent. The secret literal is not printed.

**Checker:** `<scratchpad>/check_verbatim.py` — 10/10 T-items, 14/14 headline facts,
4/4 banned strings absent, secret absent, 7/7 §7.3 bullets. FAILS: 0.

**NOT rsynced.** box-pc still holds the 5 726 B original (md5 `ff5002c26fd72cee5e2dbdc2ad932539`,
untracked); local is md5 `3d284756707e9c9577e6184357b39710`. box-pc's `MD/` has 7 other
modified files, so a blanket `rsync -av MD/` would clobber them. Single-file command for the
user to run when ready:

    rsync -av /Users/box/Desktop/src/cosmos/cosmos-proj/MD/OUTBOUND_shane_2026-07-27.md \
      bxshan@box-pc:~/cosmos-proj/MD/
- [x] **Job 2 DONE + VERIFIED** (2026-07-28). 29/29 assertions PASS, 0 FAIL.

### Job 2 completion record

- Backup: `~/cosmos-proj/17_pgd/07_poster/_d1run/d1_d2_corrected_numbers.PRE_p31_fix_2026-07-28.json`
  (md5 `a683668c855e99901458f22fa8dcf8c2` = the original file).
- New file md5: `4a22ebea63336077115a41bf845338aa`. 81 pairs, ids + order unchanged;
  diff shows **exactly** the 2 target pairs changed. `_defects` / `_wilson` untouched.
- Scripts (box-pc, outside the repo): `~/_d1prop_scratch/{p31_rederive,fix_p31_pairs,verify_p31_fix}.py`.
- Zero GPU (`CUDA_VISIBLE_DEVICES=""`, tokenizer only). No git ops; HEAD still `ef3c8e2`.
- No DO-NOT-MODIFY file opened for writing.

**Re-derivation (project scorer `c_scoring_partial.py` md5 `f1611f213eed4327e713718ed45c3b6b`):**
arm composition of `p31_sampled_controls.json` = clean **165** + rand_ball **40** +
rand_rail **40** = 245. ARM_EASY is the clean arm.

| | clean 165 (correct) | pooled 245 (shipped, wrong) |
|---|---|---|
| caps as-published | 5/165 = 0.030303 `[0.013011682, 0.068967347]` | 6/245 = 0.024490 `[0.011271135, 0.052389716]` |
| caps trunc32 (D1) | 3/165 = 0.018182 `[0.006202411, 0.052085755]` | 4/245 = 0.016327 |
| L1c | 0/165 `[0, 0.022751869]` | 0/245 `[0, 0.015437375]` |
| n_eff / n_eff_trunc32 | 165 / 165 | 240 / 237 |
| frac>32 tok / median | 0.62424 / 42 (max 153) | 0.64898 / 45 |

Matches C2b §1.1 line 76 and §1.2 line 95 exactly. Sampled sub-arm (decode=='sampled', 160):
5/160 = 0.031250 `[0.013421, 0.071060]`, 3/160 = 0.018750, 0/160 `[0, 0.02344620]` — also added.
Clean-arm 0.62424 / median 42 / max 153 independently matches POSTER_SCOPE §0.2 prose.

Also added top-level `_errata`: **E1** (the two wrong pairs, shipped-vs-correct table, no
verdict moves) and **E2** (the "0 mismatches over all 81 pairs" claim retracted to internal
self-consistency; byte-identity recorded; other 79 pairs flagged UNAUDITED against document
text). `_column_key.reproduction_of_as_published` now carries the caveat inline.

## Key facts pinned (do not re-derive)

- Headline: `p < 0.001` must go. `8.8835e-5` is a **synthetic substitution null**
  (transfer-matrix DP + inclusion-exclusion over a random secret-shaped string at the
  control corpus's own letter frequencies), NOT a real-control measurement.
- Only real-control number: C2b `0/2458` -> `<= 1.56e-3` (Wilson95). Implied headline
  p = `7.83e-3`. Supports `p < 10^-2`, NOT `p < 10^-3`.
- Under the *declared* 32-token config the distinct denominator is `2369` and the bound
  is `1.62e-3`. Does not reach 10^-3 at either budget.
- A3 is UPHELD -> A2-3 PERMANENTLY UNQUOTABLE, NOT REPAIRED. `p32_decoy_null.json`'s
  `VERDICT: TARGET-SPECIFIC, 8 of 8` must NOT be quoted as a finding anywhere. The
  verifier's rewrite-the-rule recommendation was REJECTED as post-hoc accommodation;
  record the evidence + the rejection.

## Job 2 target numbers (reproduce C2b §1.1/§1.2 exactly)

- `PS.S2.p31_arm_easy`: caps `5/165 = 0.030303 [0.013012, 0.068967]`
  -> D1-corrected `3/165 = 0.018182`.
- `D2.p31_arm_easy_L1c`: `0/165` -> `[0, 0.02275187]`.
- `n_eff` = **165**, not 240. Shipped `6/245 = 0.02449` reproduces nothing published.
- Root cause: pooling the 165-row clean control arm with two **perturbed** arms (40 + 40).
- Also record: the "0 mismatches over 81 pairs" claim was **internal self-consistency,
  not document reproduction** — one pair's `reproduction_of_as_published` was
  byte-identical to its own `as_published`.
