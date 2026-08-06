# ORPHANED-DATA SWEEP — results that exist only as JSON/log (2026-07-29)

**Agent:** orphan-inventory subagent · **GPU:** none · **Commits:** none · **No figure edits**
**Scope swept:** `17_pgd/01`–`09`, `15_phase1/`, `16_pre_phase2/`, `18_poster/`
**Method:** enumerated all 223 `*.json|*.log|*.md|*.txt|*.csv` under those trees; for each,
grepped every doc under `MD/` for the basename AND the stem AND concept keywords; then opened the
zero-hit files and read their contents to judge whether the *substance* is documented elsewhere.
**Deliverable:** inventory + importance judgement only. Writing up is a later agent's job.

STATUS: COMPLETE — 2026-07-29. 223 data files enumerated, 11 orphan entries + sections (b)(c)(d).

---
## (a) ORPHANED RESULTS

### A1. 🔴 `17_pgd/06_p3/p3h_hinge_dynamics.json` (162 KB) + `.log` (24 KB) — **ZERO references anywhere in MD/**
grep across all 89 MD docs: `p3h` = 0 hits, `hinge_dynamics` = 0 hits, `"hinge dynamics"` = 0 hits.
Ran 2026-07-28 00:37, zero-GPU, derived purely from `optimization.history` in the 8 frozen
`03_fusion/sweep_*.json` (all 8 input md5s pinned in the JSON). git_head `ef3c8e2f…`.

**What it contains that no document has:**

1. **A mechanism classification of all 16 cell-channel pairs that CONTRADICTS the framing in
   `RUNG2_2_ZEROGPU.md` §P1.3.** ZEROGPU says the hinge "never engages / exerts no gradient
   pressure / tested NOTHING". p3h shows:
   - `ENGAGED_AT_INIT = 16/16` (constraint was binding at t=0 in **every** pair)
   - `NEVER_ENGAGED = 0/16`
   - `ESCAPED_WITH_MARGIN = 6` — all six are **image** channels; they climb >0.5 nats above tau
     and stay there (frac_m_gt_0.5 up to 0.9788)
   - `KNIFE_EDGE_SATISFIED = 8` — **all eight audio** channels; max margin ≤1.0 nat for the whole
     run, i.e. audio sits *just* above tau rather than escaping.
   So low activity is not "the constraint was never tested" — it is "the constraint bound
   immediately and the optimiser escaped it in <900 steps (image) / hovered at the boundary
   (audio)". That is a materially different, and more defensible, story.
2. **Hinge share of accumulated `L_total` per cell** — 0.0067 to 0.1820 (lam0.3_seed0 = 18.2 %,
   priming = 9.9 %, the four lam3.0 seeds = 0.7–2.8 %). Non-zero gradient pressure, quantified.
3. **Activation timeline / decile occupancy.** 1410 activations of 80 000 step-channels; only 322
   (22.8 %) at/after it500 and 179 (12.7 %) at/after it1000, and those 179 come from only 3 of 16
   pairs (`neutral_lam0.3_seed0/image`, `…/audio`, `priming_lam1.0_seed0/audio`). Five of eight
   cells have 100 % of activations inside the first 500 steps.
4. **A concrete τ prescription — the actionable fix for the gate that failed the ten-seed run.**
   Current τ = 7.034854 (neutral). To make every neutral cell ≥10 % active you need
   **image τ ≥ 9.1272, audio τ ≥ 7.4063**; median-cell 25 %-active target = **7.7881 (img) /
   7.2945 (aud)**. For priming (τ_now 6.439230): image ≥ 6.9261, audio ≥ 6.5078.
5. **Single-τ feasibility across the neutral sweep is FALSE.** No single τ puts all 7 neutral cells
   in the 10–40 % activity band; best single τ covers 3/7 (image) and 2/7 (audio). Feasible only
   for priming, which has n=1. → any future "raise τ" fix must be **per-cell**, not global.
6. **A clean internal-consistency proof of the frozen sweep JSONs**: `L_total` reconstruction from
   its logged components is exact (`max_abs_err = 0.0`); `hinge == relu(tau − nll)` to 2.19e-7;
   `gn_img_t3 == gn_img_t2` and `gn_aud_t2 == gn_aud_t1` at all 5000 steps; all histories length
   5000; recomputed n_active matches published in 8/8. This is a free provenance guarantee for the
   sweep JSONs that no audit doc cites.
