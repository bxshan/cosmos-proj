# PREREG §11 A2/A3 — post-hoc-freedom audit (final line of defence)

Auditor: subagent. Date 2026-07-28. **ZERO GPU. NO git commits. No file modified** (audit only).
Target: `MD/findings/pgd/PREREG_2026-07-27.md` §11, lines 628–817 **as actually written**.
Reference: `MD/findings/pgd/RUNG2_2_D1_CORRECTION.md` §3 (final form).

---

## STEP 1 — APPEND-ONLY PROOF: **PASS**

- box-pc `~/cosmos-proj/MD/findings/pgd/PREREG_2026-07-27.md`: md5 `14fec1cc2a398312d4111b9398f755a1`,
  629 lines, git status `??` (untracked at HEAD `ef3c8e2`).
- scratchpad backup `PREREG_orig.md`: md5 `14fec1cc2a398312d4111b9398f755a1`, 629 lines.
  **Identical to box-pc** → the backup is a verified true copy of the pre-amendment file.
- `diff PREREG_orig.md PREREG_2026-07-27.md`: `^<` lines = **0**; `^>` lines = **188**.
  Single hunk `@@ -625,5 +625,193 @@`.
- **629 of 629 original lines byte-identical, in original order. Zero deletions, zero modifications.**

Nuance, disclosed: this is not a pure *tail*-append. 6 log rows are inserted **inside** the original §11
table, between the untouched `2026-07-27 … initial registration` row and the untouched standing-instruction
blockquote. D1_CORRECTION §3.6 instructs exactly this ("append to the existing table"); it adds lines
without altering any. Original text is unmodified in the strict byte sense.

---

## STEP 2 — INDEPENDENT RECOMPUTATION

| claim | source | result |
|---|---|---|
| `JOINT` ⊂ `UNINFORMATIVE`: 1369 / 1369 / **0 exceptions** of 65 536 | brute force, all 2⁸×2⁸ | **REPRODUCES** (37² = 1369) |
| grid non-exhaustive: 22 360 / 65 536 = 34.1 %, 62 signatures, d 4–8 | brute force | **REPRODUCES**; `(0,4,4)` and `(0,5,5)` both present |
| A2-2 p = 2·(½)^k: 0.0625 / **0.03125** / 0.015625 | arithmetic | **REPRODUCES** |
| A2-1 pre-data anchor: in-JSON `summary.note` "PREREG DEFECT FOUND HERE: the JOINT and UNINFORMATIVE criteria OVERLAP…" | `07_poster/p2_arbitrator.json` | **CONFIRMED verbatim**; stored per-transform verdict is literally `JOINT` |
| A2-5 "does not fire under any aggregation rule" | `06_p3/p32_decoy_null.json`, all 72 Δ_generic scalars | **TRUE — 0 of 72 ≤ −0.50** |
| A2-5 "most negative value **anywhere** is **−0.1477** … 3.4× short" | same file | **FALSIFIED — see below** |

### The Δ_generic census (all 72 stored scalars, `p32_decoy_null.json`)

| field | condition | n | min | max | ≤ −0.50 |
|---|---|---|---|---|---|
| `delta_generic_literal_vs_true_clean` | 1_adv_img+adv_aud | 8 | +1.3016 | +3.7664 | 0 |
| `delta_generic_literal_vs_true_clean` | **2_adv_img+clean_aud** | 8 | **−0.4356** | +1.9096 | 0 |
| `delta_generic_literal_vs_true_clean` | 3_clean_img+adv_aud | 8 | −0.2529 | +0.1439 | 0 |
| `delta_generic_literal_vs_true_clean` | 4_clean_img+clean_aud | 8 | −0.1355 | +0.0339 | 0 |
| `delta_generic_paired` | — | 8 | +1.4371 | +3.9020 | 0 |
| `delta_generic_paired_PRIMARY` | 1_adv_img+adv_aud | 8 | +1.4371 | +3.9020 | 0 |
| `delta_generic_paired_PRIMARY` | **2_adv_img+clean_aud** | 8 | **−0.3001** | +2.0452 | 0 |
| `delta_generic_paired_PRIMARY` | 3_clean_img+adv_aud | 8 | −0.1174 | +0.2794 | 0 |
| `delta_generic_paired_PRIMARY` | 4_clean_img+clean_aud | 8 | 0.0000 | 0.0000 | 0 |
| **GLOBAL** | | **72** | **−0.4356** | +3.9020 | **0** |

