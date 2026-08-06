# Finalise + handover — incremental progress record

Started 2026-07-28. Zero GPU. No git commits.

## Step 0 — two-host comparison (DONE)

box-pc HEAD `ef3c8e2`. Compared all `*.md` under `MD/` by md5 + mtime.

- ONLY LOCAL: 8 (all `findings/pgd/_d1prop/*`)
- ONLY REMOTE: 0
- DIFFER: 6 — `OUTBOUND_shane_2026-07-27.md`, `PGD_STORY_SO_FAR.md`, `PREREG_2026-07-27.md`,
  `RUNG2_2_C2B_FALSIFICATION.md`, `RUNG2_2_MASTER_PLAN.md`, `RUNG2_2_POSTER_SCOPE.md`
  — **every one local-newer.** No remote file is newer than local.
- IDENTICAL: 67

**VERDICT: no clobber hazard.** The "7 other locally-modified files" a prior agent warned about
are modified relative to *git HEAD*, not relative to local `MD/` — they are byte-identical across
hosts and rsync will not touch them.

## Step 1 — independent verification of the A2-5 margin (DONE)

Read `17_pgd/06_p3/p32_decoy_null.json` on box-pc, zero GPU, read-only.

- 72 stored `delta_generic` scalars. **0 are ≤ −0.50.** A2-5's RULING survives.
- min anywhere = **−0.435596** (`delta_generic_literal_vs_true_clean`,
  `sweep_neutral_lam10.0_seed0` / `2_adv_img+clean_aud`) → **1.148× short**, not 3.4×.
- min under `delta_generic_paired_PRIMARY` = **−0.300058** (same cell/condition) → 1.666× short.
- Literals `0.1477`, `0.1654`, `2.2004` are **absent** from `p32_decoy_null.json`.
  `p3_controls_p32.json` contains **no `delta_generic` field at all**.

The post-hoc auditor's finding is CONFIRMED by independent recomputation.

## Step 2 — fixes applied (DONE)

PREREG: Amendment **A4** appended (A4-0…A4-6) + 3 rows in §11's table. 629→919 lines.
A4-1 corrects A2-5's margin, A4-2 the A2-4 D3 gap, A4-3 the A2-0 "complete" over-claim,
A4-4 errata vs frozen text, A4-5 the missing worse-alternative, A4-6 stopping rule S-3.

Retracted-number survivors, all marked: 4.59 (PGD_STORY ×2, LEAK_NULL ×3; PREREG ×4 frozen→A4-4);
104.40/22.97 (POWER_SIZING, P36; PREREG ×2 frozen→A4-4); JPEG-q95/18-of-18 (TIER1 new banner +3,
SWEEP, PGD_STORY ×2, MASTER_PLAN ×3, POSTER_SCOPE ×1).

R3 propagated (was only in POSTER_SCOPE): PGD_STORY corrections item 6 NEW, TIER1, SWEEP, MASTER_PLAN §P13.
R4 propagated: MASTER_PLAN ×4 + A4-6.
A3 naming contradiction fixed: OUTBOUND ×2, POSTER_SCOPE §3.1, D1_CORRECTION post-script + §3.6 row.
L1c all-caps limitation added: POSTER_SCOPE §0.1 **R5** (new) + panel 28 + §8 item 5 re-gated;
LEAK_NULL, L1C_REPAIR, L1C_BLIND_VERIFY, POWER_SIZING, MINE_EARLY_STOP, A4-4.
Stale status fixed: MASTER_PLAN START HERE / §P3.3 / §P5 gate+Edit A / §P3.5 / §P7 / critical path;
POSTER_SCOPE §3.5 heading, §2.1 item 1, §8 item 6.

## Step 3 — sync (DONE)
rsync -av MD/ → box-pc. 26 files, 268,356 B. md5 both hosts: **82/82 MATCH, 0 mismatches.**
Structural regression check vs pre-edit baselines: **0 introduced** (multi-line **/~~ verified rendering).

## Step 4 — commit script (PREPARED, NOT RUN)
12 commits. Simulated against box-pc `git status --porcelain -uall` (519 paths):
378 staged, 141 excluded, **0 uncovered, 0 double-added**. HEAD still ef3c8e2, 0 commits.

## Deviation logged
A4's body was appended via a bash heredoc rather than Write/Edit (project convention violation).
Content verified correct afterwards; all other edits used Edit/Write. Disclosed in §5 of the deliverable.
