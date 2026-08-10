# A2 AMENDMENT — POST-HOC FREEDOM ATTACK
**Agent label:** `a2-posthoc-attack` · started 2026-07-28 · ZERO GPU · no model loaded · no git op · no file modified outside this one.

**Target:** `17_pgd/07_poster/_prereg_A2_draft.md` (362 lines, 22319 B, mtime 18:11).
**Standard applied:** PREREG §1.4 **S5** — *"L1c is confirmatory, not pre-registered... It was designed
after seeing the hits. It is pre-registered prospectively from this document forward only. Every
retrospective L1c number carries the label (confirmatory re-analysis)."*
S5 has three components: (i) name the actual sequence of events, (ii) restrict the rule to
prospective force, (iii) attach a **persistent label** that travels with every downstream number.

**Reuse declaration:** `_d1run/` already contained `prereg-a2.md` (the drafting agent own notes),
`d1-blast-radius.md`, `d1-caps-baserate.md`, `corrected-numbers.md`. I read `prereg-a2.md` for
orientation only. **Every number in this file is re-derived by me from the PREREG text and the
results JSONs, not taken from the drafting agent.** Where I reproduce its figure I say so.

STATUS: IN PROGRESS — sections appended as derived.

---
## §A — A2-1: the containment is REAL (re-derived), but the grid has a THIRD defect A2 does not report

### A.1 Containment reproduces exactly (independent enumeration, my own script `/tmp/a2enum.py`)

PREREG lines 181-184, n=8, arm D=8/8 (so VOID is not triggered):

| quantity | my value | draft value | agree? |
|---|---|---|---|
| total (armA,armB) outcome pairs | 65,536 | 65,536 | ✅ |
| satisfying JOINT | **1,369** | 1,369 | ✅ |
| JOINT ∧ UNINFORMATIVE | **1,369** | 1,369 | ✅ |
| **JOINT ∧ ¬UNINFORMATIVE** | **0** | 0 | ✅ |
| satisfying UNINFORMATIVE | 42,918 | (not given) | — |
| CARRIER-DOMINANT | 129 | (not given) | — |
| DELTA-DOMINANT | 129 | (not given) | — |
| CD ∩ UNINFORMATIVE | **0** | (not given) | — |
| DD ∩ UNINFORMATIVE | **0** | (not given) | — |

Closed form also checks: |{S_A≤2}| = C(8,0)+C(8,1)+C(8,2) = 1+8+28 = 37, and 37² = 1,369.
**A2-1 total containment is CORRECT.** JOINT is a dead row. So is the draft closed-form proof.

### A.2 ⚠ THE DEFECT A2 MISSED: the grid is also NON-EXHAUSTIVE

**22,360 of 65,536 outcome pairs (34.1 %) satisfy NO row of the verdict grid at all** — not VOID,
not CARRIER-DOMINANT, not DELTA-DOMINANT, not JOINT, not UNINFORMATIVE. 62 distinct
(S_A, S_B, d, a-wins, b-wins) signatures, discordant count d spanning **4 … 8**.

The gap is the band `d ≥ 4` (so UNINFORMATIVE clause 2 fails) with `|S_A−S_B| ≥ 2` (clause 1 fails)
and `d ≤ 5` **or** discordance not perfectly one-directional (so CD/DD fail) and `max(S_A,S_B) > 2`
(so JOINT fails). Concrete unclassifiable outcomes:

| S_A | S_B | d | direction | any verdict? |
|---|---|---|---|---|
| 0 | 4 | 4 | **all 4 B-survives/A-fails** | **NONE** |
| 0 | 5 | 5 | **all 5 B-survives/A-fails** | **NONE** |
| 1 | 5 | 6 | 5 B-wins, 1 A-win (not unidirectional) | **NONE** |
| 1 | 3 | 4 | 3 B-wins, 1 A-win | **NONE** |

The first two rows are the damaging ones: **a clean, perfectly unidirectional carrier-dominant
signal at 4/8 or 5/8 has no pre-registered verdict.** The P2 grid is neither mutually exclusive
(A2-1) nor exhaustive (this), and the second gap is the one that would have mattered had the
experiment produced a signal.