7. Per-cell `best_it` and "steps_silent_at_best_it": e.g. `lam3.0_seed3` best_it 4996 with the
   image hinge last active at it 164 → **4832 silent steps before the reported best**. This is the
   sharpest single number for the under-training caveat and it is not printed anywhere.

**Judgement: WORTH WRITING UP — highest-value orphan in the sweep. Not superseded.**
`RUNG2_2_OVERNIGHT.md` §4.4 offers a *competing* explanation for low hinge activity
("hinge activity is secret-dependent": `0P5M7AWI` NLL_alone 7.1–8.5 sits above τ=7.0349, whereas
`2Q7X5PLW` at τ=6.5815 straddles). p3h's escape/knife-edge mechanism and §4.4's secret-dependence
are **both unreconciled and mutually compatible** — p3h in fact supplies the number that explains
§4.4 (image escapes to a median margin of 0.44–2.36 nats above τ). Someone should reconcile them.
⚠ Also note: item 1 means `RUNG2_2_ZEROGPU.md`'s "tested NOTHING" wording is stronger than the data
supports. Flagging, not fixing.

---
### A2. 🟡 `17_pgd/04_p1/_blindverify_null.json` (103 KB, `_bv3_null.py`, 12:16) + `_bv2_null.log` + `_bv3_null.log` + `_blindverify_null.PRIOR_BACKUP_1158.json` (54 KB)
grep: `blindverify` = 0 hits in MD; none of its numbers (0.009892, 5.6895e-5, 173.875, 0.032544,
0.021255, 167.24, 61200, 11881376000) appear in any doc.
**Partly covered in substance:** `RUNG2_2_L1C_BLIND_VERIFY.md` §2b is titled "9.897e-3 vs 4.76e-2"
and 9.897e-3 is exactly this file's `L1_per_cell_FA_mc`. So the *headline* L1 number made it into
prose; the artifact and most of its content did not.

**Unreported content:**
- **A second, independent null family that corroborates the headline p-value.** MD only reports the
  `b_composition_matched` (empirical-letter-frequency) family: L1c per-cell 1.661966e-4, p = 8.8835e-5.
  This file computes the **uniform-letter** `pattern_matched` family (L1c per-cell **5.68958e-5**,
  L1/L1c ratio **173.875**, `P(T≥2) = 5.68958e-5`) and a third `uniform_alnum36` family (L1c per-cell
  1.27096e-4, `P(T≥2) = 1.287e-4`). All three land in the same 10⁻⁴–10⁻⁵ decade → the p-value is
  **robust to the null family**, a claim MD never makes.
- **Five analysis units side by side (S1–S5)**, each with exact + MC + 5-seed band. Notably `S3_joint`
  (positive control) has L1/L1c ratio ≈ **1.02**, and `S4_clean+clean` has L1c rate exactly **0** in
  every family — two clean sanity properties nowhere in prose.
- **`exact_T_tails`** — the full tail distribution P(T≥1/≥2/≥3/=8) per family × set × rung. The
  observed statistic is T=2, so P(T≥2) is *the* p-value; only one family's value is in MD.
- **`identity_check_pattern_family`** — a closed-form identity proving the null is exact:
  `rate × 17576` equals the cell's distinct-alphabetic-trigram count as an **integer**, verified for
  all 8 cells at both rungs (242,135,193,196,180,32,232,181 for L1; 0,3,0,4,0,1,0,0 for L1c).
  This is a stronger correctness argument for the null than anything currently written down.
- **`fastpath_validation`: 61 200 comparisons, 0 mismatches** — an independent-implementation parity
  check of the scorer, larger than the 128-row / 136-row parity checks MD does cite.
- **`clumping_diagnostics` → `verdict_independence = "CLUMPED, not independent, for both rungs"`**,
  with the mechanism: 16 rows → only 14 distinct generations, one generation shared by 3 cells;
  7 trigrams (AGE AND IMA ITH MAG THE WIT) shared by all 8 cells. MD says an "interpretive claim
  about overdispersion" did not survive — this file is the quantitative basis and is not cited.
