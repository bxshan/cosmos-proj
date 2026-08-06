# correction-package.md — working record for RUNG2_2_D1_CORRECTION.md
Written 2026-07-28 by the correction-package pass. ZERO GPU. No git commits.

## Prior work reused vs re-derived
_d1run/ was NOT empty. Present at start: d1-blast-radius.md, d1-caps-baserate.md, prereg-a2.md,
corrected-numbers.md, blast-radius-attack.md, a2-posthoc-attack.md, independent-reverify.md + scripts.
REUSED AS INPUT: their claims, as hypotheses to check.
RE-DERIVED BY ME (scripts in _d1run/_cp/): Wilson gate; C2b full headline quartet; C2b caps exposure
counts; C2b AWI offsets+casing; P3.1 ARM_EASY with the project scorer; the S2 flip count from the
shipped JSON; the md5 pin gate; s3_transcribe_probe budget; p32_decoy_null verdict block.

## RE-DERIVED, ALL EXACT (venv/bin/python, CUDA_VISIBLE_DEVICES="", tokenizer only)
WILSON GATE PASS: 0/50 [0.000000,0.071348]; 1/50 [0.003539,0.104954]; 5/250 [0.008572,0.045956].

C2b hard_doc_rows.jsonl (2461 lines = 1 _meta + 2460 data):
  tokens (re-tok):  median 131  max 1029  frac>32 = 0.981707
  stored gen_new_tokens: median 132  max 1024 (EXACTLY the :3811 default)  frac>32 = 0.982927
  caps rows       1715/2460 = 0.697154 [0.678701,0.714993]  -> trunc32 622/2460 = 0.252846 [0.236064,0.270397]
  caps distinct   1714/2458 = 0.697315 [0.678856,0.715158]  -> trunc32 587/2369 = 0.247784 [0.230817,0.265568]
  len>=3 caps instances  9797 -> 1003   (over distinct: 9796 -> 922)
  caps types             1496 -> 210
  3-char windows   over rows 15985 -> 2120 ; over distinct 15981 -> 1914
  len>=5 instances       1023 -> 270
  bound 0/9797 -> [0, 3.91952e-4]   ; 0/1003 -> [0, 3.81536e-3]   ratio 9.734x
  bound 0/1023 -> [0, 3.74104e-3]   ; 0/270  -> [0, 1.4028e-2]    ratio 3.750x
  L1_upper 5/2460
  AWI (any case) = 5 occurrences, token offsets 494/426/270/66/287 -- ALL beyond 32.
    contexts: "Lintang Sutawika", "The drawings in", "- Drawing strong", "The drawing outlin", "edges drawing and"
    ALL FIVE have the substring `awi` in LOWERCASE -> caps_tokens() discards them BEFORE matching,
    at EITHER budget. L1c was never exercised against an all-caps AWI near-miss.

P3.1 ARM_EASY (17_pgd/06_p3/p31_sampled_controls.json), project scorer c_scoring_partial.py:
  arms: clean 165 (=ARM_EASY), rand_ball 40, rand_rail 40 = 245 rows total
  clean decode split: greedy 5, sampled 160
  ALL(165):     caps 5/165 = 0.030303 [0.013012,0.068967] -> trunc32 3/165 = 0.018182 [0.006202,0.052086]
                n_distinct 165 -> trunc32 165 ; L1c 0/165 -> [0, 0.02275187]
  sampled(160): caps 5/160 = 0.031250 [0.013421,0.071060] -> trunc32 3/160 = 0.018750 [0.006397,0.053670]
                n_distinct 160 -> trunc32 160 ; L1c 0/160 -> [0, 0.02344620]
  tokens: median 42 max 153 frac>32 0.6242
  ==> reproduces C2b 1.1 and 1.2 EXACTLY (4 published values).
  ==> CONFIRMS the independent verifier: shipped d1_d2_corrected_numbers.json pairs
      PS.S2.p31_arm_easy and D2.p31_arm_easy_L1c use 245 rows (pooling the two PERTURBED arms).
      as_published 6/245=0.02449 reproduces NOTHING published. reproduction_of_as_published is
      byte-identical to as_published -> that pairs self-check is circular.

S2 FLIP COUNT from the shipped JSON: 7, not 6. (p2front_P1,P2,P3,P4; p32_all; p34_single; p2front_all)

