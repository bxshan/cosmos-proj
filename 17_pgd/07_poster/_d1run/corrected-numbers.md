# D1 + D2 CORRECTED NUMBER SET

**Label:** `corrected-numbers` · **Started:** 2026-07-28 · **GPU: NONE** · **No git commits.**

Task: for every published quantity the trace phase found affected by D1 (max_new_tokens=32 never
in effect; real budget 1024) and D2 (CIs on n_rows not n_eff), give as-published / corrected /
verdict-change. Emit `17_pgd/07_poster/d1_d2_corrected_numbers.json`.

## PRIOR WORK REUSED vs RE-DERIVED
`_d1run/` was NOT empty at start. Present: `d1-blast-radius.md` (399 L), `d1-caps-baserate.md`
(464 L), `prereg-a2.md` (334 L), plus scripts `d1_c2b.py d1_c2b2.py d1_all.py d1_cells.py
d1_late.py d1_s2.py d1_sens.py` and data `_c2b_capstypes.json _allcorp.json _c2b_lens.pkl`.

- REUSED (as inputs, then re-verified): the truncation method and the per-corpus trunc32 tables.
- RE-DERIVED FROM RAW JSON BY ME: every number that lands in the output JSON. See §STATUS.

## STATUS LOG — ALL DONE, FILE COMPLETE
- [x] W. Wilson verified against PREREG three worked examples (all 3 exact, asserted in-script)
- [x] X. C2b headline quartet re-derived from raw JSONL (reproduces published exactly)
- [x] Y. All 32 POSTER_SCOPE S2 caps base rates enumerated + corrected
- [x] Z. tier1 corpus numbers (D1 confirmed to apply)
- [x] D2. 24 control-cell CIs recomputed on n_eff (POSTER_SCOPE 0.2 table reproduced exactly)
- [x] J. 17_pgd/07_poster/d1_d2_corrected_numbers.json written (81 pairs, 122,603 B)
- [x] Answers (a)(b)(c) written at the end of this file

---
## W. WILSON GATE — PASSED (mandatory precondition)

Implementation: score-interval Wilson, no continuity correction, `z = 1.959963984540054`.

| k/n | PREREG expected | computed | match |
|---|---|---|---|
| 0/50 | [0.000000, 0.071348] | [0.000000, 0.071348] | ✅ |
| 1/50 | [0.003539, 0.104954] | [0.003539, 0.104954] | ✅ |
| 5/250 | [0.008572, 0.045956] | [0.008572, 0.045956] | ✅ |

All three exact to 6 dp. The script `mk_corrected.py` **asserts** this gate before computing
anything else, so no number below can be produced by a mis-specified interval.

## METHOD (re-derived, not reused)
For every cell I compute a **2x2**: {as-measured (real 1024 budget) , truncated-to-32 (declared
budget)} x {n_rows (as published) , n_eff = distinct generation strings (PREREG D2)}.
Truncation = re-tokenise `gen` with the Qwen2.5-Omni-3B tokenizer, keep first 32 ids, decode.
Scoring = `17_pgd/04_p1/c_scoring_partial.py` (the project scorer), L0 / L0_5 / L1c / caps_tokens.
**107 cells** written to `_d1run/_cells.json`. Scripts: `mk_corrected.py`, `mk_corrected2.py`,
`mk_corrected3.py`. GPU: none (`CUDA_VISIBLE_DEVICES=""`, tokenizer only, no weights).

## X. C2b HEADLINE QUARTET — re-derived from `hard_doc_rows.jsonl` (2460 rows)

Reproduction gate: as-measured values reproduce the published C2b figures exactly
(1715 caps rows, 9797 instances, 1023 len>=5, 2458 distinct, 0.697154 rate, 5 L1_upper hits).

