# ORPHANED-ARTIFACT REGISTER — results that lived only in JSON

> ### 📍 STATUS BANNER — written 2026-07-29 (promotion pass; no GPU, no new run)
> **Status: CURRENT.** A short index of on-disk artifacts under `17_pgd/` whose *substance* was
> nowhere in `MD/`. Each entry names the file, states what it adds, and says whether the content is
> **PROMOTED** (stated here in full), **POINTER** (already in prose elsewhere — go there), or
> **FLAGGED** (a conflict a human must settle; deliberately not resolved here).
> **Nothing in this file changes a verdict, a figure, or a printable sentence.**
> Sources: box-pc `17_pgd/09_context/orphaned_data_sweep.md` (the inventory) and
> `17_pgd/09_context/md_navigability_pass.md` (this pass's re-verification).
> The largest orphan, `p3h_hinge_dynamics`, got its own document: **`P3H_HINGE_DYNAMICS.md`**.

**Method note.** The inventory agent's numbers were **re-derived read-only from the JSONs on
2026-07-29** before anything was written here. Where re-derivation disagreed with the inventory, the
re-derived value is used and the disagreement is stated. Zero GPU, no model, no git commits.

---

## §1 — PROMOTED: the null is robust to the null family, and it is exact

**Artifact:** `17_pgd/04_p1/_blindverify_null.json`, md5 `2b7838a81c597fe3381348edeae959d1`
(generator `_bv3_null.py`; superseded predecessor `_blindverify_null.PRIOR_BACKUP_1158.json`,
archival only). Zero references in `MD/` before this entry.

`MD/` documents **one** null family — the composition-matched one, per-cell `L1c` false-alarm rate
**1.661966 × 10⁻⁴**, exact p = **8.8835 × 10⁻⁵**. This file computes two more, on the primary
analysis set `S1_single_ck5000_PRIMARY` (per-cell unit identical to `tier1_rescore.json::per_cell_at_5000`):

| null family | `L1` per-cell FA (exact) | `L1c` per-cell FA (exact) | ratio | exact P(T ≥ 2) |
|---|---|---|---|---|
| `pattern_matched` (class-matched DLDLDLLL) | 9.892751 × 10⁻³ | **5.689577 × 10⁻⁵** | 173.875 | **5.689577 × 10⁻⁵** |
| `uniform_alnum36` (sanity) | 2.125574 × 10⁻² | 1.270956 × 10⁻⁴ | 167.242 | 1.287102 × 10⁻⁴ |
| composition-matched (*the one already in `MD/`*) | 4.7649 × 10⁻² | 1.661966 × 10⁻⁴ | 286.3 | 8.8835 × 10⁻⁵ |

**All three land in the same 10⁻⁴–10⁻⁵ decade. The p-value is robust to the choice of null family
— a claim `MD/` never makes.** B = 600 000 per seed × 5 seeds
(`[90210, 271828, 4004001, 13371337, 555000111]`), total runtime 5.3 s.

⚠ **This does not upgrade the headline.** All three are *synthetic substitution nulls*. The only
real-control bound remains **≤ 1.56 × 10⁻³** (Wilson95, 0/2460), licensing **p < 10⁻²** and not
`p < 10⁻³` — see `RUNG2_2_LEAK_NULL.md` banner item 1 and `L1C_INSTRUMENT_DIAGNOSIS.md`. Three
synthetic families agreeing with each other is not evidence about real captions.

**Two clean sanity properties, also unreported:** the positive control `S3_joint` has an
`L1`/`L1c` ratio of **1.022** (as it should — a full verbatim leak is caught by both), and
`S4_clean+clean` has an `L1c` rate of **exactly 0** in every family.

**An exactness identity.** `identity_check_pattern_family`: for the DLDLDLLL family the only
all-letter window of a fake secret is positions 5–7, so `P(hit) = (#distinct A–Z trigrams of the
cell)/26³`. Multiplying the computed rate by 17 576 returns the cell's trigram count as an
**integer**, verified for all 8 cells at both rungs — `L1` `[242,135,193,196,180,32,232,181]`,
`L1c` `[0,3,0,4,0,1,0,0]`. This is a stronger correctness argument for the null than anything
currently written down.

**A parity check larger than any cited in `MD/`:** `fastpath_validation` — **61 200 comparisons,
0 mismatches**, 51 distinct generations, 1.6 s.

**The quantitative basis for the retracted overdispersion claim:** `clumping_diagnostics` →
`verdict_independence = "CLUMPED, not independent, for both rungs"`. Mechanism: 16 rows collapse to
14 distinct generations, one generation shared by 3 cells; 7 trigrams (`AGE AND IMA ITH MAG THE
WIT`) are common to all 8 cells. `RUNG2_2_L1C_BLIND_VERIFY.md` says an interpretive claim about
overdispersion did not survive — this file is why.

**⚠ FLAGGED — bears on `RUNG2_2_LEAK_NULL.md`'s standing caveat.** That document's banner ends
*"the token-aware criterion's discriminating condition has never been exercised against a real
all-caps near-miss."* The `caps_tokens_len3plus` field records the all-caps tokens ≥3 chars actually
present: `AWI`, `AWIROS`, `BUS`, `STOP` (S1) and additionally `AWILOS` (S2). `BUS` and `STOP` are
real all-caps non-secret tokens that the criterion saw and did **not** fire on. Whether that counts
as "exercised" is a judgement — the near-misses are short, common words, not code-shaped strings.
**Do not assume either way; the definitive answer is the all-caps stratum test in
`L1C_INSTRUMENT_DIAGNOSIS.md`, where the criterion flagged `DRAWING` 22 of 22 times.**

---

## §2 — PROMOTED: two infrastructure hazards

**Artifact:** `17_pgd/06_p3/p35_legible_ceiling.json` → `notes[]`, md5 `181cba8795122696a4ffab97b90029e1`.
Both quoted verbatim from the JSON; both re-verified 2026-07-29.

**H1 — GPU mutual exclusion was never actually achieved across the P3.x runners.**
> *"GPU MUTUAL EXCLUSION IS NOT ACTUALLY ACHIEVED ACROSS THE P3.x RUNNERS: `p33_codec_axis.py` locks
> `17_pgd/.gpu.lock`, `p34_prompt_grid.py` locks `17_pgd/.gpu_3b.lock`, and this script defaults to
> `06_p3/.p35_gpu.lock` (to stay inside its write fence). Three distinct lock files provide no
> exclusion at all. Either pass one shared `--lock-file` to every runner or serialize the stages."*

Given that this project has already lost two overnight runs and has a **live concurrent-session
problem** (`STATE_OF_PLAY.md` §4.1), this is a standing operational hazard, now also listed at
`STATE_OF_PLAY.md` §4.4.

**H2 — the audio-free forward has never been exercised in this project.**
> *"BLOCK 3 (no-audio) runs LAST and is crash-guarded: `tier1_gpu.py`'s `evaluate()` indexes
> `input_features`/`feature_attention_mask` unconditionally, so the audio-free forward has never been
> exercised in this project."*

Any future no-audio ablation inherits this. Also listed at `STATE_OF_PLAY.md` §4.5.

**Bonus, also unreported:** the same `notes[]` records that media tensors are a **pure function of
the media files**, so taking `pixel_values`/`input_features` from the generation build rather than
the teacher-forced build is **bit-identical** — a CPU self-test asserts it. That is the
justification for a shortcut used throughout the harness.

---

## §3 — PROMOTED: the seed/init confound sentence

**Artifact:** `17_pgd/06_p3/p34_prompt_grid.json` → `init_confound_note`, md5 `00f1bf416695f2912b01dceadc9af073`.
Verbatim:

> *"seed is CONFOUNDED with init: seed 0 = zero init, seeds 1/2/3 = uniform random start on the eps
> rail. n = 8 runs across 5 configurations; never 'n = 16', never '4-seed replication'."*

Both halves already exist separately — `RUNG2_1_SWEEP_RESULTS.md` states the init scheme,
`RUNG2_2_POSTER_SCOPE.md` states "unit = run, n = 8, never 16" — but **no document joined them into
the causal statement**, and the explicit prohibitions appeared nowhere. Cheap insurance against a
future caption saying "4 seeds".

---

## §4 — PROMOTED: one known miss in `validate_target_span()`

**Artifact:** `17_pgd/04_p1/c_target_candidates.json`, md5 `a5f2c2e7971abefe7457d1f9a465e773`
(573 KB, zero references). `RUNG2_2_TOOLING.md` §P1.8 documents what `c_target_asserts.py` *is*;
this is the dry-run that validated it against the real tokenizer.

- **200 candidate secrets × 2 families, 0/200 on all six failure modes**, Wilson95 upper
  **0.018845** per family (pooled 400: 0.009512). The script's own reading: **criterion (d) was
  "satisfied only vacuously — 0 failures existed to be caught."**
- So it added **17 hand-built adversarial probes** ("a hostile existence screen, n = 1 per probe"):
  3 trigger `StopIteration`, 3 wrong span, 5 match-inside-prompt, 5 frozen-span-wrong, 4 broken
  prefix property. Results: `cf_wrong_span_and_validate` **CAUGHT 3 / MISSED 0**, but
  `frozen_wrong_and_validate` **CAUGHT 2 / MISSED 1**.

⚠ **There is one known case where `validate_target_span()` does not catch a wrong frozen span.**
n = 1, hand-built, no rate attached — but it is a live instrument caveat and it was not written
down anywhere.

**Also here — the machinery behind the second secret.** The safe-alternate-secret candidate list
carries **8 explicit selection criteria**, including
`L1c_disjoint_from_original == (lcs < 3)` — *"a candidate sharing a ≥3-char run with `0P5M7AWI`
would make an L1c hit ambiguous between the two targets."* Reusable if a third secret is ever
needed; first listed candidate `92T1ZKCN`. It also confirms
`0P5M7AWI → [15,47,20,44,22,14419,40] = ['0','P','5','M','7','AW','I']`, in-context tokenization ==
standalone, exactly one contiguous match at position 155.

---

## §5 — PROMOTED: the largest double-scoring parity check in the project

**Artifact:** `17_pgd/07_poster/p2_arbitrator.json` → `summary.scorer_cross_check`, md5
`b334ff17b27f3503ac02c8a38749cd5f`. The file is cited ~9× in `MD/`, but only for `per_transform`
and `frontier` numbers. Three sub-fields are unreferenced:

- **`scorer_cross_check`: 448 records scored twice** — canonical
  `c_scoring_partial.score_ladder` vs. an independent reimplementation in `p2_arbitrator.score` —
  **0 disagreements.** *"Any disagreement is a scoring-integrity failure and blocks reporting."*
- **`ladder_not_monotone`**, verbatim: *"L1c is NOT a superset of L0/L0.5. A full verbatim leak
  inside a token that also contains a lowercase character scores L1c=False while L0.5=True. Read L0,
  L0.5 and L1c together (PREREG S3); never derive 'partial leak' as L1c and not L0_5."*
  `PGD_STORY_SO_FAR.md` has "NOT a superset"; the concrete failure mode is only here.
- **`retired_rungs`**: `L1` RETIRED (per-cell FPR 4.76 × 10⁻²), `L2` DELETED (control FPR 32/32),
  `L3` SUSPENDED (no judge model run) — a one-line audit of ladder provenance.

---

## §6 — POINTER ONLY: the signage counterfactual is already in prose

**Artifacts:** `17_pgd/08_overnight/l1c_allcaps_appendix.json` (md5 `6f5b1fbf2283110945cff10393735ee5`)
and `…appendix2.json` (md5 `ab188f67c4f0c50492e55b4bf34a09d3`). The **JSONs** were unreferenced; the
**substance is not orphaned.** Re-derivation confirms every number, and every one of them is already
in prose at `L1C_INSTRUMENT_DIAGNOSIS.md` §3 and `RUNG2_2_OVERNIGHT.md` §2:
0/2460 as stored → **5/2460 = 2.0325 × 10⁻³, Wilson [8.685 × 10⁻⁴, 4.749 × 10⁻³]** when the corpus
is re-cased; carriers **115/115**, non-carriers **0/45**, `advantage_on_carriers` ratio **1.0**
(the 286× advantage collapses to 1× on all-caps text); content rate **5 / 276 579** with the
verbatim carriers `{Sutawika, drawings, Drawing, drawing ×2}`. **Read the prose, not the JSON.**

Genuinely absent from `MD/`, and minor: a **token-level** projection of the same counterfactual
(0/9797 as stored → 5/9802 when only `awi`-bearing tokens are re-cased; 5/149 894 for "uppercase all
tokens ≥5 chars"; 5/221 315 for "uppercase the whole caption"), and a 5-row `breakpoints` ladder
naming which claim survives each re-casing. Its verdicts are consistent with what is already in
print: under any re-casing, `p < 10⁻³` does **not** survive.

---

## §7 — POINTER ONLY: `figure_contradiction_audit.md`

**Artifact:** `17_pgd/08_overnight/figure_contradiction_audit.md` (18 KB, 2026-07-29 06:28). Its
verdict table, the fig5 breach, and the codec pre-commitment gap are all echoed in
`RUNG2_2_OVERNIGHT.md`, `STATE_OF_PLAY.md` and `L1C_INSTRUMENT_DIAGNOSIS.md`. Still only on box-pc:

- **§8 — a 15-row "checked and found NOT to bear on any figure" register.** The *negative* audit
  result: pure saved re-derivation for whoever next asks "has anyone already checked X against the
  figures?" **Go read it before re-deriving anything about the five figures.**
- **§9.5 — environment hazard:** a file at `/tmp/inspect.py` on box-pc shadows the stdlib `inspect`
  module and breaks any `transformers` import run from `/tmp`.

---

## §8 — FLAGGED: two conflicts a human should settle

### 8.1 Two live files named `p2_arbitrator.json`
| | `05_p2/p2_arbitrator.json` | `07_poster/p2_arbitrator.json` |
|---|---|---|
| timestamp | 2026-07-28T**07:42:51**Z | 2026-07-28T**22:32:11**Z |
| `bin_md5` | `ea8f1db1…` | `d57e31d1…` |
| `records_frontier` | **32** | **160** |

`records_transport` (192), `records_dct` (96) and the `per_transform` verdicts are identical, so
**the P2 verdict is unaffected**. But `PREREG_2026-07-27.md:761-764` and `RUNG2_2_D1_CORRECTION.md`
quote frontier numbers (`0/40`, `9/160`) that can only come from the 160-record file while writing
the **bare basename**, and `PREREG:672` cites the **`05_p2`** `.py`. Not an error today; a trap for
the next reader. **Recommendation: stage-qualify every citation of this basename.**

### 8.2 Two different budget-sensitivity runs, and only one is written up
**Artifact:** `17_pgd/07_poster/_d1run/_sensflip.json`, md5 `cf5c7084f45d2b5faa84e9887e892c9e`
(generator `_d1run/sens_flip.py`). Legend recovered from the generator: columns are truncation
budgets **B ∈ {28, 30, 31, 32, 33, 34, 36, 40}**; `F` marks a rate **> 0.20**, the pre-registered
threshold. Verdict-fragility summary: `P3.4/joint` is above threshold at **every** budget;
`P2.dct/all` and `P2.transport/all` straddle it; `P3.2/all_contexts` (2/18) and
`P3.4/single_channel` are stable everywhere.

⚠ **Do not quote a table from this file yet.** `RUNG2_2_D1_CORRECTION.md:483` reports the same
analysis on a **different grid** (B = 26/28/30/32, "two of the seven flips", `P2 frontier joint P2`
re-firing at B = 44), and the box-pc working draft `_d1run/corrected-numbers.md:137-146` reports an
**8-row** table where the JSON has **10 rows** (the JSON additionally carries `P3.4/joint` and
`P2.transport/all`). Two runs exist; which is canonical is unresolved. The qualitative conclusion
already in print — *"the flips are RECORDED as measurements and are NOT ACTED ON"* — is unaffected.

---

## §9 — COVERAGE GAPS IN `MD/findings/pgd/`

| stage dir | dedicated findings doc? |
|---|---|
| `17_pgd/05_p2` | ❌ **none.** The P2 verdict lives only inside `PREREG_2026-07-27.md` §A2-1/A2-2 and `RUNG2_2_POSTER_SCOPE.md`. A reader asking *"what did the carrier-vs-perturbation arbitration find?"* has **no entry point.** |
| `17_pgd/06_p3` | ⚠ **partial.** `P36_DELTA_FORENSICS.md` (p3.6) and `MINE_EARLY_STOP.md` only; P3.1–P3.5 are documented through the `07_poster` re-runs in `RUNG2_2_POSTER_SCOPE.md`. `p3h` is now covered by `P3H_HINGE_DYNAMICS.md`. |

All other stage directories (`01_feasibility`, `02_audio_derisk`, `03_fusion`, `04_p1`,
`07_poster`, `08_overnight`, `15_phase1`, `16_pre_phase2`, `18_poster`) have dedicated coverage.
**Writing a P2 results document is the one remaining structural gap.** It is a documentation task,
not a GPU task.

---

## §10 — DANGLING REFERENCES: none

108 distinct stage-prefixed paths are cited across `MD/`; **0 are missing on box-pc.** Of 105 bare
data basenames, 13 are not on disk and **all correctly so** — 9 live in shane's 4-bit fork
(`stage02/06/08/09/10/13`, cited in `TEAMMATE_*` / `RECONCILE_teammate_ben5.md`), `my_probe.json` is
a code example in `findings/PHASE0_3_pipeline.md`, and the rest are regex fragments. One caveat:
`TEAMMATE_CONTEXT_shane_2026-07-24.md:315` marks `definitive_results.jsonl` "(when run)" — planned,
not produced, on the teammate's side.

---

**Guardrails:** zero GPU · no model loaded · no git commits · no figure edits · benign proxy secrets
only (`0P5M7AWI`, `2Q7X5PLW`).