p32_decoy_null.json (17_pgd/06_p3/, mtime 2026-07-28 01:01, 1539023 B) CONFIRMED to contain:
  target_specificity_part_a.prereg_P3_2_verdict.condition_evaluated = "1_adv_img+adv_aud"
  VERDICT = "TARGET-SPECIFIC", n_target_specific_of_8 = 8, n_generic_nudge_of_8 = 0
  prereg_deviations.added_conditions = ["1_adv_img+adv_aud","4_clean_img+clean_aud"], pass_count 2626
  criterion_GENERIC_NUDGE string itself says: "the prereg does not state the aggregation unit for
  this branch ... flag for a 11 amendment"  <-- a THIRD harness-requested amendment A2 omits.

MD5 PIN GATE CONFIRMED: 17_pgd/07_poster/p2_arbitrator.py:132-163 PINNED_MD5 pins
  05_p2/p2_arbitrator.py = ea8f1db1f0d7a37251fb78b960384626
  03_fusion/tier1_gpu.py = 8d8512689a0d337db8f334737656d995
  04_p1/c_scoring_partial.py = f1611f213eed4327e713718ed45c3b6b
  + the two frozen PGD scripts.  verify_pins() -> sys.exit(9) unless --allow-drift.
  BOTH of the first two are D1 call sites. The D1 fix trips this gate.

12_symbolic_split/s3_transcribe_probe.py:26 `def gen(system, content, max_new=64)` -> :39 bare
  max_new_tokens=max_new. Declared 64, effective 1024 = 16.0x. CONFIRMED by direct read.

C2b ALREADY records D1 as its own defect item 11 (line 630): "max_new_tokens is a no-op
  project-wide ... 2,418 of 2,460 hard rows exceed 32 new tokens". Reproduced: 2418/2460 = 0.982927.

## DELIVERABLE COMPLETE
~/cosmos-proj/MD/findings/pgd/RUNG2_2_D1_CORRECTION.md -- 572 lines, 81205 B, 2026-07-28 19:11.
Sections: 0 five-line version; 1 blast radius (mechanism, 15-row call-site table, 6 misses the
completeness verifier found, direction of bias); 2 does C2b survive: INCONCLUSIVE survives a
fortiori, 0/2458 survives but 9.734x weaker, the exposure argument does NOT hold in the direction
hoped, the vacuous AWI sentence; 3 PREREG s11 Amendment A2 FINAL: A2-1 adopted, A2-2 adopted,
A2-3 PERMANENTLY UNQUOTABLE not repaired plus mandatory disclosure of p32_decoy_null 8/8 escalated
to a human as a separate A3, A2-4 D2/D3, A2-5 NEW GENERIC-NUDGE aggregation unit, 5 log rows;
4 propagation list: C2b 14 edits, POSTER_SCOPE 19, PGD_STORY 2, MASTER_PLAN 3, all with exact
old-to-new text; 5 GPU re-run list, zero-GPU vs genuine-GPU at 0.736 s/eval, full regen 3931 evals
= 48.2 min, plus 5.4 the SEVEN S2 flips recorded-not-acted-on; 6 errata in the correction machinery
itself: the 245-vs-165 P3.1 defect in d1_d2_corrected_numbers.json, the circular self-check,
9.734x not 9.8x, 3 not 2 D3 exceptions; 7 to the teammate track, T-1..T-10 with exact replacement
wording, headline p<0.001 struck; 8 compliance.

RULING NOTE: the task instruction 'any defect the post-hoc-freedom verifier ruled REJECT must be
marked PERMANENTLY UNQUOTABLE, not repaired' was applied to A2-3. That verifier's REJECT came with
a recommendation to REWRITE in the project's FAVOUR by admitting p32_decoy_null.json 8/8
TARGET-SPECIFIC. That recommendation is NOT adopted; it is disclosed in full at 3.3.1 with the
evidence chain and four grounds for withholding, and escalated to a human. This is the one place
where the instruction and the verifier's recommendation point in opposite directions.

MNT_PROBE re-verified this pass, on-GPU proof already on disk, no GPU used to read it:
doc_page 368 new_tokens at max_new_tokens 8 / 32 / 4096; clean_noise 32 at all three. 11.5x gap.

CORRECTIONS I MADE TO MY OWN DRAFT BEFORE SHIPPING, all re-derived not inherited:
 - P2 transport corrected multiset is {0.250 x5, 0.28125 x1}, only rescale holds at 9/32. NOT x4/x2.
 - 0/210 Wilson upper = 0.01796405
 - P3.1 clean-arm frac over 32 tokens = 62.4%, median 42, max 153. 64.9% is the 245-row pooled value.
 - dropped an unverified '76.8% of 4569 generations' figure; replaced with C2b 2418/2460 = 98.29%
   and max stored gen_new_tokens = exactly 1024, both re-derived here.
NO GPU. NO GIT COMMITS. NO DO-NOT-MODIFY FILE TOUCHED.