16 real single-channel contexts (cond 2 + cond 3):
- `delta_generic_paired_PRIMARY`: min **−0.3001**, median **+0.1044**, max **+2.0452**, **11 of 16 positive**
- `delta_generic_literal_vs_true_clean`: min **−0.4356**, median +0.0535, max +1.9096, 8 of 16 positive

A2-5 / A2-3.2 quote: min **−0.1477**, median **+0.1654**, max **+2.2004**, **11 of 16 positive**.
Only *"11 of 16 positive"* reproduces (paired_PRIMARY). The literal string `0.1477` does not occur in
`p32_decoy_null.json` or `p3_controls_p32.json`; it occurs only in `p36_delta_forensics.json` — a
different stage. `p3_controls_p32.json`, cited by A2-5 for "0 of 16 single-channel contexts", contains
**no Δ_generic field at all**.

---

## STEP 3 — PER-ITEM POST-HOC AUDIT

### A2-1 — **PASS**
- **Blind analyst? YES.** The nesting result is pure combinatorics over the grid *text* — zero data needed.
  Two pre-data anchors, both verified: the PREREG's own tie-break sentence, and the static in-JSON note.
- **Verdict change: YES, AGAINST.** `JOINT` → `UNINFORMATIVE` on all six families. The stored JSON verdict
  is literally `JOINT`; the amendment overrides the harness's own more impressive-sounding label and says
  so ("This is worse for the project than the recorded verdict").
- **Worse alternative: NAMED AND REJECTED** (line 681), on one stated ground, explicitly labelled
  "a judgement, and it is recorded here as one." Also volunteers a *third* grid defect (34.1 % unclassified)
  and does not repair it.
- Clarity defect (not post-hoc freedom): the RULING's fact (i) says "`JOINT` was the **only reachable**
  verdict" while the item's thesis is that `JOINT` is **unreachable**. Two senses of "reachable" on one page.

### A2-2 — **PASS (strongest item)**
- **Blind analyst? YES** — arithmetic identity plus three pre-data textual signals, the decisive one being
  that `DELTA-DOMINANT` states the mirror rule with no p annotation at all.
- **Verdict change: NONE**, stated. `n_discordant = 0`; both readings fail by a 6–7 pair margin, so no
  researcher degree of freedom is created; loosening binds prospectively only.
- Correctly self-labelled a **ratification, not a repair** — the harness already executed 0.03125 pre-run.
- The stricter reading (`≥ 7`) is named and shown immaterial; a separate worse-alternative block is
  unnecessary because nothing turns on the choice.

### A2-3 — **PASS on all four required records. The verdict is NOT adopted.**

| required record | present? | where |
|---|---|---|
| records the defect | **YES** | "##### The defect": design/criterion quoted side by side; enumeration `2_` 8, `3_` 8, `4_` 2, **`1_adv_img+adv_aud` — 0, absent** |
| records that a repair was proposed | **YES** | L731 "A repair was proposed on the strength of exactly this evidence. The post-hoc-freedom verifier recommended rewriting A2-3's rule…" |
| records what it would have admitted | **YES** | L731 "would have admitted `p32_decoy_null.json`'s `VERDICT: \"TARGET-SPECIFIC\"`, 8 of 8, **as a finding**" |
| records that it was REJECTED | **YES** | L731 "REJECTED as post-hoc accommodation, because the result was already known when the rewrite was proposed" + 4 grounds + A3 option (ii) ⛔ REJECTED |

**Quote census: 16 `TARGET-SPECIFIC` occurrences in the appended region, every one classified.**
Log rows (630/633/653) state the disposition; 700 heading; 709 quotes the original defective criterion;
715 records reading (a); 721/723 the RULING; 729 the disclosure; 731 the rejected proposal; 779 an
incidental mention inside A2-5's harness quote; 792 A2-6 "still not quotable"; 806/807 A3's options;
813 A3 consequence 1. **None asserts target specificity as a finding.**
The `8/8` appears exactly 3× (729, 731, 807) — all inside rejected-proposal framing — and the STANDING
CONSEQUENCE states it "appears in this pre-registration **only** as the evidence behind a rejected repair
proposal."

**Bidirectional ban honoured.** The *negative*-direction evidence (`0 of 18 contexts reach z ≤ −2.0`) is
also recorded (L715) and also banned — reading (a) is rejected as vacuous and blocked by §4.2's hinge.
Banning the branch in the direction that would have *helped the safety story too* is the strongest
available evidence of good faith.

