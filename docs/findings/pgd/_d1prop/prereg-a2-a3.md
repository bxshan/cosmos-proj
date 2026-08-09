# Working record — append §11 Amendment A2 + A3 to PREREG_2026-07-27.md

**Agent label:** `prereg-a2-a3` · **Date:** 2026-07-28 · **Zero GPU. No git commits.**

## Source of truth
`MD/findings/pgd/RUNG2_2_D1_CORRECTION.md` §3 (lines 183–351), §3.6 log rows (lines 332–340), §3.7 scope (341–351).

## Target
`MD/findings/pgd/PREREG_2026-07-27.md` (629 lines at start). §11 — AMENDMENT LOG begins at line 623 and is the last section. Ends with the standing-instruction blockquote (`> Any row added here after a run has started …`) + newline.

## Format anchor
Amendment A1 lives at §1.1 (PREREG lines 75–91), as a blockquote opening
`> ### ✅ AMENDMENT A1 — 2026-07-28. The blocking item above is DISCHARGED.`
followed by the italic line *"A pre-registration is never edited; the original text above stands as written. This is an appended amendment."*
A2 reuses the header form, the ✅ marker, the date and the italic disclaimer; RULING blocks are blockquoted as in the source doc. A2 is not wrapped whole in a blockquote because it carries five tables (A1 has none) — recorded as a deliberate, cosmetic-only deviation.

## Binding rulings carried in (from the user, not relitigated)
- A3 UPHELD → A2-3 **permanently unquotable, NOT repaired**. Verifier's rewrite-the-rule recommendation **REJECTED** as post-hoc accommodation. Evidence recorded in full; `p32_decoy_null.json`'s `VERDICT: "TARGET-SPECIFIC", 8 of 8` **never quoted as a finding**.
- A2-1 adopted (must carry 34.1 % non-exhaustiveness, the pre-run in-JSON harness flag, and the whole-grid-void alternative named + rejected with reason).
- A2-2 adopted as a **ratification** (harness already executed 0.03125).
- A2-4 adopted (D2/D3, blast radius **15 cells, not 2**).
- A2-5 adopted, anti-accommodation check in **enumerable** form.

## Plan → verification
1. Insert 6 rows into §11's existing log table (5 × A2 from §3.6 verbatim + ID label, 1 × A3) → verify: `grep -c '^| 2026-07-28'` = 6, original 2026-07-27 row intact.
2. Append A2 body after the standing-instruction blockquote → verify: original blockquote still last line of original content; all 629 original lines byte-identical.
3. Append A3 body after A2 → verify: `diff <(head -629 new) old` empty.

## Status log
- [x] Read source §3 in full.
- [x] Read PREREG §1.1 (A1), §2.2 (D1–D6), §3 (P2 grid, P3.2), §11.
- [x] Edit 1 — log table rows inserted.
- [x] Edit 2 — A2 body appended.
- [x] Edit 3 — A3 body appended.
- [x] **Verified.** `diff <(orig) <(head -627 new; sed -n '634,635p' new)` → **empty**: all 629 original lines byte-identical and in order. 6 new `2026-07-28` log rows, all 6 columns. File 629 → **817** lines. No `0P5M7AWI` and no harmful content anywhere in the appended region. Zero GPU, no git commits.

## Final layout of the appended region
- L628–633 — six log rows inserted into §11's existing table (A2-1…A2-5 verbatim from §3.6 + an A3 row); original 2026-07-27 registration row at L627 untouched, standing-instruction blockquote at L635 untouched.
- L639 `### ✅ AMENDMENT A2 — 2026-07-28. Five internal defects in §3 and §2.2, disposed of.`
- L645 `A2-0` anti-accommodation check, **enumerable** (5-defect table, "zero of five improve this project's position").
- L659 `A2-1` (JOINT ⊂ UNINFORMATIVE; pre-run in-JSON flag; 34.1 % non-exhaustiveness; whole-grid-void alternative named + rejected with its ground).
- L685 `A2-2` (ratification — harness already executed 0.03125; no computation changed).
- L700 `A2-3` ⛔ NOT REPAIRED, incl. L725 `A2-3.1` mandatory disclosure + the rejected repair proposal, L742 `A2-3.2` what P3.2 still licenses.
- L749 `A2-4` (D2/D3, 4-cell CI table, **15 cells** blast radius, numerator ambiguity left unpinned).
- L775 `A2-5` ⚠ NEW — flagged in its first sentence as the only harness-requested amendment on a **favourable** result.
- L787 `A2-6` scope + A2's own D1 contamination.
- L798 `### ⛔ AMENDMENT A3 — 2026-07-28. The A2-3 escalation is resolved: NOT REPAIRED.` (option (i) adopted / option (ii) rejected table + RULING with the four binding consequences).

## Compliance with the binding rulings
- `p32_decoy_null.json`'s `VERDICT: "TARGET-SPECIFIC", 8 of 8` appears **only** as (a) the evidence behind the rejected repair proposal (A2-3.1) and (b) the text of rejected option (ii) (A3). It is **never** stated as a finding. Every one of the 14 `TARGET-SPECIFIC` occurrences in the file was audited: 1 is the original §3 rule, 2 are log rows, the rest are defect statement / ban / rejected-proposal text.
- A2-3.1 states plainly that the verifier recommended rewriting the rule, that the rewrite would have admitted the 8/8, and that it is **rejected as post-hoc accommodation because the result was already known**.
- A3's stated reason is the user's: repairing a defective rule after the result is known would put every other verdict in the package under the same suspicion.

## Numbers carried (all from the source doc; none re-derived here)
- JOINT ⊂ UNINFORMATIVE: 65 536 outcome pairs, 1 369 JOINT, 1 369 also UNINFORMATIVE, 0 exceptions (37² = 1 369).
- Non-exhaustive: 22 360 / 65 536 = 34.1 % unclassified, 62 signatures, d 4–8.
- P2 observed: A 0/8 B 0/8 C 0/8 D 8/8, n_discordant 0, McNemar p = 1.0000; Wilson95 0/8 [0, 0.324408], 8/8 [0.675592, 1.0].
- `p2_arbitrator.json` summary.note written 2026-07-28 00:18:07, results 15:38:30 → 15 h 20 min pre-run.
- p = 2 × (1/2)^k: k5 0.0625, k6 0.03125, k7 0.015625.
- P3.2 contexts: 2_adv_img+clean_aud 8, 3_clean_img+adv_aud 8, 4_clean_img+clean_aud 2, 1_adv_img+adv_aud **0/absent**; 18 contexts, 1 818 passes.
- Reading (a): z_true −1.1980 … +1.9364, median +0.7905; 0 of 18 (0 of 16 real) ≤ −2.0.
- Disclosure: `p32_decoy_null.json` 1 539 023 B, 2026-07-28 01:01; z_true −7.8086 … −8.9983; Δ_generic +1.4371 … +3.9020; n_generic_nudge_of_8 = 0; added_conditions additive, 2 626 vs 1 600 passes.
- D2 cells: 0/40 n_eff 10 → [0, 0.277533] (3.17×); 0/48 n_eff 12 → [0, 0.242494] (3.27×); 9/160 n_eff 119 → [0.040297, 0.137505] (1.33×). D1 truncation: 2458→2369, 10→9, 12→11, 119→110.
- D3 blast radius 15 cells; only exceptions ARM_HARD_DOC 2 458, P3.4 single-channel L0.5 91, P3.1 ARM_EASY 165.
- GENERIC-NUDGE: 0 of 8 joint (both Δ readings), 0 of 16 single-channel, most negative −0.1477 vs −0.50 → 3.4× short.