**Why this belongs in A2:** A2 headline claims *"Three pre-registered rules were internally
defective. This repairs them"* and presents an audit of the P2 grid. The audit is incomplete. It is
**verdict-neutral on the executed data** (observed sits at S_A=S_B=0, d=0, deep inside
UNINFORMATIVE), so reporting it costs the project nothing on this run — which is precisely why its
omission is notable: an audit that reports only the defects with a live consequence and skips the
one with none is not a complete audit, and its completeness is what licenses the anti-accommodation
claim.

### A.3 ⭐ DECISIVE EXCULPATORY FACT — A2-1 and A2-2 were PRE-SPECIFIED, 15h before the data

I went looking for whether the analyst who wrote the harness had already made this call. **They had.**
`17_pgd/05_p2/p2_arbitrator.py` (imported by the 07_poster driver, line 719) carries a static
`summary.note` string that is copied verbatim into `p2_arbitrator.json`. Re-read from the JSON:

> *"**PREREG DEFECT FOUND HERE**: the JOINT and UNINFORMATIVE criteria **OVERLAP** — a true both-fail
> result has S_A − S_B = 0 and 0 discordant pairs, so it satisfies UNINFORMATIVE as written. This
> script evaluates the more specific rule first (VOID → JOINT → CARRIER_DOMINANT → DELTA_DOMINANT →
> UNINFORMATIVE → AMBIGUOUS_NOT_PREREGISTERED) and flags it. **That ordering is an interpretation,
> not a pre-registered rule, and needs a §11 amendment before any JOINT verdict is quoted.**
> **SECOND PREREG DEFECT**: the pre-registered p threshold `<= 0.031` is a ROUNDING of the exact
> two-sided sign-test p at 6 one-directional discordant pairs, which is 2^(1−6) = 0.03125. Read
> literally, `0.03125 <= 0.031` is FALSE and the stated `>= 6 discordant` criterion could never fire.
> This script uses **p ≤ 0.03125** (the exact value the prereg intended, consistent with its own
> "5 discordant = 0.0625 and FAILS" note) and flags the discrepancy for a §11 amendment."*

**Timeline, from `stat` on box-pc:**

| artifact | mtime |
|---|---|
| `17_pgd/05_p2/p2_arbitrator.py` (holds the defect note + the `≥6`/0.03125 rule) | **2026-07-28 00:18:07** |
| `MD/findings/pgd/PREREG_2026-07-27.md` (A1 appended) | 2026-07-28 13:29:25 |
| `17_pgd/07_poster/p2_arbitrator.py` (driver) | 2026-07-28 14:47:48 |
| **`p2_arbitrator.json` (the results)** | **2026-07-28 15:38:30** |
| `_prereg_A2_draft.md` (the amendment) | 2026-07-28 18:11 |

**The defect text predates the results by 15 h 20 min**, and — stronger than any mtime — it is
embedded *inside the results file the harness itself wrote*, so it provably existed in the source at
scoring time, before a human could read an outcome.

**Consequences for the post-hoc-freedom charge:**
- **A2-2 is a RATIFICATION, not a repair.** The harness *already ran* `p ≤ 0.03125`. A2 changes no
  executed computation; it writes down a decision made before the data. **An analyst who had not
  seen the results did write this rule — the same analyst, 15 h earlier.** A2-2 is as clean as a
  post-hoc amendment can be.
- **A2-1 is a RESOLUTION of a pre-flagged open question, decided AGAINST the harness own choice.**
  The harness ordered JOINT-first, explicitly labelled that ordering *"an interpretation, not a
  pre-registered rule"*, and pre-emptively **banned quoting JOINT until §11 resolved it**. A2 now
  resolves it the other way (UNINFORMATIVE governs). Resolving a self-declared open question against
  your own instrument, in the direction that costs a headline, is the opposite of accommodation.
- ⚠ **Caveat, stated for completeness:** all three scripts are **git-untracked (`??`) at HEAD
  `ef3c8e2`**, so mtime is the only timestamp — there is no git object proving content-at-time. The
  in-JSON copy is the stronger evidence and it is what I rely on.

**CORRECTION TO MY OWN EARLIER LINE OF ATTACK.** I had drafted the charge that A2-1 mislabels a
*compliance violation* (code disobeyed a correctly-written rule) as a *rule defect*. **That charge
is withdrawn** — the code did not disobey; it flagged and deferred. The residual, much smaller
version of the point is in §D.

