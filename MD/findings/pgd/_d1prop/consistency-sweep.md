# Cross-document consistency sweep — findings log

2026-07-28. READ-ONLY audit. No document edited. No memory file edited. 0 GPU. 0 git.

Source of truth: `RUNG2_2_D1_CORRECTION.md`; refutations R1-R4 in `RUNG2_2_POSTER_SCOPE.md` §0.1.

## A. JPEG claim (R1) — 8 live contradictions
- RUNG2_1_TIER1_RESULTS.md:15,116,122,129,147 — no banner at all on the file
- RUNG2_1_SWEEP_RESULTS.md:25 — refuted claim sits INSIDE that file's own retraction banner
- PGD_STORY_SO_FAR.md:355 (Part6 finding row) and :374 (at-or-above-baseline) unmarked
- RUNG2_2_MASTER_PLAN.md:455 (§P13) both halves refuted, not in the START HERE update list
- RUNG2_2_POSTER_SCOPE.md:422 "the two transforms that annihilate the PGD image" vs its own §0.1 R1
- PREREG:519 frozen (amendment note, not an edit)
- GAP: R3 (matched-baseline) never propagated into PGD_STORY's corrections block

## B. Carrier mechanism (R2)
- RUNG2_2_POWER_SIZING.md:287-288 endorses it as a live prior, unmarked
- P36_DELTA_FORENSICS.md:205 "correlation-domain twin of the already-published RMS argument"
- RUNG2_2_MASTER_PLAN.md:277-291 §P5 Edit A — the smooth-carrier lead PGD_STORY:772 calls dead
- PREREG:190/489 frozen, already covered by PREREG:698

## C. L1c status / p<10^-3
- RUNG2_2_LEAK_NULL.md:22,142,256 quotable p<10^-3 with no C2b caveat; :146-152 "controls contain
  zero caps tokens / Qwen captions essentially never contain a code-like token" falsified by C2b
- RUNG2_2_L1C_REPAIR.md:112,149,192 stale (P3.1/P3.2 framed as future; low-base-rate claim)
- RUNG2_2_L1C_BLIND_VERIFY.md:363 "SURVIVES" verdict without the real-control caveat
- PREREG:55,487,548 frozen; PREREG:89 (Amendment A1) "p<10^-3 rule remains correct and
  conservative" is the strongest surviving unqualified endorsement, inside the prereg
- PGD_STORY:483 juxtaposes 0/32 controls with p<10^-3

## D. All-caps limitation coverage — MISSING in
- RUNG2_2_POSTER_SCOPE.md (22 L1c refs, 0 mentions) — acute at :602 panel 28 and :687 item 5
- PREREG_2026-07-27.md A2/A3 (:637-817)
- LEAK_NULL, L1C_REPAIR, L1C_BLIND_VERIFY, POWER_SIZING, MINE_EARLY_STOP
- PRESENT in: C2B_FALSIFICATION:46-54/601-608, PGD_STORY:698-700/726/765,
  MASTER_PLAN:109, OUTBOUND:132-137

## E. C2b verdict — no contradiction found (INCONCLUSIVE holds everywhere)

## F. P3.1 run status
- POSTER_SCOPE:408 heading still "not run in this scope" (body at :410 corrected)
- MASTER_PLAN:9 "everything else is open", :208
- L1C_REPAIR:149,192

## G. P7
- MASTER_PLAN:501 "P3.5 can delete all of P7", :229, :231, :365
- vs POSTER_SCOPE:32-33 (R4), :65-72, :691 — P7 PROCEEDS

## H. Extra axes found
- A3 naming: OUTBOUND:293,367 "A3 was not opened" vs PREREG:633,797 AMENDMENT A3 exists
- POSTER_SCOPE:311 still offers "amendment A3 + human sign-off" as a live route; A3 closed it
- D1_CORRECTION:347,567 stale ("pending an A3 decision")
- POSTER_SCOPE:157-162 verdict column prints JOINT; :168 "needs a §11 amendment" (A2-1 exists)
- MASTER_PLAN:216 "Codec axis ... never tested" — P3.3 ran, AAC-LC-96k 8/8

## I. Memory (report only, not edited)
- MEMORY.md:12 + cosmos-pgd-rung21-sweep.md:3,15 — JPEG q95 death; :17 "zero FPR on controls"
- cosmos-pgd-roadmap-p0-p13.md:16-27 statuses; :29 "nothing invalidates"; :31,:33,:35 poster
- cosmos-poster-p1-audit-status.md:12 "no PREREG_2026-07-27.md exists" — it exists, 817 lines
- cosmos-teammate-shane-stage13-pivot.md:16 "convergent evidence across the two tracks" vs
  OUTBOUND §1/T-1 provenance-separation rule
- NO memory file mentions D1, C2b, L1c's all-caps limitation, or A2/A3 at all