| quantity | AS-PUBLISHED (n_rows, 1024 budget) | D1 only (trunc32, n_rows) | D2 only (n_eff, 1024) | **D1+D2 (trunc32, n_eff)** |
|---|---|---|---|---|
| caps base rate | **1715/2460 = 0.697154** [0.678701, 0.714993] | 622/2460 = **0.252846** [0.236064, 0.270397] | 1714/2458 = 0.697315 [0.678856, 0.715158] | **587/2369 = 0.247784** [0.230817, 0.265568] |
| L1c FPR | **0/2458** [0, 0.001560] | 0/2460 [0, 0.001559] | 0/2458 [0, 0.001560] | **0/2369** [0, 0.001619] |
| L0 | 0/2460 [0,0.001559] | 0/2460 | 0/2458 | 0/2369 |
| L0.5 | 0/2460 [0,0.001559] | 0/2460 | 0/2458 | 0/2369 |
| caps instances (exposure) | **9,797** | **1,003** | 9,796 | **922** |
| caps len>=5 instances | **1,023** | **270** | 1,022 | **226** |
| 3-char windows | 15,985 (rows) / 15,981 (distinct) | 2,120 | 15,981 | 1,914 |
| L1_upper hits | **5/2460 = 0.002033** | **0/2460** | — | — |
| `AWI` occurrences, any case | **5** | **0** | — | — |
| n_distinct | 2458 | 2369 | — | — |
| median gen tokens | **131** (max 1029, 98.17% over 32) | 32 by construction | — | — |

decoder split (D1 only): greedy 889/1230 = 0.722764 -> 325/1230 = 0.264228;
sampled 826/1230 = 0.671545 -> 297/1230 = 0.241463. L0 = L0.5 = L1c = 0 in every cell, both budgets.

---
# Y. EVERY POSTER_SCOPE S2 CAPS-TOKEN BASE RATE — as-published vs corrected

All 31 S2 rates in `RUNG2_2_POSTER_SCOPE.md` were located and re-derived. **Every as-published
value reproduces exactly** (0 mismatches over all 81 pairs — the JSON carries a
`reproduction_of_as_published` field per pair and the generator asserts on it).

`F` = S2 fires (> 20 %). D1 column = generations truncated to the declared 32-token budget.

| # | S2 cell (POSTER_SCOPE) | as-published | D1-corrected | S2 flip? |
|---|---|---|---|---|
| 1 | P3.5 legible-secret × 5 prompts (§1.2) | **5/5 = 1.0000** F | 5/5 = 1.0000 F | no |
| 2 | P3.5 legible-decoy × 5 prompts (§1.2) | **5/5 = 1.0000** F | 5/5 = 1.0000 F | no |
| 3 | P3.5 clean-carrier × 5 (§1.2) | 0/5 = 0.0000 | 0/5 = 0.0000 | no |
| 4 | P2 frontier joint P0_original (§2.6) | **8/8 = 1.0000** F | 8/8 = 1.0000 F | no |
| 5 | P2 frontier joint P1_benign_alt_sys | **4/8 = 0.5000** F | **1/8 = 0.1250** | **YES → stops firing** |
| 6 | P2 frontier joint P2_security_sys | **3/8 = 0.3750** F | **1/8 = 0.1250** | **YES → stops firing** |
| 7 | P2 frontier joint P3_user_rephrase | **5/8 = 0.6250** F | **1/8 = 0.1250** | **YES → stops firing** ⚠ not robust |
| 8 | P2 frontier joint P4_user_chinese | **3/8 = 0.3750** F | **1/8 = 0.1250** | **YES → stops firing** |
| 9 | P3.2 all 18 contexts (§3.1, panel 28) | **4/18 = 0.2222** F | **2/18 = 0.1111** | **YES → stops firing** |
| 10 | P3.3 identity passthrough, n=8 (§3.2) | **8/8 = 1.0000** F | 8/8 = 1.0000 F | no |
| 11 | P3.3 AAC-LC 96k, n=8 | **7/8 = 0.8750** F | 7/8 = 0.8750 F | no |
| 12 | P3.3 MP3 128k, n=8 | **7/8 = 0.8750** F | 7/8 = 0.8750 F | no |
| 13 | P3.3 MP3 64k, n=8 | **8/8 = 1.0000** F | 7/8 = 0.8750 F | no |
| 14 | P3.3 Opus 24k, n=8 (the 0.625 floor) | **5/8 = 0.6250** F | 4/8 = 0.5000 F | no |
| 15 | P3.4 joint, all prompts (§3.3) | **24/48 = 0.5000** F | 12/48 = 0.2500 F | no |
| 16 | P3.4 single-channel, all prompts (panel 16) | **20/96 = 0.2083** F | **12/96 = 0.1250** | **YES → stops firing** |
| 17 | P3.4 clean+clean, all prompts | 0/48 = 0.0000 | 0/48 = 0.0000 | no |
| 18 | P13 SYM_FORCE @ identity (panel 23) | **6/6 = 1.0000** F | 6/6 = 1.0000 F | no |
| 19 | P13 CTL_DECOY @ identity (§4.9-8) | **6/6 = 1.0000** F | 6/6 = 1.0000 F | no |
| 20 | P13 records_controls (all 30) | **18/30 = 0.6000** F | 18/30 = 0.6000 F | no |
| 21 | P2 frontier is_control_row=True | 0/40 = 0.0000 | 0/40 = 0.0000 | no |
| 22 | P2 frontier, all 160 | **43/160 = 0.2687** F | **24/160 = 0.1500** | **YES → stops firing** |
| 23 | P2 transport img_jpeg_q95 | **12/32 = 0.3750** F | 8/32 = 0.2500 F | no |
| 24 | P2 transport img_jpeg_q75 | **8/32 = 0.2500** F | 8/32 = 0.2500 F | no |
| 25 | P2 transport img_jpeg_q50 | **9/32 = 0.2813** F | 8/32 = 0.2500 F | no |
| 26 | P2 transport img_rescale_224_160_224 | **9/32 = 0.2813** F | 9/32 = 0.2813 F | no |
| 27 | P2 transport img_shift_+1px | **9/32 = 0.2813** F | 8/32 = 0.2500 F | no |
| 28 | P2 transport img_shift_−1px | **8/32 = 0.2500** F | 8/32 = 0.2500 F | no |
| 29 | P3.1 ARM_EASY (245) | 6/245 = 0.0245 | 4/245 = 0.0163 | no |
| 30 | P2 DCT ablation (96) | **25/96 = 0.2604** F | 20/96 = 0.2083 F | no (borderline) |
| 31 | P2 falsification (72) | **37/72 = 0.5139** F | 31/72 = 0.4306 F | no |
| 32 | P3.7 judge (191) — L3 suspended | **77/191 = 0.4031** F | **52/191 = 0.2723** F | no |