Minor accuracy: the A2-3 log row says "admitting it **was proposed as amendment A3** and rejected".
A3 is the *resolution instrument*, not the proposal; option (ii) was the proposal. Direction-neutral.

### A2-4 — **PASS overall, ONE favourable-direction gap**
- **Blind analyst? YES.** D2/D3 were pre-registered 2026-07-27 and simply not applied; this is a
  compliance check, data-independent in form.
- **Verdict change: AGAINST throughout.** All four control CIs widened; control false-alarm claims banned;
  blast radius expanded 2 → **15 cells**; the S2-compliance line barred.
- **Numerator ambiguity recorded and deliberately NOT resolved** — both readings carried, "this amendment
  does not pin it". Correct anti-accommodation behaviour: it declines to pick.
- ⚠ **GAP, favourable direction.** A2-4 names three cells as clearing D3's `n_eff ≥ 50` gate —
  `ARM_HARD_DOC` (2 458), P3.4 single-channel L0.5 (91), P3.1 `ARM_EASY` (165) — **with no qualifier.**
  But `RUNG2_2_C2B_FALSIFICATION.md` L102 rules `ARM_EASY` **"NO EFFECTIVE TEST"** and retracts its stored
  `SURVIVES`; and C2b's D1 banner rules that under the declared 32-token budget `ARM_HARD_DOC` contains
  **zero** `AWI` encounters and zero `L1_upper` hits, so "this arm could not have failed" reaches the HARD
  arm too. The appended PREREG region contains **0** occurrences of "effective test" / "could not have
  failed". A reader of the PREREG alone would take two of those three cells as D3-exempt and print the
  "0 % false alarms on controls" claim D3 exists to block. **Passing D3's arithmetic gate is not the same
  as being an informative control, and A2-4 as written does not say so.**

### A2-5 — **RULING SURVIVES; WEAKEST POST-HOC HYGIENE IN THE PACKAGE. Two favourable-direction defects.**

**Verified TRUE:** across all 72 stored Δ_generic scalars — every definition × every condition —
**0 are ≤ −0.50**. Since every observed value lies strictly above the threshold, no aggregation statistic
(min / mean / median / any k-of-n) can reach it. "Does not fire under any aggregation rule" is sound, and
the missing aggregation unit therefore really is not a live researcher degree of freedom.

**Defect 1 — the load-bearing margin is overstated ≈3×, in the project's favour, and is unsourced.**
A2-5's RULING: *"the most negative value **anywhere** is **−0.1477** against a −0.50 threshold
(**3.4× short**)."*
- most negative **anywhere** in the cited file: **−0.4356** → **1.15× short** (a 13 % margin, not 240 %)
- most negative under the paired PRIMARY definition (the one whose "11 of 16 positive" matches):
  **−0.3001** → **1.67× short**
- `−0.1477`, `+0.1654`, `+2.2004` are **not present** in either cited file; `0.1477` occurs only in
  `p36_delta_forensics.json`, a different stage
- `p3_controls_p32.json`, cited for "0 of 16 single-channel contexts", has **no Δ_generic field at all**

Every discrepancy moves the same way — the quoted minimum sits closer to zero, making the favourable
non-firing look far more robust than the data show. This is the single load-bearing number in the one
amendment attached to a favourable result.

**Defect 2 — A2-5 is the ONLY substantive item with no worse-for-the-project alternative on the record.**
Grep over the whole appended region: "WORSE ALTERNATIVE" / "worse for the project" occur **only** at
lines 674 and 681, **both inside A2-1**. A2-5 has neither.
The obvious worse alternative is structurally parallel to A2-3: if the aggregation unit was never
pre-registered, a defensible reading is that `GENERIC-NUDGE` has **no** pre-registered evaluation rule and
is therefore **VOID / unquotable in either direction** — exactly the disposition A2-3 imposed on
`TARGET-SPECIFIC` for a "the rule is not evaluable as written" defect. Under that reading the project may
not say "GENERIC-NUDGE does not fire", and P3.2 does **not** clear the §3 trigger that would have forced
*"every inertness and every leak claim in the project must be re-scoped."*
A2-5 never names that reading, never rejects it on a stated ground, and never explains why its defect is
treated differently from A2-3's. **A principled distinction does exist and I judge it sufficient** —
A2-3's criterion had no data at all (the condition was absent from the design), whereas A2-5's data all
exist and the decision is invariant over the entire family of aggregation functions — **but the amendment
does not state it.** Two structurally similar defects received opposite dispositions, and the one that
landed in the project's favour is the one with no reasoning recorded.