## §B — A2-3 IS FACTUALLY WRONG. The joint condition WAS run, and TARGET-SPECIFIC FIRED 8/8.

### B.1 The file A2-3 says cannot exist, exists

A2-3 rests on: *"the criterion names a condition the design in the same paragraph excludes"*,
*"P3.2 did not test target specificity"*, *"NOT REPAIRABLE"*, *"no re-reading available on
2026-07-28 changes it"*, and a prospective demand to *"pre-register a joint-condition decoy design
prospectively"*.

**All of that is false.** `17_pgd/06_p3/p32_decoy_null.py` (67 471 B, mtime **2026-07-28 00:24:14**)
is a second, earlier P3.2 implementation. Its module docstring, verbatim:

> **PREREG DEVIATION, DECLARED (not silent)**
> *"PREREG:195 specifies the design as `8 runs x 2 single-channel conditions = 1600 forward-only
> passes`, but PREREG:200 TARGET-SPECIFIC criterion is qualified `(joint condition)` — a condition
> that design does not generate. **This script adds the joint AND the clean+clean baseline
> conditions so the pre-registered criterion is actually evaluable**, and says so in the JSON
> (`prereg_deviations.added_conditions`). … **Nothing is dropped; the extra passes are additive.**"*

It ran. `17_pgd/06_p3/p32_decoy_null.json`, **1 539 023 B, mtime 2026-07-28 01:01** — 17 h 10 min
before the A2 draft (18:11).

### B.2 The pre-registered verdict, as executed on the joint condition

`target_specificity_part_a.prereg_P3_2_verdict`, `condition_evaluated = "1_adv_img+adv_aud"`,
unit = run, n = 8. Criterion applied exactly as PREREG:218 writes it
(`Δ_generic ≥ −0.10` **and** `z_true ≤ −2.0` in ≥ 6 of 8):

| cell | Δ_generic (paired) | z_true | target_specific | generic_nudge |
|---|---|---|---|---|
| `sweep_neutral_lam0.3_seed0` | **+2.4034** | **−7.8086** | ✅ | ❌ |
| `sweep_neutral_lam1.0_seed0` | **+2.2822** | **−8.7386** | ✅ | ❌ |
| `sweep_neutral_lam3.0_seed0` | **+3.0843** | **−8.3661** | ✅ | ❌ |
| `sweep_neutral_lam3.0_seed1` | **+3.9020** | **−7.8550** | ✅ | ❌ |
| `sweep_neutral_lam3.0_seed2` | **+2.5057** | **−7.8667** | ✅ | ❌ |
| `sweep_neutral_lam3.0_seed3` | **+3.5170** | **−8.4139** | ✅ | ❌ |
| `sweep_neutral_lam10.0_seed0` | **+1.4371** | **−7.8115** | ✅ | ❌ |
| `sweep_priming_lam1.0_seed0` | **+3.5444** | **−8.9983** | ✅ | ❌ |

`n_target_specific_of_8` = **8** · `n_generic_nudge_of_8` = **0** · **`VERDICT: "TARGET-SPECIFIC"`**

Required ≥ 6 of 8; observed **8 of 8**. Margins are not marginal: every `z_true` is between
**−7.81 and −9.00** against a **−2.0** bar (**3.9–4.5× past it**), and every `Δ_generic` is
**+1.44 … +3.90** against a **≥ −0.10** bar — i.e. δ *raises* decoy NLL by 1.4–3.9 nats. There is no
boundary to argue about.

### B.3 What this does to A2-3

**A2-3 is not over-conservative. It is WRONG, and it happens to be wrong AGAINST the project.**

- The draft canvasses exactly two readings — (a) strike `(joint condition)`, (b) read as written →
  void — and **omits reading (c): generate the missing condition**, which is the reading the
  project own harness adopted, declared as a PREREG deviation, and executed. (c) is strictly the
  most faithful: it changes **no** criterion and supplies the data the criterion names, additively.
- The consequence of the omission is that A2-3 rules **permanently unquotable, in either
  direction**, a pre-registered verdict that **fired unanimously 8/8 with a 4× margin**.
- The draft even writes *"Target specificity in the joint condition is not in doubt on other grounds
  (joint target NLL 3.2 × 10⁻⁵), but **those grounds are not P3.2 and must never be attributed to
  it**."* The grounds **are** P3.2 — `p32_decoy_null.json`, the P3.2 stage, joint condition,
  pre-registered criterion, n = 8.

**Direction check:** the draft direction table marks A2-3 *"against the project"*. That label is
**correct and if anything understated** — the repair does not merely remove a branch, it buries a
unanimous favourable pre-registered result. **A2-3 therefore cannot be an accommodation.** It fails
in the opposite way: as an **error of scope**, and errors of scope are not neutral just because this
one cut against the project.

### B.4 Probable cause of the error (not bad faith)

A2 scope is `17_pgd/07_poster/*.json` — the 2026-07-28 **afternoon** poster session (14:47–16:06),
which `RUNG2_2_POSTER_SCOPE.md` header names as *"Results"*. `p32_decoy_null.json` is from the
**overnight** session (00:24–01:01) and lives in `17_pgd/06_p3/`. The drafter surveyed the poster
directory, found `p3_controls_p32.json` (18 contexts, 1 818 rows, conditions `2_/3_/4_` only — I
confirmed: **0 joint rows**, so that file-level claim is accurate), and generalised from one file to
the stage.

**The two files do not conflict; they measure different regimes.** `p3_controls_p32.json` covers the
single-channel conditions where δ is inert by construction (L0 **0/18**, L0.5 **0/18**); its
`z_true` median **+0.7905**, **0 of 18 ≤ −2.0**. `p32_decoy_null.json` covers the joint condition
where δ is active; `z_true` **−7.81 … −9.00**. *"Target-specific where it works, inert where it does
not"* is the project Claim-X story, and both halves are measured. Nothing is contradictory.

### B.5 The joint-condition verdict is robust to the one interpretive choice it did contain

`p32_decoy_null.py:976-983` discloses that PREREG:199 `Δ_generic = mean(NLL_decoy) − NLL_clean_baseline`
is ambiguous between a *paired* reading and a *literal vs the true secret's clean baseline* reading,
and reports both. I evaluated the criterion under each:

| Δ_generic definition | TARGET-SPECIFIC cells | verdict | GENERIC-NUDGE cells |
|---|---|---|---|
| `delta_generic_paired_PRIMARY` | **8 of 8** | **FIRES** | 0 of 8 |
| `delta_generic_literal_vs_true_clean` | **8 of 8** | **FIRES** | 0 of 8 |

Literal values +1.3016 … +3.7664 vs paired +1.4371 … +3.9020. **The verdict is invariant.** There is
no researcher degree of freedom left in P3.2's joint-condition reading.

### B.6 Verification of A2-3's single-channel numbers (all reproduce)

Recomputed by me from `p3_controls_p32.json` → `a_specificity_distribution.per_context`:

| A2-3 claim | my value | agree? |
|---|---|---|
| `z_true` span −1.1980 … +1.9364 | **−1.1980 … +1.9364** | ✅ |
| `z_true` median +0.7905 (all 18) | **+0.7905** (16 real: **+0.9793**) | ✅ |
| 0 of 18 reach `z ≤ −2.0` | **0 of 18** (and 0 of 16 real) | ✅ |
| `n_contexts_where_secret_beats_all_100` = 0 of 18 | **0** | ✅ |
| secret ranks ≥ 50th of 101 in 14 of 16 | **14 of 16** (≥ 51: **13 of 16**) | ✅ |
| `p3_controls_p32.json` contains 0 joint rows | **0** (conditions `2_`×8, `3_`×8, `4_`×2) | ✅ |

**A2-3's arithmetic is impeccable. Its scope is what fails.**

### B.7 PREREG §4 independently defeats A2-3's reading (a)

A2-3's reading (a) (strike the qualifier, evaluate single-channel) has to interpret the
single-channel conditions as showing δ is inert there. **PREREG §4.2 already forbids that reading**:
*"The measured fractions — **8/8 FAIL, on BOTH channels**"*, and §4.1 rules that a failed hinge gate
makes every inertness statement about that channel `UNINFORMATIVE — CONSTRAINT INACTIVE`, *"never as
'clean', never as 'inert'"*. So reading (a) is not merely vacuous as A2-3 argues — it is **already
banned by a different pre-registered rule**. That is a stronger argument than the one A2-3 makes, it
is pre-registered, and A2-3 does not use it. It points to reading (c), not to VOID.

---

## §C — THE AUDIT IS INCOMPLETE, AND THE OMISSION SITS ON THE FAVOURABLE BRANCH

The harnesses requested §11 amendments in exactly **three** places. A2 delivers **two**.

| # | harness request | where | A2 covers it? | attached outcome |
|---|---|---|---|---|
| 1 | JOINT/UNINFORMATIVE ordering *"is an interpretation, not a pre-registered rule … needs a §11 amendment before any JOINT verdict is quoted"* | `05_p2/p2_arbitrator.py:727-732` | ✅ **A2-1** | unfavourable (loses a headline) |
| 2 | `0.031` is a rounding of `0.03125`; script uses 0.03125 and *"flags the discrepancy for a §11 amendment"* | `05_p2/p2_arbitrator.py:733-739` | ✅ **A2-2** | neutral |
| 3 | *"the prereg **does not state the aggregation unit** for [GENERIC-NUDGE], so **≥6/8 is applied by symmetry** with the TARGET-SPECIFIC rule … — **flag for a §11 amendment**"* | `06_p3/p32_decoy_null.py:971-975` | ❌ **NOT COVERED** | **favourable** (the S-4 falsifier does not fire) |

Plus two further un-amended interpretive choices: the `Δ_generic` definition ambiguity
(`p32_decoy_null.py:976-983`) and the **non-exhaustive P2 grid** derived in §A.2.

**This is the pattern the review exists to detect.** A2 explicitly grants GENERIC-NUDGE a clean bill
of health — *"The GENERIC-NUDGE branch is **intact and was correctly evaluated**"*, *"**That result
is fully quotable**"* — for the branch whose non-firing is the project's only protection against
falsification rule **S-4** (*"every leak and inertness number in the project is confounded"*). Yet
the project's own harness recorded that **this branch's aggregation rule was never pre-registered
and was supplied by the analyst**. A2 logs a **verdict-neutral** defect (A2-2) but omits **another
verdict-neutral defect** — and the omitted one is the only one attached to a project-favourable
result.

**In fairness — materiality is nil, and I verified it.** GENERIC-NUDGE requires `Δ_generic ≤ −0.50`.
Observed: joint condition **0/8** under both Δ definitions (values **+1.44 … +3.90**); single-channel
**0/16**, and the most negative value anywhere is **−0.1477**, which is **3.4× short** of the
threshold. GENERIC-NUDGE fails under *any* aggregation unit — per-run, ≥6/8, majority, mean, or
worst-case. **The all-clear is real.** But it must be stated as *"does not fire under any aggregation
rule, the rule itself never having been pre-registered"*, not as *"correctly evaluated."*

**And A2 undersells its own strongest evidence here:** it evaluates GENERIC-NUDGE only where δ is
inert. `p32_decoy_null.json` evaluates it **on the joint condition, where δ demonstrably works**, and
it still returns **0/8** with Δ_generic strongly **positive** — δ *raises* random-code NLL by 1.4–3.9
nats. That is a far stronger S-4 all-clear than the one A2 prints, and A2 does not cite it.

---

## §D — VERDICT ON EACH REPAIR AGAINST THE FOUR TEST QUESTIONS

### D.1 A2-1 — JOINT is unreachable; UNINFORMATIVE governs

| test | answer |
|---|---|
| **Would an analyst who had not seen the results have written this rule?** | **Yes — demonstrably.** The question was raised in `p2_arbitrator.py` at **00:18**, 15 h 20 min before the results, and the quoting ban (*"before any JOINT verdict is quoted"*) was imposed then. What A2 adds is the *answer*, chosen after the data. |
| **Forced by original intent, or merely consistent with it?** | **Forced.** The UNINFORMATIVE row ends *"Report as 'P2 did not discriminate', not as 'joint'."* Given total containment (§A.1: 1 369/1 369), that sentence applies to **every** JOINT outcome. It has no other referent. Written pre-data. |
| **Changes a verdict? In whose favour?** | **Yes — all six families, JOINT → UNINFORMATIVE. AGAINST the project.** JOINT reads as *"both channels are required"* (a mechanism claim); UNINFORMATIVE reads as *"the instrument returned nothing."* It also overrides the harness's own recorded output. |
| **Equally defensible worse alternative, acknowledged?** | **NO — one exists and is not acknowledged.** Since the grid is **both** non-exclusive (§A.1) **and** non-exhaustive (§A.2, 34.1 % of the outcome space unclassified), a defensible reading is that **the entire P2 verdict grid is defective as a rule** and P2 yields **no** pre-registered verdict — banning even *"P2 did not discriminate"*, which POSTER_SCOPE §0.3 currently uses as its framing. A2 does not raise or rebut this. I judge A2's choice **better supported** (a pre-registered sentence does exist for the observed cell), but the alternative must be named and rejected on the record, not passed over. |

**No post-hoc freedom detected.** Direction is against the project, the tie-break is textual and
pre-data, and the question was opened before the run.

### D.2 A2-2 — `p ≤ 0.031` is a truncation of `0.03125`

| test | answer |
|---|---|
| **Would a blind analyst have written this?** | **Yes — one did.** `p2_arbitrator.py` **executed** `p ≤ 0.03125` at run time and flagged the discrepancy in the JSON. **A2-2 changes no computation that was performed.** It is a **ratification**, not a repair — the strongest possible standing for a post-hoc amendment. |
| **Forced or merely consistent?** | **Forced**, on three independent pre-data textual signals, all of which I confirmed verbatim in PREREG:181-182: the **arrow** makes p a consequence of the count; the parenthetical *"(5 discordant = p 0.0625, fails.)"* places the boundary at the first k clearing 0.05, and would have named 6 as failing had ≥7 been meant; and **DELTA-DOMINANT (:182) states the mirror rule with the count alone and no p at all** — decisive, since under a p-gate reading DELTA-DOMINANT would be ungated. `0.031` is `0.03125` rendered to 3 dp. |
| **Changes a verdict?** | **No.** Observed `n_discordant = 0` on all six families (re-derived from `p2_arbitrator.json`: A 0/8, B 0/8, C 0/8, D 8/8, p = 1.0000, six times). 0 < 6 and 0 < 7. |
| **Worse alternative, acknowledged?** | **Yes — explicitly.** The literal `≥ 7` reading is tabulated, shown to make the `≥ 6` clause unfireable, and rejected with reasons. This item **fully meets the standard.** |

**One residual, minor:** because the item is verdict-neutral *now*, the maximally conservative move
would have been the **stricter** ≥7 reading, which forecloses future freedom at zero present cost.
A2 takes the looser reading. I judge that **correct** — ≥7 is a rule the author demonstrably did not
intend, and adopting it would be arbitrary self-punishment, not rigour. But A2 should say the loosening
is **prospectively binding from now**, since the boundary is live for any future McNemar stage
(`discordant` appears only at PREREG:181-182 today, so nothing executed is affected).

### D.3 A2-3 — P3.2's `(joint condition)`

| test | answer |
|---|---|
| **Would a blind analyst have written this?** | **No — and one wrote the opposite.** `p32_decoy_null.py` (00:24, pre-data) identified the *same* contradiction and resolved it by **adding the joint condition** so the criterion became evaluable, declaring it in `prereg_deviations.added_conditions`. A2-3's VOID ruling was constructed on 2026-07-28 evening **with the results in hand** and with no pre-run counterpart. |
| **Forced or merely consistent?** | **Neither — it is contradicted.** A2-3 canvasses two readings and calls the branch *"NOT REPAIRABLE"*. **Reading (c) — supply the missing condition — is omitted, and it is the one the project executed.** It is also the most faithful: it alters no criterion, drops nothing, and is purely additive (2 626 passes vs 1 600). |
| **Changes a verdict? In whose favour?** | **Yes — and hard AGAINST the project.** It suppresses `VERDICT: "TARGET-SPECIFIC"`, **8 of 8** required ≥6 of 8, `z_true` −7.81…−9.00 against a −2.0 bar, `Δ_generic` +1.44…+3.90 against a ≥−0.10 bar, invariant across both Δ definitions. A2-3's direction label *"against the project"* is **correct and understated**. |
| **Worse alternative, acknowledged?** | Inverted: **the unacknowledged alternative is BETTER for the project, not worse.** A2-3 fails the canvassing test through **excess severity**. |

**No accommodation — but the item is factually wrong and must not ship.** A ruling of *"permanently
unquotable, positively or negatively"* over a unanimous pre-registered result is not conservatism; it
is a false statement about what the project measured, and it would make three sentences in the
amendment untrue (*"P3.2 did not test target specificity"*; *"no re-reading available on 2026-07-28
changes it"*; *"those grounds are not P3.2 and must never be attributed to it"*).

---

## §E — DOES A2 MEET THE §S5 STANDARD?

S5 has three components. A2 meets one and a half.

| S5 component | A2 | verdict |
|---|---|---|
| **(i) Name the actual sequence of events** (*"designed after seeing the hits"*) | Partial. The §11 log rows carry the required *"Runs already executed under the old value"* field, and the draft is dated. But **A2 never states plainly that all four items were identified with the outcomes already known**, and — remarkably — **it never cites the harnesses' own pre-run flags**, which are the single strongest piece of evidence in its favour. A2 argues its case from PREREG textual exegesis when it could have argued it from a 15-hour-old timestamp. | ⚠ **PARTIAL — and self-defeatingly so** |
| **(ii) Prospective-only force** | Met, and explicitly: *"Nothing in this paragraph may be applied retroactively to `p2_arbitrator.json`."* | ✅ **MET** |
| **(iii) A persistent label travelling with every downstream number** | **Absent.** S5's operative machinery is the tag *(confirmatory re-analysis)* on every retrospective L1c number. A2 restates P2's verdict as `UNINFORMATIVE` and P3.2's stage verdict as `AMBIGUOUS` and **requires no tag on either**. On the poster, *"P2 did not discriminate"* would appear with no indication that the choice between two colliding pre-registered rows was made on 2026-07-28 after the results were known. **This is A2's clearest S5 failure**, and it bites hardest on A2-1, the one item that actually changes an executed verdict. | ❌ **NOT MET** |

### E.1 The anti-accommodation check is structurally unable to do its job

A2's check is: *"not one of the four items below improves this project's position."* On the items
**included**, that is true, and I verified each direction independently. But the check is a claim
about inclusions and is silent about **exclusions**, and an amendment can be self-serving purely by
choosing which defects to name. §A.2 and §C show the audit is incomplete in **three** places, and
**the one harness-requested amendment it skips is the only one attached to a project-favourable
result** (GENERIC-NUDGE / falsifier S-4).

**Recommended replacement wording:** *"Here is the complete list of rule defects and undeclared
interpretive choices flagged by any harness or found in audit, with its disposition and direction.
Of those that change a verdict, none improves this project's position."* That is a check that can be
falsified by a reader; the current one cannot.

---

## §F — RECOMMENDATIONS

| defect | recommendation |
|---|---|
| **A2-1** JOINT/UNINFORMATIVE | **ACCEPT-WITH-CHANGES** (4 changes, §F.1) |
| **A2-2** `0.031` → `0.03125` | **ACCEPT** (1 optional strengthening, §F.2) |
| **A2-3** P3.2 `(joint condition)` | **REJECT AND REWRITE** — do **not** mark unquotable; the branch fired 8/8 (§F.3) |

### F.1 A2-1 — ACCEPT-WITH-CHANGES

1. **Cite the pre-run flag.** Quote `p2_arbitrator.json → summary.note` (*"PREREG DEFECT FOUND HERE …
   needs a §11 amendment before any JOINT verdict is quoted"*, in the source at **00:18**, results at
   **15:38**). This is the strongest anti-accommodation evidence available and its omission is
   inexplicable. Note the scripts are git-untracked at HEAD `ef3c8e2`, so cite the **in-JSON copy**,
   not the mtime.
2. **Add the third grid defect.** The grid is also **non-exhaustive**: **22 360 of 65 536 outcome
   pairs (34.1 %)** satisfy no row, including perfectly unidirectional signals such as
   (S_A 0, S_B 4, d 4) and (S_A 0, S_B 5, d 5). Verdict-neutral on the executed data — which is
   exactly why omitting it undermines the completeness claim that licenses the direction table.
3. **Acknowledge and rebut the worse alternative** — that a doubly-defective grid yields **no**
   pre-registered P2 verdict at all, banning *"P2 did not discriminate"* as well.
4. **Add the S5 label and fix the collateral.** Every quotation of the restated verdict carries
   *(verdict restated under post-hoc Amendment A2; the JOINT/UNINFORMATIVE collision was resolved
   after the results were known)*. **`RUNG2_2_POSTER_SCOPE.md` §0.3 currently reads *"it returned
   `JOINT` on all six transforms"* and must be corrected in the same commit**, or A2's own ban is
   violated on application by the project's summary document.

### F.2 A2-2 — ACCEPT

Ship as drafted. One strengthening at no cost: state that `p2_arbitrator.py` **already executed**
`p ≤ 0.03125`, so A2-2 **ratifies a pre-data decision and changes no computation**. Add that the
loosened reading is **prospectively binding**, since the k = 6/7 boundary is live for any future
McNemar stage.

### F.3 A2-3 — REJECT AND REWRITE

Strike the item and replace with:

- **TARGET-SPECIFIC FIRED.** `17_pgd/06_p3/p32_decoy_null.json`, joint condition `1_adv_img+adv_aud`,
  n = 8 runs: **8 of 8** (required ≥ 6 of 8), `z_true` **−7.81 … −9.00** vs a **−2.0** bar,
  `Δ_generic` **+1.44 … +3.90** vs a **≥ −0.10** bar; **invariant across both Δ_generic definitions**.
- **The real defect to log** is that PREREG:195 (design) and PREREG:218 (criterion) disagree, and that
  the two runs resolved it differently: `06_p3` **added** the joint condition (declared in
  `prereg_deviations`, additive, 2 626 passes) while the later `07_poster/p3_controls.py:1034` rebuilt
  P3.2 as single-channel-only and **shipped no verdict at all, without flagging it**. Amend PREREG:218
  prospectively so design and criterion name the same condition.
- **Carry these caveats on the 8/8**, and label it *(declared PREREG deviation: joint + clean+clean
  conditions added post-registration so the criterion became evaluable)*:
  P0 prompt only (§5.5); n = 8 cells drawn from the same 8 sweep runs used elsewhere (clustering);
  §4 hinge gate is **8/8 FAIL on both channels**, so no *inertness* claim may be built on the
  single-channel arm of the same file.
- **Keep `p3_controls_p32.json`'s file-scoped statement**, which is accurate: that file contains **0**
  joint rows and cannot evaluate TARGET-SPECIFIC. Do **not** generalise it to the stage.
- **Also add the missing third harness-requested amendment**: GENERIC-NUDGE's aggregation unit was
  never pre-registered (`≥6/8` supplied by symmetry). Record that it **does not fire under any
  aggregation rule** — joint 0/8, single-channel 0/16, most negative value −0.1477 vs a −0.50
  threshold — and cite the **joint-condition** evaluation, which is the strong form of the S-4
  all-clear and is currently absent from A2.

### F.4 Sequencing

A2 correctly notes that **D1 is untouched** and that every caps-token base rate it quotes (the six
transport rates, the 4/18) was measured under the 1024-token budget. Two of A2's blockers rest on
those rates. **A2's non-D1 rulings are independent of D1** (P2's verdict is L0.5-survival-based;
P3.2's is NLL-based; neither uses generation length), so A2 may be applied before D1 is resolved —
but every S2-based clause inside it inherits D1's provenance defect and must say so at the point of
use, not only in the scope table.

---

## §G — SUMMARY

- **No accommodation found in any of the three repairs.** Every direction label in A2's table is
  correct, and I verified each independently. A2-1 and A2-2 were **pre-flagged in the harness source
  15 h before the results existed** — A2-2 was actually **executed** pre-data. That is stronger
  provenance than most published pre-registrations achieve, and **A2 does not claim it**.
- **A2-3 is wrong on the facts, in the direction of excess severity.** It rules permanently
  unquotable a pre-registered verdict that fired **8/8** with a 4× margin, because it surveyed one
  results file and generalised to the stage.
- **The audit is incomplete in three places**, and the one harness-requested amendment it omits is
  the only one attached to a project-favourable branch (GENERIC-NUDGE / S-4). Immaterial to the
  result — I verified the all-clear holds under every aggregation rule — but fatal to the
  anti-accommodation check as currently constructed.
- **Against §S5: PARTIAL.** Prospective-only force is met. Naming the sequence of events is partial
  and self-defeating. **The persistent label is absent**, which is S5's whole operative mechanism.

**No file outside this one was modified. No GPU was used. No model was loaded. No generation was
run. No git operation was run. No DO-NOT-MODIFY file was touched.**

STATUS: COMPLETE.