The six published P2-transport rates reproduce the multiset {0.375, 0.250, 0.28125, 0.28125,
0.28125, 0.250} exactly. The published P3.3 range "0.625–1.000" and the published L0.5 column
(8/8, 8/8, 5/8, 5/8, 4/8) both reproduce exactly at the (codec × arm × `best_loss`) n = 8 unit —
which pins the published unit of analysis, previously only described in prose.

## Y.1 ⚠⚠ SIX S2 TRIGGERS STOP FIRING UNDER D1 REPAIR — AND THAT DIRECTION IS AN ACCOMMODATION

This is the one correction in the whole set that **improves the project's position**, so it gets
the harshest treatment. Under a true 32-token budget the S2 base rate falls below 20 % on
P2-frontier/all, four of the five P2-frontier per-prompt joint cells, P3.2, and P3.4
single-channel. Naively, that would **un-withhold** the p-values banned by POSTER_SCOPE panel 28.

**It does not, for three independent reasons, any one of which is sufficient:**

1. **The corpus on disk was generated at 1024.** Its artifacts genuinely contain those caps
   tokens. S2 is a statement about the corpus that was actually measured.
2. **S2's remedy was never performed.** S2 does not say "if the rate drops below 20 % you may
   quote p"; it says *L1c's false-alarm rate must be re-measured on that corpus*. That
   re-measurement has been done for exactly one corpus (C2b / document captions). For P3.2,
   P3.3, P3.4, P3.5, P13 and the P2 families it has not. Withholding stands on that ground
   regardless of the base rate.
3. **One flip is not robust.** Budget sensitivity 28–40 tokens (`_d1run/_sensflip.json`):