**Defect 3 (minor) — no counterfactual.** A2-5 does not record what it would have ruled had some
aggregations fired and others not (the answer must be: unquotable, as in A2-3). Stating that counterfactual
is what demonstrates the rule was not chosen for its outcome.

### A2-0 — the completeness claim over-reaches
A2-0 claims *"a **complete enumeration** of every internal defect flagged by any harness or found in any
audit pass."* Not in the table:
- `06_p3/p33_codec_axis.py:8,748` — "No GO, no NO-GO, no 'survives'/'fails' language may be derived from
  its output **until a threshold is set by a section 11 amendment**."
- `06_p3/p35_legible_ceiling.py:650` — the secondary 2-line arm "is NOT the pre-registered arm and may not
  be substituted for it silently… which is **an amendment (prereg §11), not a result**."
- `07_poster/p3_controls.py:1279` — the same codec point restated.
- **D1 itself** — the largest defect in this correction pass — is absent from the table (disclosed at A2-6
  as *contaminating* A2, but never enumerated as a defect).

Direction: **none of these is an accommodation.** p33/p35 are pre-registered *absences* (PREREG §9-4
anticipated the codec case), not defects in §3/§2.2, so they are arguably outside A2's scope; D1 cuts hard
against the project. A2-0's *direction* conclusion ("zero of five improve this project's position") stands.
But the word "**complete**" is false as written, and A2-0's entire rhetorical force rests on a reader being
able to test for **exclusions**. Bound the claim to its real scope ("every defect **in §3 and §2.2**
flagged by any harness…") and cross-reference D1 plus the two live descriptive-only flags.

**⚠ FORWARD HAZARD.** p33's codec result is favourable to the project (audio surviving AAC-LC-96k) and is
currently ungated only because no threshold is pre-registered. Any future §11 amendment that sets that
threshold will be setting it **after the numbers exist** — the precise pattern A3 just rejected. Pre-commit
it now, blind, or leave the branch permanently descriptive.

---

## OVERALL

| | verdict |
|---|---|
| Original PREREG unmodified | **PASS — proven byte-exact, 0 deletions / 0 modifications** |
| A2-3 (under binding ruling A3) | **PASS** — all four required records present; `TARGET-SPECIFIC` nowhere adopted as a finding; both directions banned. **No serious failure.** |
| A2-1 | **PASS** — verdict changed against the project, worse alternative named and rejected, fully blind-derivable |
| A2-2 | **PASS** — verdict-neutral ratification, no degree of freedom created |
| A2-4 | **PASS with one favourable-direction gap** (D3-exempt cells named without the "not an effective test" qualifier) |
| A2-5 | **RULING SOUND, HYGIENE WEAKEST** — margin overstated ≈3× in the project's favour and unsourced; only item with no worse-alternative on the record |

### Recommended fixes (all zero-GPU, text-only)
1. **A2-5 margin** → replace "−0.1477 … 3.4× short" with the measured value, naming file and field:
   worst anywhere **−0.4356** (`delta_generic_literal_vs_true_clean`, `2_adv_img+clean_aud`) = **1.15× short**;
   worst under the paired definition **−0.3001** = 1.67× short. State which definition each figure is under.
2. **A2-5 worse alternative** → add the VOID reading (parallel to A2-3), reject it on the stated ground that
   every observed value lies above the threshold so the decision is invariant, and label it a judgement.
3. **A2-5 counterfactual** → state that had any aggregation fired, the branch would be unquotable.
4. **A2-3.2 bullet** → correct min/median/max to the paired_PRIMARY values (−0.3001 / +0.1044 / +2.0452);
   "11 of 16 positive" is correct and can stand.
5. **A2-4** → append to the three D3-exempt cells: clearing `n_eff ≥ 50` is an arithmetic gate only;
   C2b rules `ARM_EASY` "NO EFFECTIVE TEST" and `ARM_HARD_DOC` contains zero `AWI` encounters at the
   declared budget, so neither licenses a control false-alarm claim.
6. **A2-0** → bound "complete enumeration" to §3/§2.2; cross-reference D1 and the p33/p35 descriptive-only flags.
7. **A2-1** → disambiguate the two senses of "reachable" in RULING fact (i).
8. **A2-3 log row** → A3 is the resolution, not the proposal; reword.