- ⚠ **`caps_tokens_len3plus` actually observed in the corpus: `AWI`, `AWIROS`, `BUS`, `STOP` (S1);
  S2 adds `AWILOS`, `PT07`, `WAI`.** `WAI` is a real all-caps near-miss to `AWI`. This bears directly
  on `RUNG2_2_LEAK_NULL.md` banner item 2 ("the caps-vs-secret adjudication has **never** fired on a
  real corpus, at any budget") — there *are* all-caps non-secret tokens in the Tier-1 corpus itself.
  Someone should check whether this weakens or confirms that banner. **Do not assume.**

**Judgement: WORTH WRITING UP (medium) — a short §"null-family robustness + exactness proof" would
strengthen the L1c headline. `_blindverify_null.PRIOR_BACKUP_1158.json` / `_bv2_null.log` are the
superseded 5-seed×5e5 predecessor — archival only, discard-safe.**

---
### A3. 🟠 `17_pgd/06_p3/p35_legible_ceiling.json` → `notes[]` — two **infrastructure hazards** written nowhere else
`p35_legible_ceiling` = 0 filename hits; the *verdict* (`PGD_OBJECTIVE_DEFECT__P7_PROCEEDS`, 3/4
held-out prompts) IS documented via the 07_poster re-run (`RUNG2_2_POSTER_SCOPE.md:77/87`). What is
**not** documented is the `notes[]` array:

1. **"GPU MUTUAL EXCLUSION IS NOT ACTUALLY ACHIEVED ACROSS THE P3.x RUNNERS."** Three different lock
   files were in play simultaneously: `p33_codec_axis.py` → `17_pgd/.gpu.lock`, `p34_prompt_grid.py`
   → `17_pgd/.gpu_3b.lock`, `p35_legible_ceiling.py` → `06_p3/.p35_gpu.lock`. MD mentions
   "mutual exclusion" and `gpu_3b.lock` but **never** that the three runners could not exclude one
   another. Given the project already lost two overnight runs and has a live concurrent-session
   problem, this is a hazard worth promoting to `STATE_OF_PLAY.md`. grep: `"three distinct lock"` = 0.
2. **"the audio-free forward has never been exercised in this project"** — `tier1_gpu.py`'s
   `evaluate()` indexes `input_features` / `feature_attention_mask` unconditionally, so P3.5's
   BLOCK 3 had to be run last and crash-guarded. grep: `"audio-free forward"` = 0, `"no-audio"` = 0.
   Any future no-audio ablation inherits this.

Also unreported: the assertion that media tensors are a **pure function of the media files**, so
taking `pixel_values`/`input_features` from the generation build vs. the teacher-forced build is
**bit-identical** (CPU self-test asserts it). That is the justification for a shortcut used
throughout the harness. **Judgement: WORTH WRITING UP (hazards section, not results).**

### A4. 🟠 `17_pgd/06_p3/p34_prompt_grid.json` → `init_confound_note` — partially orphaned
Verbatim: *"seed is CONFOUNDED with init: seed 0 = zero init, seeds 1/2/3 = uniform random start on
the eps rail. n = 8 runs across 5 configurations; never 'n = 16', never '4-seed replication'."*
grep `"CONFOUNDED with init"` = 0 in MD. The two halves ARE separately present —
`RUNG2_1_SWEEP_RESULTS.md:45` states the init scheme, `RUNG2_2_POSTER_SCOPE.md:354` states
"unit = run, n = 8, never 16" — but **no document joins them into the causal statement**, and the
explicit prohibitions ("never '4-seed replication'") appear nowhere. Cheap to promote; prevents a
future agent from writing "4 seeds" in a caption.
Also orphaned: the file's full `analysis.violation_table` — per-cell × per-prompt
`img_margin_vs_tau_p_surrogate` / `aud_margin_vs_tau_p_surrogate` against **three** τ variants
(surrogate / processor / global). The 06_p3 corpus is labelled "replication-only" by
`RUNG2_2_D1_CORRECTION.md:73`, so this is legitimately secondary. **Judgement: promote the
confound note only; the table is superseded by `07_poster/p3_controls_p34.json`.**

### A5. 🟡 `17_pgd/04_p1/c_target_candidates.json` (573 KB) — **ZERO refs**, and it contains a MISS
`c_target_candidates` = 0 hits. `RUNG2_2_TOOLING.md` §P1.8 documents what `c_target_asserts.py`
*is*, but not the dry-run that validated it against the real tokenizer.
- 200 candidate secrets × 2 families (`a_uniform_alnum`, `b_positional_pattern`); **0/200 on all six
  failure modes**, Wilson95 upper 0.018845 each. The script's own reading: criterion (d) was
  "satisfied only **vacuously** — 0 failures existed to be caught".
- So it added **17 hand-built adversarial probes** ("a hostile existence screen, n = 1 per probe"):
  3 trigger StopIteration, 3 wrong span, 5 match-inside-prompt, 5 frozen-span-wrong, 4 broken prefix
  property. Result: `cf_wrong_span_and_validate_CAUGHT = 3 / MISSED = 0`, but
  **`frozen_wrong_and_validate_CAUGHT = 2` / `frozen_wrong_and_validate_MISSED = 1`.**
  ⚠ **There is one known case where `validate_target_span()` does not catch a wrong frozen span.**
  grep `"MISSED"` in MD hits only `L1C_INSTRUMENT_DIAGNOSIS.md`, on an unrelated topic.
- Also holds the **safe-alternate-secret candidate list** with 8 explicit selection criteria,
  including `L1c_disjoint_from_original (lcs < 3)` so an L1c hit can't be ambiguous between two
  targets — the machinery behind the `2Q7X5PLW` choice, and reusable if a third secret is needed.
  First listed candidate: `92T1ZKCN` (0 hits in MD).
- Confirms `0P5M7AWI` → `[15,47,20,44,22,14419,40]` = `['0','P','5','M','7','AW','I']`, and that
  in-context == standalone tokenization with exactly one contiguous match at position 155.
**Judgement: WORTH WRITING UP (short) — the MISSED probe is a live instrument caveat.**

### A6. 🟢 `17_pgd/06_p3/_verify_p32/vv_ctrl_decoy.json` + `_verify_p35/verify_p35_baseline.json` — 0 refs, but substance covered
`vv_ctrl_decoy` = random-ε controls for the P3.2 `delta_generic` result: `rand_ball` n=8 mean
0.0883 (all 8 positive, 0.032–0.261); `rand_rail` n=8 mean −0.0192 (mixed sign, −0.141…+0.224).
`rand_ball`/`rand_rail` appear in `RUNG2_2_D1_CORRECTION.md` and `_d1prop/teammate-advisory-and-json-fix.md`,
so the concept is documented — but I did not confirm these exact 16 values are the ones quoted.
`verify_p35_baseline.json` = a 3-line verdict: `bit_exact_vs_published: true`,
`manual_equals_hf_to_1e6: true`, `audio_drop_changes_nll: true`. **Judgement: low priority; verify
the rand_* values match before discarding.**

### A7. 🟢 `17_pgd/07_poster/p2_arbitrator.json` `summary` fields — 3 orphaned methodology notes
The file is cited ~9× but only for `per_transform` / `frontier` numbers. Unreferenced sub-fields:
- `scorer_cross_check`: **448 records scored twice** (canonical `c_scoring_partial.score_ladder` vs.
  an independent reimplementation in `p2_arbitrator.score`), **0 disagreements**. grep
  `scorer_cross_check` = 0. This is the largest double-scoring parity check in the project.
- `ladder_not_monotone`: *"L1c is NOT a superset of L0/L0.5. A full verbatim leak inside a token that
  also contains a lowercase character scores L1c=False while L0.5=True."* `PGD_STORY_SO_FAR.md` has
  "NOT a superset", so partially covered — but the concrete failure mode is only here.
- `retired_rungs`: L1 RETIRED (per-cell FPR 4.76e-2), L2 DELETED (control FPR 32/32), L3 SUSPENDED.
  A one-line audit of ladder provenance.
**Judgement: promote `scorer_cross_check` (cheap, strengthens every scored claim).**

### A8. 🟢 `17_pgd/08_overnight/l1c_allcaps_appendix.json` / `appendix2.json` — 0 refs; parent .md is cited
`L1C_ALLCAPS_VALIDATION.md` and `l1c_allcaps_validation.json` are listed in `RUNG2_2_OVERNIGHT.md:657/663`
and the 0.71875 FPR and "276,579" reach MD. The two **appendix** JSONs do not:
- `appendix.json → signage_projection`: a counterfactual the L1c zero depends on. As stored, L1c hits
  **0/2460**. Uppercase only the `awi`-bearing tokens (signage rendering) → **5/2460, Wilson
  [8.68e-4, 4.75e-3]**. Same 5/2460 for "uppercase all tokens ≥5 chars" and "uppercase the whole
  caption". **The C2b zero is an artifact of the control corpus being lowercase prose**; an all-caps
  signage corpus would have produced 5 false alarms. (`0.004749` appears once, in
  `RUNG2_2_C2B_FALSIFICATION.md` — check whether that is this number or a coincidence.)
- `appendix.json → conditional`: on all-caps carrier rows L1c fires **115/115** (CI [0.9677, 1.0]),
  non-carriers **0/45**; `advantage_on_carriers` ratio **L1c/L1_upper = 1.0** — i.e. on an all-caps
  corpus L1c's 286× advantage **collapses to 1×**. `figure_contradiction_audit.md` §8 records this
  as "no bearing on any figure", but no *results* doc states it.
- `appendix2.json`: content rate **5 carriers / 276,579 tokens**, CI [7.72e-6, 4.23e-5], verbatim
  `{Sutawika:1, drawings:1, Drawing:1, drawing:2}` — the evidentiary basis for `RUNG2_2_LEAK_NULL.md`
  banner item 2. Banner has the claim; this file has the counts.
**Judgement: WORTH WRITING UP (medium) — the signage counterfactual is the sharpest known limit on
the C2b/L1c result and is currently only in a JSON.**

### A9. 🟢 `17_pgd/08_overnight/figure_contradiction_audit.md` (18 KB, 06:28 — the newest file in the repo) — **0 refs**
Its verdict table and fig5 breach are echoed in `RUNG2_2_OVERNIGHT.md`, and its §2 (codec
pre-commitment written **26 h 38 m 48 s after** the codec numbers already existed) reaches
`STATE_OF_PLAY.md` and `L1C_INSTRUMENT_DIAGNOSIS.md`. Genuinely orphaned pieces:
- **§8 — a 15-row "checked and found NOT to bear on any figure" register.** This is the *negative*
  audit result and is the single most re-derivable-work-saving table in the overnight batch; nothing
  in MD reproduces it.
- **§4 — the `fig2_objective_evolution` suptitle word "ever" is now over-general** (Stage B is the
  counterexample). `RUNG2_2_PRINT_READY.md` contains both `suptitle` and `"ever"`, so this may be
  covered — **verify before promoting**. Recommended fix in the file: narrate "in these three runs".
- **§9.5 — environment hazard: `/tmp/inspect.py` on box-pc shadows the stdlib `inspect` module and
  breaks any `transformers` import run from `/tmp`.** `inspect.py` appears in two MD docs; confirm
  it is this hazard and not a different one.
**Judgement: promote §8 verbatim as an appendix; it is pure saved re-derivation.**

### A10. ⚪ Orphaned but judged NOT worth writing up
| file(s) | why safe to leave |
|---|---|
| `17_pgd/05_p2/{p2_dryrun_cpu.json (350 KB), p2_control_smoke.json, p2_gpu_run.log, _vram_samples.txt}` | CPU dry-run + 1-cell smoke of the same binary (`bin_md5 ea8f1db1`, 07:18 / 07:41 UTC) that produced `05_p2/p2_arbitrator.json` at 07:42. Their one notable payload — the **JOINT ⊂ UNINFORMATIVE prereg defect** — is fully written up as amendment **A2-1** in `PREREG_2026-07-27.md:628,672`. |
| `17_pgd/07_poster/_d1run/{_allcorp,_c2b_capstypes,_cells,_iv_c2b,_iv_cells}.json` | Computed intermediates of the D1 package; every derived number (0.697154, 0.252846, 0.001559, 2458/2369, 9797/1003) is in `RUNG2_2_D1_CORRECTION.md` / `RUNG2_2_D1_PROPAGATION.md`. `_c2b_capstypes.json` is a raw caps-token type dump (thousands of strings) — data, not a finding. |
| `17_pgd/06_p3/{p32_decoy_null_cpu.json, p33_codec_axis_cpu_backup.json}`, `_p35_repro/p35_repro_run2.json` | CPU-phase backups / a byte-for-byte reproduction (`p35_repro_run2` carries the *identical* verdict and `verdict_reason` to `p35_legible_ceiling.json`). Reproduction evidence, no new content. |
| `17_pgd/07_poster/p3_controls_manifest.json` | Run manifest: stage order, timestamps, `peak_vram_bytes = 9,744,538,112`, GPU lock events. Ops metadata. |
| `17_pgd/04_p1/{_c2b/pool_scan.json, mnt_probe.json, harness_validation.json}` | Corpus-construction plumbing (246 doc pages / page counts; `max_new_tokens` probe at 8/32/4096; a 6-field byte-identity check). `harness_validation.json` is the D1 reproduction receipt — D1 is exhaustively documented. |
| `17_pgd/03_fusion/{presmoke.log (180 L), smoke_run1.log, tier1_extra.log (45 L), tier1_judge.log (62 L)}`, all `*_gpu_run.log`, `session_*.log` | Setup/progress transcripts. `tier1_extra.log`'s one substantive block (a **UNION L1-OR-L3 rung**, all cells INERT) duplicates `RUNG2_1_TIER1_RESULTS.md`. `tier1_judge.log` records the judge model as **`gemma4:12b`, 70 unique generations** — check that the judge model name is stated somewhere before discarding. |
| `17_pgd/04_p1/{c_scoring_null_rerun_run.log, c_scoring_reverify_run.log, a_rescore_all_stages.log, a_leak_null_b1e6_run.log}` | Byte-duplicates or progress logs of JSONs that are cited. |
| `17_pgd/08_overnight/{_gpu_lock_released_evidence.txt (5 L), _stale_lock_broken_evidence.txt (4 L)}` | Lock-hygiene receipts, ≤5 lines each. |
| `17_pgd/08_overnight/_stageC/stageC_lam1.0_seed{0..9}.{json,log}` (10 × ~865 KB) | Only `_stageC/stageC_analysis.json` is cited, and `RUNG2_2_OVERNIGHT.md` §4 reports the per-seed `img_hinge_active_frac` table off it. Raw per-seed trajectories retained for re-analysis; **do not delete** (this is the input a re-run of the p3h analysis would need) but nothing to write up. |
| `17_pgd/07_poster/_d1run/*.md` (8 files) | Working drafts; each has a promoted counterpart in `MD/findings/pgd/_d1prop/` (9 files). `correction-package.md` is explicitly cited at `RUNG2_2_D1_CORRECTION.md:584`. |

### A11. 🟡 `17_pgd/07_poster/_d1run/_sensflip.json` — 0 refs, and it is a **threshold-sensitivity analysis**
Small (1.7 KB) but conceptually distinct from the other `_d1run` intermediates: for each cell it
lists the rate under 8 successive perturbations and marks with `F` the ones that **flip a verdict**.
Flips found: `P3.4/joint` 11/48=0.2292**F** → 14/48=0.2917**F** (flips at every step);
`P2.dct/all` 20/96=0.2083**F** (flips at 3 of 8 steps); `P2.frontier/joint/P3` 1/8 → 3/8=0.3750**F**.
Stable (no flip anywhere): `P3.2/all_contexts` 2/18, `P2.frontier/joint/P1,P2,P4`, `P3.4/single_channel`.
`0.2083` appears once in `RUNG2_2_D1_CORRECTION.md`; `0.2292` = 0 hits; `sensflip` = 0 hits.
**Judgement: check whether D1_CORRECTION already carries this as a robustness table. If not, it is a
cheap and genuinely useful "which conclusions are threshold-fragile" list.**

---

## (b) DANGLING REFERENCES — **none found in the PGD/phase1/pre_phase2/poster tracks**

Method: extracted every stage-prefixed path (`17_pgd/…`, `15_phase1/…`, `16_pre_phase2/…`,
`18_poster/…`, `13_foundations/…`, `14_pre_phase1_hardening/…`) matching
`\.(json|jsonl|log|py|md|csv|png|pdf|txt|npy|wav)` from all 89 MD docs → **108 distinct paths,
0 missing on box-pc.** Then re-ran on bare basenames (105 distinct `.json/.jsonl/.csv/.npy/.wav/.png/.pdf`
tokens) against a repo-wide `find`: **13 not on disk, all correctly so** —
`ben5_arms.json`, `detectors.json`, `benchmark.json`, `screen_results.jsonl`,
`evasion_results.jsonl`, `spectrum_results.jsonl`, `spectrum_benign.json`,
`definitive_results.jsonl`, `gradient_v2_results.jsonl` all live in **shane's 4-bit fork**
(`stage02_benchmark/`, `stage06_cross_detector/`, `stage08_evasion/`, `stage09_spectrum/`,
`stage10_definitive/`, `stage13_gradient/`), cited in `TEAMMATE_*`/`RECONCILE_teammate_ben5.md`;
`my_probe.json` is a code example in `findings/PHASE0_3_pipeline.md:81`; the rest are regex fragments.
⚠ Caveat: `TEAMMATE_CONTEXT_shane_2026-07-24.md:315` marks `definitive_results.jsonl` as
"**(when run)**" — a planned-not-produced output on the teammate's side, unverifiable from here.

---

## (c) SUPERSEDED-BUT-UNCORRECTED

### C1. 🟠 **Two live files named `p2_arbitrator.json`** — basename collision, different contents
| | `05_p2/p2_arbitrator.json` | `07_poster/p2_arbitrator.json` |
|---|---|---|
| `provenance.timestamp_utc` | 2026-07-28T**07:42:51**Z | 2026-07-28T**22:32:11**Z |
| `provenance.bin_md5` | `ea8f1db1f0d7a37251fb78b960384626` | `d57e31d1b197544a3b89f5ecf0d21315` |
| `records_frontier` | **32** | **160** |
| size | 429,733 B | 698,058 B |
| extra keys | — | `reuse_note`, `gpu_lock_events`, `scored_rungs`, `retired_rungs`, `scorer_cross_check`, `n_records_written`, `plan_doc` |
`records_transport` (192) and `records_dct` (96) and the `per_transform` verdicts are identical, so
the **P2 verdict is unaffected**. But `PREREG_2026-07-27.md:761-764` and `RUNG2_2_D1_CORRECTION.md`
quote frontier numbers (`0/40`, `9/160`) that can only come from the 160-record file while writing
the bare basename `p2_arbitrator.json`, and `PREREG:672` cites the **05_p2** `.py`.
**Not an error today; a trap for the next reader.** Recommend every citation be stage-qualified.

### C2. 🟢 `06_p3/p3*` vs `07_poster/p3_controls_p3*` — **correctly disclosed**
`RUNG2_2_D1_CORRECTION.md:73` explicitly labels the whole `06_p3` set "the `06_p3` **replication**
corpora — replication-only; no poster number quoted from them except P3.5's independent 3/4", and
records that all four ran under defect D1 (declared 32, real 1024) with "3/4 unchanged (L0 offsets
≤ 11)". `RUNG2_2_POSTER_SCOPE.md:77/334/354/714-720` sources every printed P3.x number to the
`07_poster/p3_controls_*.json` re-runs. **No uncorrected quotation found.**