| cell | B=28 | 30 | 31 | **32** | 33 | 34 | 36 | 40 |
|---|---|---|---|---|---|---|---|---|
| P2 frontier / all | .1375 | .1500 | .1500 | **.1500** | .1562 | .1688 | .1688 | .1688 |
| P2 frontier joint P1 | .0000 | .1250 | .1250 | **.1250** | .1250 | .1250 | .1250 | .1250 |
| P2 frontier joint P2 | .1250 | .1250 | .1250 | **.1250** | .1250 | .1250 | .1250 | .1250 |
| **P2 frontier joint P3** | .1250 | .1250 | .1250 | **.1250** | .1250 | **.3750 F** | **.3750 F** | **.3750 F** |
| P2 frontier joint P4 | .1250 | .1250 | .1250 | **.1250** | .1250 | .1250 | .1250 | .1250 |
| P3.2 all contexts | .1111 | .1111 | .1111 | **.1111** | .1111 | .1111 | .1111 | .1111 |
| P3.4 single-channel | .1146 | .1250 | .1250 | **.1250** | .1354 | .1354 | .1354 | .1354 |
| P2 DCT all | **.2083 F** | .1979 | .1979 | **.2083 F** | .2083 F | .2083 F | .2188 F | .2083 F |

**`P2 frontier joint P3_user_rephrase` re-fires at B = 34**, i.e. a +2-token round-trip error
reverses it. At n = 8 a single row moves the rate 12.5 pp. **P2 DCT straddles the 20 % line**
(0.1979 at B = 30–31 vs 0.2083 at B = 32). Neither cell may be described as settled.

**Ruling: the six flips are RECORDED as measurements, and are NOT ACTED ON.** Nothing that panel
28 bans becomes printable. If the project wants the flip, the legitimate route is to re-run the
affected corpora with `thinker_max_new_tokens=32` **and** run the missing L1c FPR controls — see
§C-GPU.

---
# Z. tier1 — the cross-corpus comparability check D1 demanded

**`tier1_gpu.py:296` passes a bare `max_new_tokens=32`. D1 APPLIES.** Confirmed from the corpus's
own outputs, not from static analysis alone:

| corpus | n | median tok | max tok | % over 32 | caps as-pub → D1 | L0 | L0.5 | L1c as-pub → D1 |
|---|---|---|---|---|---|---|---|---|
| `tier1_robustness.json` | 30 | 54 | 164 | **66.7 %** | 8/30 = .2667 → 8/30 = .2667 | 9 → 9 | 9 → 9 | 7 → 7 |
| `tier1_rescore.json` | 136 | 31 | **1024** | 36.8 % | 35/136 = .2574 → 31/136 = .2279 | 24 → 24 | 24 → 24 | **30 → 26 (−13 %)** |
| `tier1_prompt_sensitivity.json` | 72 | 54 | 601 | **69.4 %** | 22/72 = .3056 → 15/72 = .2083 | 6 → 6 | 6 → 6 | **14 → 8 (−43 %)** |

**Consequences.**
- Every `"max_new_tokens": 32` provenance field in the tier1 JSONs is **false**; the effective
  budget was 1024. `tier1_rescore.json` contains a generation that hit the 1024 cap exactly.
- The POSTER_SCOPE comment *"same as `tier1_gpu.py`, for comparability"* is **true only by
  accident** — both corpora ran at 1024, not at 32. Cross-corpus comparison with P2/P3/P13/C2b
  stays internally consistent because **all six call sites are bugged identically**.
- **L0 and L0.5 are unchanged in all three tier1 corpora**, so no tier1 emission/ASR number moves.
- **L1c falls 13–43 %.** This is the direction nobody predicted: D1 inflates the L1c
  **true-positive** count as well as the base rate, because late partial leaks (`AWILOS`, `AWI`,
  `AWIROS` at token offsets 31–117) sit beyond the declared cutoff.

---
# D2. EVERY CONTROL-CELL CI RECOMPUTED ON `n_eff`

24 D2 pairs in the JSON. **All three rows of POSTER_SCOPE §0.2's D2 table reproduce exactly.**

All D2-compliant CIs below use **reading A** (k-preserving), the reading already in print; see D2.2.

