# D1 propagation into `RUNG2_2_C2B_FALSIFICATION.md` — COMPLETE

Source of truth: `MD/findings/pgd/RUNG2_2_D1_CORRECTION.md` §4.1 (C-1 … C-14).
Target: `/Users/box/Desktop/src/cosmos/cosmos-proj/MD/findings/pgd/RUNG2_2_C2B_FALSIFICATION.md`
(687 lines before → 774 lines after).
Zero GPU. No git commits. Local edits only (rsync to box-pc remains the user's step).

## Status: 15 of 15 applied and verified (banner + C-1 … C-14)

| id | cited line | actual line before | new line after | status |
|---|---|---|---|---|
| BANNER | — | after 15 | 17–68 | ✅ APPLIED |
| C-1 | 52 | 51–53 | 107–110 | ✅ APPLIED |
| C-2 | 73 | 73 | 130 | ✅ APPLIED |
| C-3 | 76–77 | 76–77 | 133–134 | ✅ APPLIED |
| C-4 | 83–85 | 83–85 | 140–142 | ✅ APPLIED |
| C-5 | 85 | 85 | 145–149 (new note) | ✅ APPLIED |
| C-6 | 108–109 | 106–111 | 169–174 | ✅ APPLIED |
| C-7 | 113–117 | 113–117 | 176–183 | ✅ APPLIED |
| C-8 | 328–330 | 328–330 | 394–398 | ✅ APPLIED |
| C-9 | 346 | 346–347 | 414–416 | ✅ APPLIED |
| C-10 | 365–366 | 365–366 | 434–437 | ✅ APPLIED |
| C-11 | 522–524, 562–563, 673–674 | same | 592–597, 641–644, 758–762 | ✅ APPLIED (see drift) |
| C-12 | 559 | **528–529** | 601–608 | ✅ APPLIED (line pointer stale) |
| C-13 | 630 | 630–635 | 711–720 | ✅ APPLIED |
| C-14 | 47 | 47 | 102 | ✅ APPLIED |

## Old-string match report

**No propagation item failed to match on content.** Two pointer/shape discrepancies:

1. **C-12 — stale line number, text intact.** §4.1 cites line 559; the OLD sentence
   ("Five real `AWI` encounters were correctly rejected…") actually sits at lines 528–529
   (§5.1 bullet 4). Line 559 is the "Canonical phrasing" lead-in. Matched on text, applied
   at the true location. The propagation list's *line* is stale; its *content* is correct.
2. **C-11 — one literal OLD, three target ranges.** The literal OLD string given in §4.1
   matches only at 522–524 (§5.1 "A new, real bound"). Lines 562–563 (§5 canonical phrasing)
   and 673–674 (§9 one-paragraph summary) carry the *same claim in different wording* and do
   not contain the literal OLD. Applied the literal NEW verbatim at 522–524; at the other two
   sites inserted only the D1 qualifier clause taken verbatim from C-11's NEW text
   ("at a 1024-token generation budget (defect D1: the declared 32 was never in effect); the
   same corpus under the declared budget gives 25.3 % and 1,003 caps tokens"). No new numbers
   were invented; every figure comes from `RUNG2_2_D1_CORRECTION.md` §2.2.

## Deliberate deviations from a strictly literal application (all additive, all sourced)

- **C-2**: the NEW cell text inlines the Wilson interval, which duplicated the table's separate
  `Wilson95` column. Set that column to *(inlined at left — both budgets)* rather than leave the
  same interval printed twice. Also added the declared-budget distinct rate `587/2369 = 0.247784`
  from D1 §2.2, since the row has an "over distinct" column.
- **C-6**: added `0/270 → [0, 0.0140280]` for the length-≥5 row (from D1 §2.2) so the new
  declared-budget column is not blank on the row C-7 depends on. Length-≥6 dictionary words are
  marked `not derived` — D1 supplies no declared-budget figure for them.
- **C-10**: retained the Wilson intervals the OLD carried (NEW as written drops them) and added
  the declared-budget interval `[0.236064, 0.270397]` from C-2.
- **C-13**: appended the exact quantification sentence as instructed, plus one parenthetical
  noting it supersedes the surrounding "This does not affect any number here" — that sentence is
  now false for the exposure numbers and leaving a bare contradiction would be worse.

## Residual issues NOT in the propagation list (flagged, not touched)

- **§1.3 `L1_upper` = 5/2460** (line 195) is an as-measured figure; under the declared budget it
  is 0/2460 (D1 §2.2). §4.1 does not list it. Covered globally by banner point 3, not edited.
- **Line 333** "1,445 of 9,797 caps-token instances" (`GAN` share) is an as-measured figure with
  no declared-budget counterpart in the correction package. Not listed, not edited.
- **§8 "Re-derived independently"** (line 747) still quotes `L1_upper` = 5/2460. Same status.

## Banner content (lines 17–68)

Three findings, exactly as directed:
1. The `0/2458` zero survives, but the bound is **9.734× weaker** (`0/9,797 → ≤3.92e-4` as
   measured vs `0/1,003 → ≤3.82e-3` declared). Explicitly states the "more exposure makes the
   null stronger" argument **DOES NOT HOLD** and must not be printed, with the re-run corollary.
2. **All five `AWI` encounters carry `awi` in LOWERCASE** — the case filter discarded them before
   matching; **L1c has never been exercised against a genuine all-caps near-miss at any budget**;
   the L1c-vs-L1 discriminating mechanism has never fired against the case it exists to
   discriminate. Marked as the single most important limitation.
3. Under the declared config ARM_HARD_DOC has **zero** `AWI` encounters (offsets 66/270/287/426/494,
   all beyond 32), so C2b's own "could not have failed" criticism now reaches the **HARD** arm.

Plus an "Unchanged" paragraph (verdict `INCONCLUSIVE` a fortiori, arm labels, ARM_EASY retraction,
harness byte-identity, as-measured per-row bound, substitution-null corroboration).

## Structural verification run

- markdown table pipe counts consistent on every touched table: §0 arm table (3), §1.1 base-rate
  table (7), §1.1 volume table (4), §1.2 exposure-invariant table (6).
- `grep` sweep: no unqualified `160/165 distinct` remains; every `69.7 %` occurrence now sits
  beside an "as measured / declared budget" qualifier except line 415 (which is itself the
  qualifier) and line 333 (out of scope, see above).

## Not done (out of scope for this task)

- A3 / defect A2-3: **not** touched. The `TARGET-SPECIFIC` verdict from `p32_decoy_null.json` is
  quoted **nowhere** in this document and was not introduced.
- No rsync to box-pc, no git commit.