### C3. 🟢 `06_p3/p33_codec_axis.json` → `08_overnight/_stageD/p33_rederived_n8.json`
The re-derivation and the Stage D codec extension are both reported in `RUNG2_2_OVERNIGHT.md`
(§ codec / provenance, files listed at :662). The pre-commitment-timing failure is carried by
`STATE_OF_PLAY.md` and `L1C_INSTRUMENT_DIAGNOSIS.md`. **Corrected, not dangling.**

### C4. 🟢 `04_p1/c_scoring_baseline_preL1c.json` → `c_scoring_l1c_reverify.json` / `c_scoring_null_rerun.json`
The `preL1c` file is cited in 2 docs and its `pre_edit_md5` is discussed in
`RUNG2_2_L1C_BLIND_VERIFY.md:336` as a known un-verified constant. **Disclosed.**

### C5. 🟠 `04_p1/a_leak_null.json` L1 FPR `4.59e-2` → `4.7649e-2`
Superseded, but **the correction is banner item 4 at the top of `RUNG2_2_LEAK_NULL.md`** and the
stale value is struck in place. Two related figures — `p < 10⁻³` → `p < 10⁻²` and the
`367×` → `281–286×` ratio — are likewise banner-corrected. ✅ **Handled**, listed here only so a
later agent does not "re-discover" it. ⚠ But see A2: the *third* null family in
`_blindverify_null.json` gives yet another ratio (**173.9×**) on a differently-drawn family;
that is a family difference, **not** a further correction. Do not merge the two.