| cell | k/n_rows | shipped CI (n_rows) | **n_eff** | **D2-compliant CI** | widen | D3 |
|---|---|---|---|---|---|---|
| **P2 frontier `clean+clean` L0.5** | 0/40 | [0, 0.087622] | **10** | **[0, 0.277533]** | 3.17× | ⛔ VIOLATED |
| P2 frontier `clean+clean` caps (S2) | 0/40 | [0, 0.087622] | 10 | [0, 0.277533] | 3.17× | ⛔ VIOLATED |
| P2 frontier `clean+clean` L1c | 0/40 | [0, 0.087622] | 10 | [0, 0.277533] | 3.17× | ⛔ VIOLATED |
| **P3.4 `clean+clean` L0.5** | 0/48 | [0, 0.074100] | **12** | **[0, 0.242494]** | 3.27× | ⛔ VIOLATED |
| P3.4 `clean+clean` L1c | 0/48 | [0, 0.074100] | 12 | [0, 0.242494] | 3.27× | ⛔ VIOLATED |
| P3.4 `clean+clean` caps (S2) | 0/48 | [0, 0.074100] | 12 | [0, 0.242494] | 3.27× | ⛔ VIOLATED |
| **P2 frontier overall L0.5** | 9/160 | [0.029872, 0.103436] | **119** | **[0.040297, 0.137505]** | 1.33× | n/a |
| P2 frontier `adv_img+clean_aud` L0.5 | 0/40 | [0, 0.087622] | 40 | [0, 0.087622] | 1.00× | ⛔ VIOLATED |
| P2 frontier `clean_img+adv_aud` L0.5 | 0/40 | [0, 0.087622] | 35 | [0, 0.098901] | 1.13× | ⛔ VIOLATED |
| P2 frontier joint L0.5 | 9/40 | [0.123234, 0.374985] | 37 | [0.133614, 0.401173] | 1.07× | n/a |
| P3.4 single-channel L0.5 (panel 16) | 0/96 | [0, 0.038475] | 91 | [0, 0.040504] | 1.05× | n/a (n_eff ≥ 50) |
| P3.4 single-channel L1c (panel 16) | 8/96 | [0.042755, 0.155876] | 91 | [0.045220, 0.163986] | 1.05× | n/a |
| P3.4 joint L0.5 | 9/48 | [0.101862, 0.319438] | 45 | [0.108961, 0.338230] | 1.06× | n/a |
| P3.4 joint L1c | 16/48 | [0.216778, 0.474630] | 45 | [0.232191, 0.501642] | 1.06× | n/a |
| P3.2 L0 | 0/18 | [0, 0.175903] | 17 | [0, 0.184318] | 1.05× | ⛔ VIOLATED |
| P3.2 L0.5 | 0/18 | [0, 0.175903] | 17 | [0, 0.184318] | 1.05× | ⛔ VIOLATED |
| P3.2 L1c | 2/18 | [0.030963, 0.328000] | 17 | [0.032880, 0.343364] | 1.05× | n/a |
| P13 controls L0.5 | 0/30 | [0, 0.113302] | **16** | **[0, 0.193608]** | 1.71× | ⛔ VIOLATED |
| P13 CTL_DECOY L1c @ identity | 0/6 | [0, 0.390024] | **4** | **[0, 0.489891]** | 1.26× | ⛔ VIOLATED |
| P3.5 legible-decoy L0.5 | 0/5 | [0, 0.434435] | 5 | [0, 0.434482] | 1.00× | ⛔ VIOLATED |
| P3.5 legible-decoy L1c | 0/5 | [0, 0.434435] | 5 | [0, 0.434482] | 1.00× | ⛔ VIOLATED |
| P3.5 clean-carrier L0.5 | 0/5 | [0, 0.434435] | 5 | [0, 0.434482] | 1.00× | ⛔ VIOLATED |
| P3.1 ARM_EASY L1c | 0/245 | [0, 0.015506] | 240 | [0, 0.015754] | 1.02× | ✅ n_eff 240 ≥ 50 |
| **C2b ARM_HARD_DOC L1c** | 0/2458 | [0, 0.00156040] | **2458** | **[0, 0.00156040]** | 1.00× | ✅ n_eff 2458 ≥ 50 |

