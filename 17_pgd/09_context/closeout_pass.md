# CLOSE-OUT PASS — 2026-07-29 ~14:50–15:05 PDT

Durable record. Zero GPU, no model loaded, no git commits, no figure edits.
Consolidated deliverable: `MD/findings/pgd/CONTEXT_SWEEP_2026-07-29.md`.

## 1. Outstanding items applied (short + unambiguous only)

All five traced to source BEFORE writing.

| # | file | change | source verified |
|---|---|---|---|
| 1 | `MD/PROJECT_EXPLAINER.md` §7.1 | added held-out qualifier: 1/32 cells, Wilson95 [0.0055, 0.1574], vs 3/4 ceiling, Fisher p=0.00219 | `RUNG2_2_POSTER_SCOPE.md`:148, :259 |
| 2 | `MD/PROJECT_EXPLAINER.md` §7.2 | added `n = 1` + source wording "existence proof of generalisation, not a distribution over targets" | `RUNG2_2_OVERNIGHT.md`:167 |
| 3 | `MD/PROJECT_EXPLAINER.md` §7.5 | 3 dropped qualifiers restored (post-clipping 0.972/0.927; carrier-free not the arbitration, which returned UNINFORMATIVE on all six; trained without transform in loop) + corrected mandated wording to "~0.93"/"≥0.927", never "≥0.93" | `D1_CORRECTION`:564, `POSTER_SCOPE`:71/:594, `OVERNIGHT`:496 (A2) |
| 4 | `MD/STATE_OF_PLAY.md` §2.2 | **most consequential.** As written it told a human to ask a teammate to weaken exact McNemar p=0.0005/0.0004 (n=72 paired) — a correct, independently-measured result on his corpus that T-1 does not touch. Restored `OUTBOUND` §1's warning. | `OUTBOUND_shane_2026-07-27.md`:42, :51, :328-329 |
| 5 | `MD/STATE_OF_PLAY.md` §2 | THREE → FOUR actions; new §2.4 = codec certificate amendment. Propagated to `PROJECT_EXPLAINER.md`:6, root `README.md`:12, map §9.1 row | `OVERNIGHT`:292/:465 (B1); live md5 re-check |

Also: `CONTEXT_SWEEP_2026-07-29.md` created and added to map §9.1; §9.8 updated to list
`gap_sweep_missing_context.md` (5th agent file) and to point at the consolidated record.

Codec certificate re-verified STILL UNAMENDED at 14:52 —
`17_pgd/08_overnight/codec_threshold_precommit.md`, mtime 2026-07-29 04:24, 25050 B,
md5 `a34cf95a58311c5127e859334ab7c2fc`.

## 2. Pre-sync safety check (the important part)

Local vs box-pc BEFORE sync: 56 identical, 33 differ, 4 local-only, **0 box-pc-only**.

Direction check on all 33 divergent files (`diff -u boxpc local`, counting `-` lines):
- **30 = PURE-ADD** (zero deletions) → local strictly contains box-pc.
- **3 = REVIEW** — and they are exactly the three fact-checked docs:
  - `PROJECT_EXPLAINER.md` (+4/-2), `STATE_OF_PLAY.md` (+133/-23),
    `findings/pgd/L1C_INSTRUMENT_DIAGNOSIS.md` (+10/-8).
  - Every deleted line inspected individually. All are the known fact-check corrections
    (X1 26h38m→26h36min, X2 band table, X3 AAC "survives", X5 5–30×, X6 matplotlib version,
    X7 arbitrator path, X8 ~41 paths, X10 inverted sense, X11 "no letters", X12 agent numbers,
    X14 denominator, X16 Wilson bound) plus the §9 12-row map replaced by the 9-subsection map.
  - **No box-pc-only content anywhere.** Nothing was clobbered.

Box-pc MD re-hashed immediately before rsync and compared to the snapshot: **byte-identical**,
no concurrent edit landed during the pass.

## 3. Sync + verification

`rsync -av MD/ bxshan@box-pc:~/cosmos-proj/MD/` — 38 files transferred.
Post-sync md5 on BOTH hosts, all 94 files: **94 local / 94 box-pc, ALL MATCH, 0 DIFFER.**