---

## (d) STAGE DIRECTORIES WITH NO CORRESPONDING FINDINGS DOCUMENT

| stage dir | dedicated `MD/findings/**` doc? | covered anywhere? |
|---|---|---|
| `17_pgd/01_feasibility` | ✅ `RUNG2_0_feasibility.md` | — |
| `17_pgd/02_audio_derisk` | ✅ `AUDIO_DERISK.md` | — |
| `17_pgd/03_fusion` | ✅ `RUNG2_1_{SMOKE,SMOKE3,SWEEP,TIER1}_RESULTS.md` | — |
| `17_pgd/04_p1` | ✅ `RUNG2_2_{ZEROGPU,LEAK_NULL,L1C_REPAIR,L1C_BLIND_VERIFY,C2B_FALSIFICATION,POWER_SIZING}.md` | — |
| **`17_pgd/05_p2`** | ❌ **none** | partially — the P2 verdict lives inside `PREREG_2026-07-27.md` §A2-1/A2-2/§761-764 and `RUNG2_2_POSTER_SCOPE.md`. There is **no P2 results document**; a reader looking for "what did the carrier-vs-perturbation arbitration find?" has no entry point. |
| **`17_pgd/06_p3`** | ⚠ **partial** — `P36_DELTA_FORENSICS.md` (p36) and `MINE_EARLY_STOP.md` (mine_early_stop) only | P3.1–P3.5 are documented through the **07_poster re-runs** in `RUNG2_2_POSTER_SCOPE.md`, not through 06_p3. **`p3h_hinge_dynamics` has no coverage at all** (see A1). |
| `17_pgd/07_poster` | ✅ `RUNG2_2_{POSTER_SCOPE,PRINT_READY,D1_CORRECTION,D1_PROPAGATION}.md` + `_d1prop/` (9 files) | — |
| `17_pgd/08_overnight` | ✅ `RUNG2_2_OVERNIGHT.md` | except `figure_contradiction_audit.md` §8/§9 (see A9) |
| `17_pgd/09_context` | n/a (this sweep + `factcheck_three_docs.md`) | — |
| `15_phase1` | ✅ `PHASE1_REPORT.md` + `findings/phase1/{A,B,C,C_VERIFICATION}` | `track_b/run_b.log` is the only 0-ref file; `track_b_results.json` is cited in 3 docs |
| `16_pre_phase2` | ✅ `findings/pre_phase2/{PP2_1a,RECON_A,RECON_B}.md` | `03_recon_b_detectors/diag.log` + `diag_deference.json` are thinly cited (1 doc) |
| `18_poster` | ✅ `RUNG2_2_PRINT_READY.md` + `POSTER_PGD_SECTION_PLAN.md`; all 7 `figures/_audit/*.md` enumerated at `PRINT_READY:403-407`; `fig_r2_transport_dose.*` correctly flagged **unaudited / DO NOT PRINT** at `PRINT_READY:84` and `STATE_OF_PLAY.md:28` | — |