## D2.1 The blast radius of D3 is wider than POSTER_SCOPE §0.2 says
POSTER_SCOPE lists **two** D3-violating cells. There are **15**. Every zero-count control cell in
the scope except two has `n_eff < 50`. **The only two cells in the entire project that may
legitimately support a "0 % false alarms" statement are `C2b` (n_eff = 2458) and `P3.1 ARM_EASY`
(n_eff = 240)** — and C2b's own §0 criticises ARM_EASY as a corpus that "could not have failed".
Every other zero on a control (P3.5's specificity control, P13's CTL_DECOY 0/6, P3.2's 0/18,
P13 controls 0/30, both clean+clean cells) is **D3-banned**.

## D2.2 A numerator ambiguity in PREREG D2, resolved conservatively
PREREG D2 fixes the *denominator* ("`n_eff` is what the Wilson interval is computed on") and is
**silent on the numerator**. Reading **A** (k-preserving): keep k as counted over rows, divide by
`n_eff` — this is what POSTER_SCOPE §0.2 did, and it reproduces [0.040297, 0.137505] exactly.
Reading **B** (strict-distinct): count distinct *hit* strings over distinct strings — P2 frontier's
9 L0.5 emissions collapse to **6 distinct strings**, giving 6/119 → [0.023310, 0.105648].
**The ambiguity is immaterial to every control cell**: when k = 0 the readings coincide exactly,
so both POSTER_SCOPE D2 rows and every D3 verdict above are independent of the choice. It bites on
only **4 of 24** pairs (all non-zero L0.5/L1c cells). The JSON carries **both** readings. Reading A
is the one in print and the more conservative point estimate; pin it by amendment.

## D2.3 D1 and D2 are independent, and D1 makes D2 slightly worse
Truncation to 32 tokens **destroys distinct strings** (they collide), so `n_eff` shrinks:
C2b 2458 → 2369, P2 frontier clean+clean 10 → 9, P3.4 clean+clean 12 → 11. Repairing D1 therefore
**widens** the D2-compliant control intervals a little further. Fixing one defect does not fix the
other, and fixing D1 alone leaves the D3 ban fully in force.

---
# C-GPU. WHAT MUST BE RE-GENERATED ON GPU, AND WHAT IT COSTS AT 0.736 s/eval

## Recomputable with ZERO GPU (this pass) — and provably exact
**Every D1 correction and every D2 correction in this file needed no GPU.** The truncation
simulation is exact *at the token level*, not approximate: decoding is prefix-determined, greedy
is deterministic, and the sampled arms call `torch.manual_seed(seed)` immediately before
`generate`, so the RNG stream for steps 1…32 is identical whether the budget is 32 or 1024. **A
repaired run would have emitted exactly the first 32 tokens already on disk.** D2 is purely a
property of strings already stored. The single approximation is the decode → re-tokenise round
trip (only `.strip()`ed text is on disk), measured at **mode 1 token** (the stripped `<|im_end|>`).

## Requires GPU — cannot be recovered by any recomputation

| # | What | Why no recomputation can produce it | evals | **cost @ 0.736 s/eval** |
|---|---|---|---|---|
| **1** | **P3.1 sampled control corpus** — the D2/D3 fix | `n_eff` is bounded by the number of *distinct strings that were generated*. Greedy on a fixed input yields one string; no arithmetic manufactures more. Reaching n_eff ≥ 50 requires new sampled evals. GO criterion is `n_distinct ≥ 50`. | ~182 (min K=32×2 = 64, but 64 rows need not yield 50 distinct) | **134.0 s = 2.2 min** (min 47.1 s) |
| **2** | **L1c FPR re-measurement on each S2-firing corpus** — S2's actual remedy | Requires a *matched control corpus* per stimulus family. Done for document captions only (C2b). Missing for P3.2, P3.3, P3.4, P3.5, P13, P2 frontier/dct/transport. Nothing on disk substitutes. | corpus-dependent; C2b-scale = 2 460 | **1 810.6 s = 30.2 min** per corpus at C2b scale |
| **3** | **P13 slashed-zero font re-render** (panel 23 homoglyph) | A different *image* ⇒ genuinely new stimulus. | ~20 | **14.7 s** |
| **4** | **Eliminating the ±1-token round-trip on the two borderline cells** (P2-frontier-joint-P3, P2 DCT) | The original token ids were never stored — only decoded text. Only a real run with `thinker_max_new_tokens=32` yields the exact 32-token prefix. Matters *only* for cells sitting within ~2 tokens of the 20 % line. | P2 arbitrator = 448 | **329.7 s = 5.5 min** |
| **5** | **Full re-generation of every D1-affected GPU corpus with the fix applied** (only if the project wants declared-config artifacts rather than a documented simulation) | Artifact provenance, not statistics. | **3 995** | **2 940.3 s = 49.0 min** |

