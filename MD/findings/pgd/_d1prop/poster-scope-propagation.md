# D1 propagation into RUNG2_2_POSTER_SCOPE.md — progress log

Source of truth: `MD/findings/pgd/RUNG2_2_D1_CORRECTION.md` §4.2 (P-1 … P-19).
Target: `/Users/box/Desktop/src/cosmos/cosmos-proj/MD/findings/pgd/RUNG2_2_POSTER_SCOPE.md` (723 lines at start).

NOTE: §4.2's header says "11 edits" but the table carries **19 rows (P-1 … P-19)**. 19 is the count applied.
NOTE: the line numbers in §4.2 are stale by ~1–4 lines against the local file; all edits anchored on exact text, not line number.

## Anchor map (source-of-truth line -> actual local line)
- P-1  41 -> 40
- P-2  43 -> 41
- P-3  45 -> 43 (heading) / append after 52
- P-4  51 -> 52
- P-5  54 -> 56
- P-6  88 -> 83, 84 (no-op, "unchanged")
- P-7  310 -> 313
- P-8  314 -> 310
- P-9  407 -> 409
- P-10 panel 11 -> 585
- P-11 panel 12 -> 586
- P-12 panel 15 -> 588
- P-13 panel 14 -> 587
- P-14 panel 28 -> 601
- P-15 §7 item 17 -> 657
- P-16 §7 items 20,21 -> 660,661
- P-17 §8 item 2 -> 676
- P-18 §8 item 4 -> 678
- P-19 §8 item 6 -> 680

## Status — COMPLETE (2026-07-28)

File grew 723 -> 731 lines. 22 Edit calls, 0 failed old-string matches, 0 git operations, 0 GPU.

### 19 propagation edits — all applied
| id | landed at | note |
|---|---|---|
| P-1 | L40 | + the mandated grep arithmetic "41 hits in 38 files, 3 prose" |
| P-2 | L41 | md5 pin gate warning included |
| P-3 | L45 (new line) | appended after the D2 lead sentence, before the table |
| P-4 | L53 | full P3.1 evidence + NO EFFECTIVE TEST caveat |
| P-5 | L57 | JOINT -> UNINFORMATIVE. ⚠ forward-references PREREG §11 A2-1, which is drafted but unsigned |
| P-6 | L90 | spec said "unchanged"; recorded as an explicit *(Unaffected by D1 … at both budgets)* note |
| P-7 | L314 | tail "L1c's FPR must be re-measured" preserved; NEW's unclosed `**` closed |
| P-8 | L311 | A2-3 VOID/UNQUOTABLE; A3 not admitted |
| P-9 | L410 | + panel 12 stays ⛔ |
| P-10 | L585 panel 11 | claim cell reworded so the row itself no longer prints `JOINT` |
| P-11 | L586 panel 12 | **stays ⛔** — not unlocked |
| P-12 | L589 panel 15 | dropped "0 of 18 reach z ≤ −2.0" — citing it is citing the branch "as failed", which A2-3 bars |
| P-13 | L588 panel 14 | ✅ kept, qualifier replaced |
| P-14 | L602 panel 28 | ban unchanged |
| P-15 | L665 §7 item 17 | evidence cell appended |
| P-16 | L668/669 + new L673 | items 20, 21 restatused; item 25 added |
| P-17 | L684 §8 item 2 | pin re-cut folded in |
| P-18 | L686 §8 item 4 | 0 s GPU, does not unlock panel 12 |
| P-19 | L688 §8 item 6 | three -> five defects |

### Two factual errors — fixed
1. **P3.1 already ran.** §3.5 (L410) and §8 item 4 (L686) corrected; evidence (`p31_sampled_controls.json`, 2026-07-28 01:17, `GO`, `n_distinct 160`, clean arm 165/165 distinct, still 165 after truncation to 32) carried in §0.2 D2 (L53) and §3.5. **Panel 12 (L586) left ⛔ per the binding ruling.**
2. **Blast-radius arithmetic** recorded at L40 and §7 item 17 (L665).

### Four completeness-verifier items — added as §5 rows 29–32 (L603–606) + a note line
29 md5 `sys.exit(9)` pin gate · 30 the 16 grep-invisible transitive files · 31 the 16× `s3_transcribe_probe.py:26` overrun (degeneration, not just inflation) · 32 stages 00–16 need no re-running (490 gens, 1 over budget, second-longest 68).

### A3 compliance
`TARGET-SPECIFIC` is nowhere quoted as a finding. Panel 15 (L589) bars it in both directions; §3.1 (L311) discloses `p32_decoy_null.json` exists and that admitting it needs a separate A3 + human sign-off. The 8/8 verdict string is not reproduced.

### Residuals NOT edited (outside §4.2's list — flagged, not improvised)
- L157–162: the §2 harness table still shows a `JOINT` verdict column. That is the recorded raw output; §4.2 does not touch it.
- L168: "needs a §11 amendment before any `JOINT` verdict is quoted" is now stale (A2-1 is drafted). §4.2 does not list it; §8 item 6 records the amendment is awaiting sign-off, so the sentence is not false, only dated.
- The §3.5 heading "P3.1 and P3.6 — not run in this scope" is literally still true and was left.