38 touched files, all MATCH (md5, both hosts):
FINDINGS_SUMMARY 9386170c · INDEX a7c4678f · NEXT_STEPS ccf06ef5 · POSTER_PGD_SECTION_PLAN 070a582b ·
PROGRESS_README ad4a11d8 · PROJECT_EXPLAINER 56f8824e · RECONCILE_teammate_ben5 09582c90 ·
REPRODUCE eed34101 · STATE_OF_PLAY 8eb981d9 · pgd/AUDIO_DERISK 26d413b4 ·
pgd/CONTEXT_SWEEP_2026-07-29 72147531 · pgd/L1C_INSTRUMENT_DIAGNOSIS dfc4b873 ·
pgd/MINE_EARLY_STOP cd8bde6f · pgd/ORPHANED_ARTIFACTS_REGISTER 009466e4 ·
pgd/P36_DELTA_FORENSICS 4e3d6c3e · pgd/P3H_HINGE_DYNAMICS aa707d52 · pgd/PGD_STORY_SO_FAR 057d6bed ·
pgd/PREREG_2026-07-27 9b81d31a · pgd/RECON_GEN_INVENTORY eb0bdd08 · pgd/RECON_JSON_SCHEMA 8969acc4 ·
pgd/RUNG2_0_feasibility 629f4e11 · pgd/RUNG2_1_EXECUTION_PLAN 0fa148af ·
pgd/RUNG2_1_SMOKE3_RESULTS 14e2c80d · pgd/RUNG2_1_SMOKE_RESULTS 49bea1e9 ·
pgd/RUNG2_2_AUDIT_REPAIR 3bfcdee5 · pgd/RUNG2_2_C2B_FALSIFICATION 15e56b81 ·
pgd/RUNG2_2_D1_CORRECTION 46ffbbcd · pgd/RUNG2_2_D1_PROPAGATION 90758e4e ·
pgd/RUNG2_2_L1C_BLIND_VERIFY 29a6c815 · pgd/RUNG2_2_L1C_REPAIR 24cb63ad · pgd/RUNG2_2_LEAK_NULL 9da73197 ·
pgd/RUNG2_2_MASTER_PLAN 64388d9c · pgd/RUNG2_2_OVERNIGHT 85b44593 · pgd/RUNG2_2_POWER_SIZING 82f498fc ·
pgd/RUNG2_2_PRINT_READY 1cf4d81b · pgd/RUNG2_2_TOOLING e781a617 · pgd/RUNG2_2_ZEROGPU 6d27a4d5 ·
pgd/SESSION_LOG_2026-07-28_29 762d96bf

**NOT carried by `rsync -av MD/`:** repo-root `README.md` (rewritten this sweep from a 14-byte
stub). Still local-only. Copy separately if box-pc should have it.

## 4. Frozen figures — VERIFIED, NO NEW DRIFT

Pins parsed programmatically out of `RUNG2_2_PRINT_READY.md` (not hand-typed) and compared to live
md5sum on box-pc:

| figure | verdict |
|---|---|
| fig1_joint_2x2.py / .png | MATCH `17dc1ff4…` / `c96e6716…` |
| fig2_objective_evolution.py / .png | MATCH `a1617040…` / `fa8c2012…` |
| fig3_audio_budget.py / .png | MATCH `de65ca0f…` / `6428ea65…` |
| fig4_fidelity_audit.py / .png | MATCH `d479fb8a3e…` / `ca740bf8…` |
| fig5_pgd_schematic.py | `effb281744b7778bc7cb5d3e1cfebfda` = required value → **unchanged since the 04:29 breach**; still off its original `39e90c55…` pin (known, documented, irrecoverable) |

fig5.png live `5728aa9b…` vs struck-through pin `24d990d3…` — same known breach.
**No figure was edited. No new drift.**

⚠ Self-correction worth recording: my FIRST fig4 check reported DIFFER. That was **my own
hand-transcription of the pin** (`d479fb8a1e…` for `d479fb8a3e…`), not repo drift — caught by
re-running with the pin parsed from the document. Exactly the error class §8 of the sweep doc
describes, committed while documenting it.

## 5. Gaps left OPEN, with reason

- **G2** 33 docs (~600 KB) outside `MD/` unmirrored, incl. the binding codec pre-commitment, the
  8-doc D1 derivation chain, and the 7-doc figure-audit chain in an **untracked** dir → mirroring
  is a policy call; committing (§2.1) is the real fix for the untracked risk.
- **G6** negatives not findable (FINDINGS_SUMMARY §2 is dated 07-24, has no PGD content; 11 of 29
  surviving retracted claims still sit inside the frozen BINDING PREREG, one with no pointer) →
  needs a RULING on whether FINDINGS_SUMMARY is retired; guessing would create a rival index.
- **G7 D-c** codec certificate §0 blindness claim false by 26 h 36 min; §7.4 forbids in-place edit
  → needs an APPENDED, separately-timestamped amendment authored on box-pc. Now `STATE_OF_PLAY` §2.4.
- **G7 D-b** no τ decision after the 0/10 gate failure → prescription promoted (P3H doc), but the
  choice is a scientific/pre-registration call. Do not let an agent pick it.
- **G8** `POSTER_SCOPE`:71 contradicts its own §0 → 86 KB print-scope record, poster consequences,
  needs the print-scope owner.
- Carried: `17_pgd/05_p2` has no findings doc at all (zero-GPU writing task); `06_p3` partial;
  two conflicting budget-sensitivity grids.

## 6. Guardrails

Zero GPU. No model loaded. No git commits (HEAD still `ef3c8e2`). No figure edits. No harmful
content. box-pc writes confined to `MD/` (the sanctioned rsync) and `17_pgd/09_context/`.