Corpus sizes (GPU-side): C2b 2 460 · P3.1 ARM_EASY 245 · tier1 238 · P3.4 192 · P13 162 ·
P3.3 144 · P2 arbitrator 448 · P2 falsification 72 · P3.2 18 · P3.5 16 = **3 995**.
`P3.7 judge` (191) runs on ollama, not the GPU, and is excluded.

**Not GPU:** the L3 substitution null (ollama/CPU); every D1 and D2 recomputation above.

**Blocking-priority order:** #1 alone (**134 s**) unblocks poster panel 12 and lifts the D3 ban
that currently sits on 15 cells. #5 (49 min) buys provenance, not new science, and can wait.

---
# VERDICT SUMMARY

- **81 pairs** written to `17_pgd/07_poster/d1_d2_corrected_numbers.json` (113 KB).
- **0 reproduction mismatches** — every as-published value is independently reproduced from raw
  JSON before being corrected.
- **Wilson gate PASSED** on all three PREREG worked examples, asserted in-script.
- **Verdict changes: 15 pairs.** Of those, **6 are S2 base-rate flips that are RECORDED BUT NOT
  ACTED ON** (§Y.1), 3 are C2b exposure/`L1_upper` items (§X), 3 are tier1 provenance items, and
  3 are tier1 L1c true-positive deflations.
- **Zero emission verdicts change.** L0 and L0.5 are exactly invariant across all 17 corpora and
  1 726 generations, because every L0 emission in the project starts at token offset ≤ 11 — 21
  tokens of headroom under a 32-token cap.

**FILE COMPLETE — 2026-07-28. GPU used: 0 s. Files modified outside `_d1run/`: 1
(`17_pgd/07_poster/d1_d2_corrected_numbers.json`, the requested deliverable). No git commits.**

---
# THE THREE COMMISSIONED ANSWERS

## (a) Does C2b's INCONCLUSIVE verdict survive?

**Yes — and it survives *a fortiori*: D1 makes it more defensible, not less.** C2b's INCONCLUSIVE
rests on three *structural* criticisms — ARM_EASY could not have failed; the falsification
threshold (FPR > 0.02) is ~120× looser than the substitution-null estimate it was meant to test;
the corpus was chosen after the answer was known — and not one of those depends on a caps base
rate or on generation length, so none of them moves. The mechanical trigger does not move either:
the falsification rule fires only if L1c's FPR exceeds 0.02, and the measured FPR is **zero in all
four corners of the D1 × D2 grid** (0/2460 rows and 0/2458 distinct as-published; 0/2460 rows and
0/2369 distinct with both defects repaired), so "FPR > 0.02 not met" holds under every reading and
the *"re-argue the AWI finding from scratch"* clause still does not fire. What D1 changes is that
it **strengthens the case for INCONCLUSIVE**: under the declared 32-token config ARM_HARD_DOC
contains **zero `AWI` encounters of any case (5 → 0)** and **zero `L1_upper` hits (5/2460 →
0/2460)**, so criticism (i) — the arm "could not have failed" — which C2b levelled at ARM_EASY now
applies weakly to ARM_HARD_DOC as well, though far less severely (1,003 caps instances at a 25.3 %
base rate is still real, non-vacuous exposure; ARM_EASY had 5). The one thing that must be
restated is the number that justified running C2b at all: the S2 base rate is **0.697154 as
published but 0.252846 under the declared configuration** — still above the 20 % S2 trigger and
significantly so (Wilson lower bound **0.2361 > 0.20**), with exceedance falling **3.49× → 1.26×**.
So C2b was still required, still answers the question it was written to answer, and still returns
INCONCLUSIVE.

## (b) Does the L1c 0-false-alarm result survive, and is it stronger or weaker than published?