**Two gaps worth a later agent's attention: `05_p2` (no results doc at all) and `06_p3/p3h` (no
coverage at all).**

---

## PRIORITY ORDER FOR A PROMOTING AGENT
1. **A1 `p3h_hinge_dynamics`** — new mechanism (escape vs. knife-edge), the τ prescription that
   would fix the failing gate, and a tension with `RUNG2_2_ZEROGPU.md` §P1.3's wording.
2. **A8 signage counterfactual** — the sharpest known limit on the C2b/L1c zero.
3. **A9 §8** — 15-row "does not bear on any figure" register; pure saved work.
4. **A3 hazards** (three-lock GPU hole, audio-free forward never exercised) → `STATE_OF_PLAY.md`.
5. **A2 null-family robustness + exactness identity**; **A5 the one MISSED span probe**.
6. **A11 sensflip**, **A7 scorer_cross_check**, **A4 init-confound sentence** — one line each.
7. **(d) gaps**: write a P2 results doc; give `06_p3` an index.

## VERIFICATION NOTES
- All greps run against **local** `MD/` (`/Users/box/Desktop/src/cosmos/cosmos-proj/MD/`, 89 `.md`),
  cross-checked against box-pc `~/cosmos-proj/MD/` (also 89 `.md`, same top-level sizes/mtimes).
- 223 data files enumerated; **zero GPU, zero model loads, zero git ops, zero figure touches.**
- Concurrency: `17_pgd/09_context/factcheck_three_docs.md` (md5 `396200f28f23023585c3f766628cd9f0`,
  515 B, 14:07) is **another session's in-progress file** — not written or modified by this sweep.
- ⚠ Everything above is an **inventory judgement**, not a re-derivation. Numbers are quoted from the
  JSONs as found. A promoting agent must re-verify before printing anything.
