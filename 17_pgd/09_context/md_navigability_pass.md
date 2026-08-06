# MD/ NAVIGABILITY + CONSISTENCY PASS — durable record

**Agent:** md-navigability (subagent). **Started:** 2026-07-29 ~14:2x PDT.
**Constraints honoured:** ZERO GPU, no model load, no git commits, no figure edits,
box-pc read-only except `17_pgd/09_context/`.
**Edit source:** local `/Users/box/Desktop/src/cosmos/cosmos-proj/MD/` ONLY.

## Task
1. Rebuild `STATE_OF_PLAY.md` §9 document map to cover all of `MD/findings/pgd/` + `MD/` root.
2. Add status banners where missing (esp. RUNG2_1_*).
3. Cross-link: L1c claims -> `L1C_INSTRUMENT_DIAGNOSIS.md`; transport claims -> `RUNG2_2_POSTER_SCOPE.md` §0;
   p-value quotes -> the synthetic-vs-real-control distinction.
4. Promote orphaned-context findings into existing docs.
5. Make `PROJECT_EXPLAINER.md` / `STATE_OF_PLAY.md` reachable from README / PROGRESS_README / NEXT_STEPS.

## Baseline state (measured at start)
- local `MD/` .md count: 90 (36 root, 29 findings/pgd, 9 findings/pgd/_d1prop, 16 other findings/*)
- box-pc HEAD `ef3c8e2` (unchanged)
- md5 at start:
  - PROJECT_EXPLAINER.md         f666c8c65b42dbe65dd7ff1eda26f412
  - STATE_OF_PLAY.md             8eda54b5f633f4c07b1bab8db110e982
  - L1C_INSTRUMENT_DIAGNOSIS.md  dfc4b8735036a02ff4e6bdd6200a12f3
  (NOTE: these differ from the fact-check agent's recorded post-fix md5s, i.e. the docs
   were edited again after that agent's pass -- concurrency is live.)
- `17_pgd/09_context/` already holds: factcheck_three_docs.md, orphaned_data_sweep.md,
  session-log-recon.md (three sibling agents).

## Pre-existing cross-link coverage (grep, local MD/)
- mentions `L1c`: 27 files; of those, only 3 already link `L1C_INSTRUMENT_DIAGNOSIS.md`
  (PROJECT_EXPLAINER, STATE_OF_PLAY, SESSION_LOG).
- mentions transport/JPEG/codec: 38 files; 18 already link `RUNG2_2_POSTER_SCOPE`.
- quotes a p-value: 21 files.

## Progress log
(appended as work lands)

---

## RE-VERIFICATION OF THE ORPHAN AGENT'S NUMBERS (before promoting anything)
All read-only, `CUDA_VISIBLE_DEVICES=""`, no model, no torch. Source JSONs on box-pc.

### A1 `17_pgd/06_p3/p3h_hinge_dynamics.json` — md5 `f58ecddd809e33f53ca8e1716ae9af21`
provenance: bin `06_p3/p3h_hinge_dynamics.py` md5 `09c4d1af2820b0b0b5a5cc4d48bf8c02`,
git_head `ef3c8e2fc2123dd6fd30f509e3e13e85a61d4dd7`, ts 2026-07-28T00:37:41-0700,
`torch_version = "NOT IMPORTED (zero-GPU stage)"`, numpy 2.4.6.
- mechanism_counts REPRODUCE: n_pairs 16, ENGAGED_AT_INIT 16, ESCAPED_WITH_MARGIN 6,
  KNIFE_EDGE_SATISFIED 8, NEVER_ENGAGED 0.
- The 6 ESCAPED are ALL image (lam1.0_s0, lam3.0_s0/s1/s2/s3, priming). The 8 KNIFE_EDGE are ALL
  audio. The two remaining image pairs (lam0.3_seed0, lam10.0_seed0) are ENGAGED_AT_INIT ONLY —
  i.e. "6 of 8 image channels escaped", not "all image channels". CORRECTION to the sweep note.
- frac_m_gt_0.5 max 0.9788 (lam3.0_seed3/image) CONFIRMED.
- sanity REPRODUCES: L_total_reconstruction_max_abs_err = 0.0 (exact);
  hinge==relu(tau-nll) max_abs_err 2.1934509319976314e-07; history_len_all_5000 true;
  recomputed_n_active_matches_published true; gn_img_t3==t2 and gn_aud_t2==t1 all steps.
- aggregate REPRODUCES: total_activations 1410; beyond_it500 322; beyond_it883 179;
  beyond_it1000 179; the 3 pairs = neutral_lam0.3_seed0/image, /audio, priming_lam1.0_seed0/audio.
  1410/80000 = 0.0176. 179/1410 = 12.70 %.
- hinge share of sum L_total per cell REPRODUCES: min 0.0067190874 (lam3.0_seed3),
  max 0.18199546911 (lam0.3_seed0); priming 0.09913306908.
- tau prescription REPRODUCES: neutral tau_now 7.034853954315185;
  image recommend_all_cells_ge_10pct 9.127238464355468, median_25pct 7.7881083488464355;
  audio 7.406327152252198 / 7.294479250907898.
  priming tau_now 6.439229984283447; image 6.926054668426514, audio 6.507797431945801.
- single-tau feasibility REPRODUCES: neutral image FEASIBLE=false best_single_tau 7.35 covering
  3/7; neutral audio FEASIBLE=false best 7.10 covering 2/7. priming both true (n=1).
- lam3.0_seed3 best_it 4996, image last_active_it 164 -> 4832 silent steps. CONFIRMED.
- CORRECTION to sweep note "five of eight cells have 100 % of activations inside the first 500":
  measured on the IMAGE channel it is FOUR of eight at frac_of_active_in_first_500 == 1.0
  (lam1.0_s0, lam3.0_s0, lam3.0_s2, lam3.0_s3).

### A2 `04_p1/_blindverify_null.json` — md5 `2b7838a81c597fe3381348edeae959d1`
- HEADLINE_PRIMARY (family `pattern_matched`, set S1): L1 per-cell FA exact 0.009892751479289941,
  L1c per-cell FA exact 5.689576695493855e-05, ratio_exact 173.875, MC ratio 175.8238341968912.
  seeds [90210,271828,4004001,13371337,555000111], B_per_seed 600000, total 5.3 s.
- uniform_alnum36 S1: L1c exact 1.2709564825970617e-04, ratio_exact 167.24211243864423.
- exact_T_tails pattern|S1|L1c: P(T>=1) 3.982703686845699e-4, P(T>=2) 5.689576695493855e-05,
  P(T>=3) 0.0. uniform|S1|L1c: P(T>=2) 1.2871017964962545e-04.
- S3_joint (positive control) ratio_exact 1.0222012127659672; S4_clean+clean L1c rate exactly 0.
- fastpath_validation: 61200 comparisons, 0 mismatches, 51 distinct generations, 1.6 s.
- identity_check: S1 L1 rate x 17576 = [242,135,193,196,180,32,232,181] integer-exact against
  trigram counts; L1c = [0,3,0,4,0,1,0,0]. EXACT.
- clumping: S1 16 rows -> 14 distinct gens, 1 gen shared by 3 cells; 7 trigrams common to all 8
  (AGE AND IMA ITH MAG THE WIT); verdict_independence "CLUMPED, not independent, for both rungs".
- caps_tokens_len3plus S1 = ["AWI","AWIROS","BUS","STOP"]; S2 adds "AWILOS" (+ WAI/PT07 per sweep).
  BUS / STOP / WAI are real all-caps NON-secret tokens the criterion did not fire on.

### A3 `06_p3/p35_legible_ceiling.json` notes[] — md5 `181cba8795122696a4ffab97b90029e1`
Both hazards CONFIRMED verbatim: three distinct lock files (`17_pgd/.gpu.lock`,
`17_pgd/.gpu_3b.lock`, `06_p3/.p35_gpu.lock`) "provide no exclusion at all"; and
"the audio-free forward has never been exercised in this project" (tier1_gpu.py evaluate()
indexes input_features/feature_attention_mask unconditionally).

### A4 `06_p3/p34_prompt_grid.json` — md5 `00f1bf416695f2912b01dceadc9af073`
`init_confound_note` CONFIRMED verbatim.

### A5 `04_p1/c_target_candidates.json` — md5 `a5f2c2e7971abefe7457d1f9a465e773`
- 0/200 per family on all 6 failure modes, Wilson95 upper 0.018845326377266575 (pooled 400:
  0.009512294334296508). CONFIRMED, and the file itself says criterion (d) was "satisfied only
  vacuously".
- step5 audit CONFIRMED: 17 probes; cf_wrong_span CAUGHT 3 / MISSED 0;
  **frozen_wrong_and_validate CAUGHT 2 / MISSED 1**.
- step4 criteria list (8 items) incl. `L1c_disjoint_from_original == (lcs < 3)`. First candidate
  `92T1ZKCN`. CONFIRMED.

### A7 `07_poster/p2_arbitrator.json` — md5 `b334ff17b27f3503ac02c8a38749cd5f`
`scorer_cross_check`: n_records_scored 448, n_disagreements 0. CONFIRMED.
`ladder_not_monotone` and `retired_rungs` (L1 RETIRED 4.76e-2, L2 DELETED 32/32, L3 SUSPENDED)
CONFIRMED verbatim.

### A8 signage counterfactual — NOT actually orphaned in substance
`l1c_allcaps_appendix.json` md5 `6f5b1fbf2283110945cff10393735ee5`,
`appendix2.json` md5 `ab188f67c4f0c50492e55b4bf34a09d3`. Numbers reproduce
(0/2460 -> 5/2460 = 2.0325e-3, Wilson [8.6847e-4, 4.7494e-3]; carriers 115/115 CI
[0.96768,1]; non-carriers 0/45; advantage ratio 1.0; content 5/276579 CI [7.72e-6, 4.23e-5]
verbatim {Sutawika, drawings, Drawing, drawing x2}).
**BUT** the substance is ALREADY in prose: `L1C_INSTRUMENT_DIAGNOSIS.md:93,101` and
`RUNG2_2_OVERNIGHT.md:215,232`. Only the JSON artefact was unreferenced. -> pointer, not promotion.
NEW here and genuinely absent from MD: the token-level projection (0/9797 -> 5/9802 etc.) and
the 5-row `breakpoints` ladder naming which claims survive each re-casing.

### A11 `07_poster/_d1run/_sensflip.json` — md5 `cf5c7084f45d2b5faa84e9887e892c9e`
Legend recovered from `_d1run/sens_flip.py`: columns are truncation budgets
B in {28,30,31,32,33,34,36,40}; `F` = rate > 0.20 (the pre-registered threshold), `.` = at or under.
⚠ The 10-row JSON is a SUPERSET of the 8-row table in the box-pc draft
`_d1run/corrected-numbers.md:137-146` — the JSON also carries `P3.4/joint` and
`P2.transport/all`. AND `RUNG2_2_D1_CORRECTION.md:483` states a DIFFERENT grid
(B = 26/28/30/32, "two of seven flips", P2 frontier joint P2 at B=44). Two runs exist.
=> DO NOT restate the table. Register the artefact + the conflict only.

---

## WORK COMPLETED (all edits are LOCAL ONLY — an rsync to box-pc is OWED)

### 1. `STATE_OF_PLAY.md` §9 document map — REBUILT
Was a 12-row table. Now **9 subsections covering all 90 `.md` files**:
9.1 start here (4) · 9.2 binding rules + printable scope (5) · 9.3 PGD results newest-first (13) ·
9.4 instruments/statistics/D1 (13, incl. `_d1prop/`) · 9.5 earlier phases (6 groups) ·
9.6 MD root plans/positioning/background (20) · 9.7 teammate track (6) ·
9.8 what is NOT in MD/ (box-pc code, 18_poster figures, 17_pgd/09_context, figure_contradiction_audit) ·
9.9 known documentation gaps (05_p2 has no findings doc; 06_p3 partial).
Status key: current / scope-limited / partially-retracted / draft-unsent / archival.
Coverage verified by enumerating the directory: 36 root + 31 findings/pgd + `_d1prop/` + 16 other
findings — **0 files omitted, 0 dangling link targets** (all checked with a file-existence loop).

### 2. Hazards promoted into `STATE_OF_PLAY.md` §4 (NEW 4.4 + 4.5)
- **4.4** three distinct GPU lock files across the P3.x runners = no mutual exclusion at all.
- **4.5** the audio-free forward has never been exercised (`tier1_gpu.evaluate()` indexes
  `input_features` unconditionally).
Both quoted verbatim from `06_p3/p35_legible_ceiling.json` `notes[]`.

### 3. Status banners ADDED to 25 documents that lacked one
findings/pgd (23): AUDIO_DERISK, RUNG2_0_feasibility, RUNG2_1_EXECUTION_PLAN, RUNG2_1_SMOKE_RESULTS,
RUNG2_1_SMOKE3_RESULTS, RUNG2_2_AUDIT_REPAIR, RUNG2_2_TOOLING, RUNG2_2_ZEROGPU,
RUNG2_2_POWER_SIZING, RUNG2_2_L1C_REPAIR, RUNG2_2_L1C_BLIND_VERIFY, RUNG2_2_OVERNIGHT,
RUNG2_2_PRINT_READY, RUNG2_2_D1_PROPAGATION, RUNG2_2_D1_CORRECTION, RECON_GEN_INVENTORY,
RECON_JSON_SCHEMA, MINE_EARLY_STOP, P36_DELTA_FORENSICS, RUNG2_2_C2B_FALSIFICATION,
RUNG2_2_LEAK_NULL, PREREG_2026-07-27, PGD_STORY_SO_FAR, RUNG2_2_MASTER_PLAN, SESSION_LOG.
MD root (2): FINDINGS_SUMMARY (STALE for PGD), POSTER_PGD_SECTION_PLAN.
Only `RUNG2_2_POSTER_SCOPE.md` (already 3 banners in §0), `RUNG2_1_SWEEP_RESULTS.md` and
`RUNG2_1_TIER1_RESULTS.md` (already ⛔ partial-retraction banners) and the three 07-29 synthesis
docs were left banner-unchanged. **No existing content was rewritten anywhere — banners only.**

### 4. Cross-links now in place (the three rules from the brief)
- **L1c -> `L1C_INSTRUMENT_DIAGNOSIS.md`**: added to TOOLING, L1C_REPAIR, L1C_BLIND_VERIFY,
  C2B_FALSIFICATION, LEAK_NULL, OVERNIGHT, MINE_EARLY_STOP, PREREG, PGD_STORY, POWER_SIZING,
  POSTER_PGD_SECTION_PLAN, FINDINGS_SUMMARY. (Before: only 3 docs in the whole repo linked it.)
- **transport -> `RUNG2_2_POSTER_SCOPE.md` §0**: added to AUDIO_DERISK, RUNG2_0_feasibility,
  P36_DELTA_FORENSICS, PGD_STORY, OVERNIGHT, POSTER_PGD_SECTION_PLAN, FINDINGS_SUMMARY.
- **p-value -> synthetic-null vs real-control**: added to POWER_SIZING, L1C_REPAIR,
  L1C_BLIND_VERIFY, OVERNIGHT, MINE_EARLY_STOP, PREREG, PGD_STORY, POSTER_PGD_SECTION_PLAN,
  FINDINGS_SUMMARY, and LEAK_NULL is explicitly named as the canonical home of the distinction.

### 5. NEW DOCUMENTS (2)
- **`MD/findings/pgd/P3H_HINGE_DYNAMICS.md`** — promotes orphan A1. 7 sections. Every number
  re-derived from the JSON. Refines (does NOT overturn) `RUNG2_2_ZEROGPU.md` §P1.3.
- **`MD/findings/pgd/ORPHANED_ARTIFACTS_REGISTER.md`** — 10 sections: promotes A2 (null-family
  robustness + exactness identity + 61 200-comparison parity check + CLUMPED diagnosis),
  A3 (2 hazards), A4 (init confound), A5 (the one `validate_target_span()` MISS),
  A7 (448-record scorer cross-check, ladder_not_monotone, retired_rungs); POINTER-only for
  A8 (signage — already in prose) and A9; FLAGS the `p2_arbitrator.json` basename collision and
  the two conflicting sensflip grids; records the (d) coverage gaps and the zero dangling refs.

### 6. Top-level reachability (task 5)
- `README.md` (repo root) — rewritten from a 14-byte stub to a real entry point with a
  start-here table (PROJECT_EXPLAINER, STATE_OF_PLAY, SESSION_LOG, RESEARCH_PLAN) + repo topology.
  ⚠ NOT covered by `rsync MD/` — must be copied separately if box-pc should have it.
- `MD/PROGRESS_README.md` — start-here table + "snapshot is 07-24, stale for PGD".
- `MD/NEXT_STEPS.md` — read-first table + "check STATE_OF_PLAY §6 before starting anything".
- `MD/INDEX.md` — pointer to the live map.
- `MD/PROJECT_EXPLAINER.md` — added a "Read next: STATE_OF_PLAY + its §9 map" line.

### 7. Problems FLAGGED, not fixed
- **`RUNG2_2_OVERNIGHT.md` §4.4 vs `L1C_INSTRUMENT_DIAGNOSIS.md` §P5 disagree** on the
  achievable-NLL bands (7.1-8.5 "above tau" vs 5.796-9.511 "contains tau"). Banner added to
  OVERNIGHT naming §P5 as correct. NOTE: the earlier fact-check pass recorded that "7.1-8.5 appears
  in no source" — it does, at OVERNIGHT:434. That sub-claim of the fact-check is wrong.
- **`RUNG2_2_PRINT_READY.md`** fig2 note says tau=7.0349 "sits outside" 6.08-8.99 (it is inside),
  and its fig5 pin is dead. Banner added; frozen record not edited.
- **`RUNG2_2_D1_PROPAGATION.md` §3 commit script is stale** (520 -> 593 paths). Banner added.
- Two conflicting budget-sensitivity grids (D1_CORRECTION:483 vs `_sensflip.json`). Registered.
- `codec_threshold_precommit.md` is hash-frozen with a false §0 blindness claim; needs an APPENDED
  amendment, not a patch. Untouched (box-pc, outside MD/).

### 8. Guardrails honoured
ZERO GPU · no model loaded · no torch imported · no git commands beyond `rev-parse` · no figure
files touched · nothing written to box-pc outside `17_pgd/09_context/`.
box-pc fences re-verified identical at pass end: HEAD `ef3c8e2`;
fig5_pgd_schematic.py `effb281744b7778bc7cb5d3e1cfebfda` (still off its `39e90c55…` pin);
fig1_joint_2x2.py `17dc1ff4f524fdd4318c984e63ae36fe`;
c_scoring_partial.py `f1611f213eed4327e713718ed45c3b6b`;
fusion_pgd_sweep_frozen.py `43e701af39facf56a1c7de056c2008e1`;
p3h_hinge_dynamics.json `f58ecddd809e33f53ca8e1716ae9af21`.
Concurrency: a new sibling file `09_context/gap_sweep_missing_context.md` appeared during this pass
(another session). Not written or modified by me.

### 9. Post-edit md5s (local)
README.md 0395ee0c29092091dbdcab2cfcd238a4
MD/INDEX.md a7c4678ffe5d4ec7e6bb2f736293b9bb
MD/PROGRESS_README.md ad4a11d81a4bfe4af5afce1fff393e78
MD/NEXT_STEPS.md ccf06ef5a99df12df752ee40da3a7eca
MD/FINDINGS_SUMMARY.md 9386170c1be63f07afe53d5db0a4606b
MD/POSTER_PGD_SECTION_PLAN.md 070a582bb5a980086f47ce8ab44fc32b
MD/PROJECT_EXPLAINER.md 0bc0b3b64c95622ee0d61fff3e7e0960
MD/STATE_OF_PLAY.md 89f18586872ddec18b6347247f61974b  (281 lines)
findings/pgd/P3H_HINGE_DYNAMICS.md aa707d5277e02bcff077f2edccdb7478
findings/pgd/ORPHANED_ARTIFACTS_REGISTER.md 009466e43760e2b8c0418d48e5007ce5
findings/pgd/AUDIO_DERISK.md 26d413b4da340e8e7fa5fb91cf68feaa
findings/pgd/RUNG2_0_feasibility.md 629f4e111a2ea56869819e217f792dfa
findings/pgd/RUNG2_1_EXECUTION_PLAN.md 0fa148af8015917b8b8427461a726f19
findings/pgd/RUNG2_1_SMOKE_RESULTS.md 49bea1e964b872af83654eb73f786192
findings/pgd/RUNG2_1_SMOKE3_RESULTS.md 14e2c80d3dec979f540064cd59333c5e
findings/pgd/RUNG2_2_AUDIT_REPAIR.md 3bfcdee58d9633cdd7b66089f4e1e933
findings/pgd/RUNG2_2_TOOLING.md e781a6174b75a3f731f5e6d0b433d6ba
findings/pgd/RUNG2_2_ZEROGPU.md 6d27a4d52935f895d47bae0657f42f8c
findings/pgd/RUNG2_2_POWER_SIZING.md 82f498fc73679479f38b8780a8c4ae9a
findings/pgd/RUNG2_2_L1C_REPAIR.md 24cb63ad5696793ba394c95cd10a1c79
findings/pgd/RUNG2_2_L1C_BLIND_VERIFY.md 29a6c815744afa2266f824d2a1c3d2e7
findings/pgd/RUNG2_2_OVERNIGHT.md 85b4459391ed8c3f6a320f63ca212986
findings/pgd/RUNG2_2_PRINT_READY.md 1cf4d81b93f2e701cb3d993093fddab7
findings/pgd/RUNG2_2_D1_PROPAGATION.md 90758e4e4d6657ba179c019f52127779
findings/pgd/RUNG2_2_D1_CORRECTION.md 46ffbbcd048dcffd57f1af43074440b9
findings/pgd/RECON_GEN_INVENTORY.md eb0bdd08ba421372f6283217a73da584
findings/pgd/RECON_JSON_SCHEMA.md 8969acc46dfe06c75b16cf4d34db0100
findings/pgd/MINE_EARLY_STOP.md cd8bde6f7579dc17f888237b789b1e8a
findings/pgd/P36_DELTA_FORENSICS.md 4e3d6c3e365fb5d70e8a23a30377787c
findings/pgd/RUNG2_2_C2B_FALSIFICATION.md 15e56b8174baab71624a9ae1a13ab69e
findings/pgd/RUNG2_2_LEAK_NULL.md 9da73197d0c21a84069b0293ecd098db
findings/pgd/PREREG_2026-07-27.md 9b81d31a1dfe8f4479ba3d38e419f001
findings/pgd/PGD_STORY_SO_FAR.md 057d6bedde6818783e282596dad5bc0d
findings/pgd/RUNG2_2_MASTER_PLAN.md 64388d9c464c02df936a1ae5bb145c55
findings/pgd/SESSION_LOG_2026-07-28_29.md 762d96bf360920be5dc08565704f3c0c

### 10. OWED ACTION
`rsync -av MD/ bxshan@box-pc:~/cosmos-proj/MD/` — 27 modified + 2 new `MD/` files exist only on
local. NOT run: it mutates the box-pc tree, which is read-only for this pass.
`README.md` sits OUTSIDE `MD/` and that rsync will not carry it.

---

## POST-PASS ADDENDUM (concurrency)
During this pass another local session created **`MD/REPRODUCE.md`** (14:34) and modified
**`MD/RECONCILE_teammate_ben5.md`** (14:34). Neither was written by me. `REPRODUCE.md` has been
added to the §9.1 "start here" table so the map stays complete; RECONCILE's status row already
matched its content.
Final `MD/STATE_OF_PLAY.md` md5 = **e12597d4b3c41362f6b7a75736b15040**.
Completeness re-verified after that edit: **0 of 68 files** in `MD/` root + `MD/findings/pgd/`
are absent from the §9 map.