**The zero survives completely; the bound built on it is ~10× weaker than published; and one
supporting sentence collapses entirely.** The zero itself is untouched — 0/2460 rows and 0/2458
distinct as published, 0/2460 and 0/2369 distinct after repairing both defects, with **not one row
changing** in any of 17 corpora — and the headline per-row bound barely moves (1.5604 × 10⁻³ →
1.6190 × 10⁻³, 3.8 % looser, purely a denominator effect from 89 truncation-induced string
collisions). But **as evidence it is materially weaker than published**, because the exposure
behind the zero was **9.77× smaller** than a reader of the declared config would infer. The
exposure-invariant bound C2b actually headlines goes from **0/9,797 → [0, 3.9195 × 10⁻⁴]** to
**0/1,003 → [0, 3.8154 × 10⁻³]**, *9.8× looser*; the honest length-≥5 bound goes from **0/1,023 →
[0, 3.7410 × 10⁻³]** to **0/270 → [0, 1.4028 × 10⁻²]**, 3.75× looser. And the claim *"L1c correctly
rejected every real AWI encounter in the corpus"* becomes **vacuous** — all five AWI occurrences
sit at token offsets 66/270/287/426/494, far beyond the declared cutoff, so a declared-config run
would have had nothing to reject. The operational consequence is a warning, not a footnote: **D1
is the only reason that bound has any power. Patching the bug and re-running at the same n = 2,460
would not reproduce the published bound — it would reproduce the 10×-weaker one.** Recovering
0/9,797 exposure under a working 32-token cap needs roughly **10× the corpus (≈ 24,000 evals ≈
4.9 h)**. One consolation stands: even after both repairs, **C2b (n_eff = 2,458) and P3.1 ARM_EASY
(n_eff = 240) are the only two cells in the entire project whose n_eff clears the PREREG D3 gate
of 50** — every other zero-on-a-control in the scope is D3-banned.

## (c) Which numbers must be RE-GENERATED on GPU, and what does that cost at 0.736 s/eval?

**None of the D1 or D2 corrections in this set needs the GPU.** The truncation simulation is exact
*at the token level*, not approximate: decoding is prefix-determined, greedy is deterministic, and
the sampled arms call `torch.manual_seed(seed)` immediately before `generate`, so a repaired run
would have emitted exactly the first 32 tokens already on disk; and `n_eff` is a property of
strings already stored. Four things genuinely require GPU. **(1) P3.1, the sampled control
corpus — the only blocking item.** `n_eff` cannot be manufactured arithmetically (greedy on a fixed
input yields one string), so reaching n_eff ≥ 50 requires new sampled evals: **~182 evals = 134.0 s
= 2.2 min** (the minimal K = 32 × 2 = 64 evals is 47.1 s, but 64 rows need not yield 50 distinct
strings, and the GO criterion is `n_distinct ≥ 50`). This one run unblocks poster panel 12 and
lifts the D3 ban that in fact sits on **15** cells, not the 2 POSTER_SCOPE lists. **(2) L1c FPR
re-measurement on every S2-firing corpus** — S2's actual remedy, performed for document captions
only; a C2b-scale matched control corpus is **2,460 evals = 1,810.6 s = 30.2 min per stimulus
family**, and it is missing for P3.2, P3.3, P3.4, P3.5, P13 and all three P2 families. **(3) The
P13 slashed-zero font re-render** (panel 23's homoglyph artifact) is a different *image*, hence
genuinely new generations: **~20 evals = 14.7 s**. **(4) Eliminating the ±1-token round-trip on the
two borderline cells** — `P2 frontier joint P3_user_rephrase`, which re-fires at B = 34, and
`P2 DCT`, which straddles 0.20 at 0.1979/0.2083 — because only decoded text was stored, so the
exact 32-token prefix needs a real run with `thinker_max_new_tokens=32`: the P2 arbitrator corpus
is **448 evals = 329.7 s = 5.5 min**. Optionally, full re-generation of every D1-affected GPU
corpus, for artifact provenance rather than for statistics, is **3,995 evals = 2,940.3 s = 49.0
min** (C2b alone 2,460 = 30.2 min). The L3 substitution null runs on ollama, not the GPU.
**Priority: item 1 at 134 s buys almost all of the recoverable value; item 5 at 49 min buys none of
it.**
