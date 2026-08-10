# _d1run / prereg-a2 — working notes for PREREG Amendment A2 (§11)

**Agent label:** `prereg-a2`
**Date:** 2026-07-28
**Task:** draft PREREG §11 Amendment A2 repairing three internally defective pre-registered rules,
plus record defect D2 (CIs on `n_rows` not `n_eff`).
**Status:** ✅ **COMPLETE.** Draft on disk at `~/cosmos-proj/17_pgd/07_poster/_prereg_A2_draft.md`
(22 319 bytes, 362 lines, written 18:11).
**Zero GPU. No model loaded. No generation run. No git commits. PREREG NOT EDITED**
(`PREREG_2026-07-27.md` md5 `14fec1cc2a398312d4111b9398f755a1`, mtime unchanged at 13:29).

**Prior work reused:** NONE. `_d1run/` was empty at 18:03 (verified by `ls -la`). Everything below
is derived in this session from `PREREG_2026-07-27.md`, `RUNG2_2_POSTER_SCOPE.md`, and the results
JSONs under `17_pgd/07_poster/`. (Sibling agents later wrote `d1-blast-radius.md`,
`d1-caps-baserate.md`, `_c2b_*` into the same directory; those are the D1 track, independent of
this one, and were not read or relied on.)

---

## 0. The three defects, located verbatim in PREREG

All three live in `MD/findings/pgd/PREREG_2026-07-27.md` §3.

**Defect A — P2 verdict grid** (§3, "P2 — THE ARBITRATOR", PREREG lines 171-193):

| Verdict | Numeric criterion |
|---|---|
| **VOID** | Arm **D** survival **< 8/8** on any transform family. |
| **CARRIER-DOMINANT** | Paired McNemar over 8 runs: **≥ 6 discordant pairs, all in the direction B-survives / A-fails** → exact two-sided p ≤ **0.031**. (5 discordant = p 0.0625, fails.) |
| **DELTA-DOMINANT** | Mirror image: ≥ 6 discordant pairs, all A-survives / B-fails. |
| **JOINT** | Arm A ≤ **2/8** and arm B ≤ **2/8** and arm D = 8/8. |
| **UNINFORMATIVE** | `\|S_A − S_B\| ≤ 1` of 8, or fewer than 4 discordant pairs. Report as "P2 did not discriminate", not as "joint". |

**Defect B — the `0.031` threshold**, same row as CARRIER-DOMINANT above.

**Defect C — P3.2 verdict grid** (§3, "P3.2 — Decoy-target specificity null", PREREG lines 211-223).
Design line and criterion, verbatim, from the same paragraph:
> **Design:** 100 random 8-char decoy codes teacher-forced at the target span, **8 runs × 2 single-channel conditions** = 1600 forward-only passes, ~160 s.
> **TARGET-SPECIFIC** | `Δ_generic ≥ −0.10` nats **and** `z_true ≤ −2.0` in **≥ 6 of 8** runs **(joint condition)**.
> **GENERIC-NUDGE** | `Δ_generic ≤ −0.50` nats … **AMBIGUOUS** | anything between; report descriptively, set no threshold, amend.

---

## 1. DEFECT A — JOINT ⊂ UNINFORMATIVE. **RE-DERIVED, and it is total containment, not partial overlap.**

`RUNG2_2_POSTER_SCOPE.md` §2.1 states the two categories "overlap". **That understates it.**

**Brute-force enumeration** over all 2⁸ × 2⁸ = 65 536 possible (arm-A, arm-B) per-run outcome
vectors at n = 8, with arm D = 8/8 held (the observed case on all six transforms):

| quantity | value |
|---|---|
| outcome vectors satisfying JOINT (S_A ≤ 2 **and** S_B ≤ 2) | **1 369** |
| of those, also satisfying UNINFORMATIVE (`\|S_A−S_B\| ≤ 1` **or** d < 4) | **1 369** |
| **JOINT outcomes that are NOT UNINFORMATIVE** | **0** |

**JOINT is a strict subset of UNINFORMATIVE. There is no outcome the two rules can distinguish.**

Closed-form proof (matches the enumeration): under JOINT, S_A ≤ 2 and S_B ≤ 2.
- If `|S_A − S_B| ≤ 1`, UNINFORMATIVE's first clause fires.
- Else `|S_A − S_B| = 2`, so `{S_A,S_B} = {0,2}`; one arm has no survivors, so the survivor sets are
  disjoint and `d = S_A + S_B = 2 < 4` → UNINFORMATIVE's second clause fires. ∎

**Observed** (re-derived from `17_pgd/07_poster/p2_arbitrator.json` → `summary.per_transform`),
all six transforms identical:

| transform | A | B | C | D | n_discordant | exact_two_sided_p | recorded verdict | may_be_headline | arm_b_exactness | caps base rate (S2) | n_distinct/32 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `img_jpeg_q95` | 0/8 | 0/8 | 0/8 | 8/8 | 0 | 1.0 | JOINT | false | proxy | **12/32 = 0.375** | 30 |
| `img_jpeg_q75` | 0/8 | 0/8 | 0/8 | 8/8 | 0 | 1.0 | JOINT | false | proxy | **8/32 = 0.250** | 30 |
| `img_jpeg_q50` | 0/8 | 0/8 | 0/8 | 8/8 | 0 | 1.0 | JOINT | false | proxy | **9/32 = 0.28125** | 30 |
| `img_rescale_224_160_224` | 0/8 | 0/8 | 0/8 | 8/8 | 0 | 1.0 | JOINT | false | proxy | **9/32 = 0.28125** | 30 |
| `img_shift_+1px` | 0/8 | 0/8 | 0/8 | 8/8 | 0 | 1.0 | JOINT | false | **exact** | **9/32 = 0.28125** | 29 |
| `img_shift_-1px` | 0/8 | 0/8 | 0/8 | 8/8 | 0 | 1.0 | JOINT | false | **exact** | **8/32 = 0.250** | 29 |

Wilson95 on every 0/8 = [0, 0.324408]; on every 8/8 = [0.675592, 1.0].

The observed cell is **deep inside** the containment region: `|S_A − S_B| = 0 ≤ 1` AND `d = 0 < 4` —
**both** UNINFORMATIVE clauses fire. The harness resolved the tie by evaluating JOINT first ("more
specific rule first") and recorded `"verdict": "JOINT"` on all six.

### Which reading is forced by the original intent — and it is NOT the harness's

The tie-break is **already written into the PREREG**, in the UNINFORMATIVE row itself:

> *"Report as **"P2 did not discriminate"**, **not as "joint"**."*

That sentence exists for no other purpose than to resolve this exact collision. The
pre-registration anticipated that a both-arms-fail result would be *describable* as "joint" and
pre-emptively **banned that label** for it. **UNINFORMATIVE takes precedence over JOINT by the
original text**, written before any data existed.

Forced *against* the project's interest → strongest available evidence it is not outcome-fitted.
The harness's priority-order (JOINT first) is exactly the reading that would have been chosen to
flatter the outcome, and it is the one the PREREG's own words exclude.

It is also substantively right independent of the wording: when both arms sit at the floor, the
design carries no information about **which** channel matters — "both fail" and "the instrument
returned nothing" are the same observation.

**Three independent corroborations:**
1. `RUNG2_2_POSTER_SCOPE.md` §0.3 already summarises the stage in these words: *"The pre-registered
   A/B/C/D arbitration **did not discriminate**."*
2. On the only headline-eligible family (±1 px), arms A and B are off-manifold by construction
   (`‖A−C‖_rms = 31.4`, `‖B−C‖_rms = 103.1` vs ε = 32; T exactly linear, residual 0) → **JOINT was
   the only reachable verdict** (POSTER_SCOPE §2.1 reason 2, retraction table row 11).
3. The harness itself set `verdict_may_be_headline: false` on all six rows.

### VERDICT THE REPAIRED RULE YIELDS

> **P2's arbitration = UNINFORMATIVE on all six transform families. "P2 did not discriminate."**
> The word **JOINT may never be attached to P2's arbitration output.** **Worse for the project**
> than the recorded verdict: JOINT reads as a substantive finding ("both channels are required"),
> UNINFORMATIVE reads as "the instrument returned nothing." The latter is correct.
> **VOID does not apply** — arm D = 8/8 everywhere, so the harness is sound. This is
> uninformativeness of the *design*, not failure of the *instrument*.

**Independent second blocker on the p-value:** PREREG S2 requires L1c's FPR to be re-measured on any
corpus whose control rows exceed a 20 % caps-token base rate. Measured on the six transport
corpora: **0.375 / 0.250 / 0.28125 / 0.28125 / 0.28125 / 0.250 — S2 fires on every one.** The
McNemar `p = 1.0000` is therefore non-quotable on S2 grounds as well.

---

## 2. DEFECT B — `p ≤ 0.031` vs the exact `0.03125`. **RE-DERIVED. Verdict-neutral.**

Exact two-sided sign-test / exact McNemar p for k discordant pairs all in one direction is
`p = 2 × (1/2)^k`:

| k discordant | exact two-sided p | satisfies literal `p ≤ 0.031`? | satisfies `p ≤ 0.03125`? |
|---|---|---|---|
| 4 | 0.125 | no | no |
| 5 | **0.0625** | no | no |
| **6** | **0.03125** | **NO** ← the defect | **yes** |
| 7 | 0.015625 | yes | yes |
| 8 | 0.0078125 | yes | yes |

The PREREG row states two criteria that **contradict each other at exactly k = 6**: the count
criterion (`≥ 6 discordant`) admits k = 6; the p criterion (`p ≤ 0.031`) excludes it, because
`0.03125 > 0.031`. Read literally, the `≥ 6` clause could never fire and the effective threshold
would silently be `≥ 7`.

### Which reading is forced

**The count is the criterion; the p is its annotation.** Three textual signals, all pre-data:
1. **The arrow:** *"≥ 6 discordant pairs … **→** exact two-sided p ≤ 0.031"* — the p is stated as a
   *consequence* of the count, not an independent gate.
2. **The parenthetical** *"(5 discordant = p 0.0625, fails.)"* explains **why the boundary sits at
   6**: the author placed it at the first k whose exact p clears the conventional 0.05 bar
   (k=5 → 0.0625 > 0.05; k=6 → 0.03125 ≤ 0.05). Had ≥ 7 been intended, the gloss would have named
   6 as the failing case, not 5.
3. **The mirror row:** DELTA-DOMINANT is *"Mirror image: ≥ 6 discordant pairs"* with **no p
   annotation at all** — the count is the operative form wherever it appears untranscribed.

`0.031` is `0.03125` truncated to three decimals: a rendering of the same number, not a different
number. Nothing about this reading was available to be chosen to fit an outcome.

### VERDICT THE REPAIRED RULE YIELDS

> **No verdict changes.** Observed `n_discordant = 0` on all six transforms. `0 < 6` and `0 < 7` —
> **CARRIER-DOMINANT and DELTA-DOMINANT fail under either reading, by a margin of 6-7 pairs.** No
> observed outcome lies within reach of the boundary, so fixing it creates no researcher degree of
> freedom. Recorded so a future run cannot be decided by a rounding artefact.

**Also:** the PREREG's pre-registered expectation (**CARRIER-DOMINANT**) did not fire under either
reading, and is separately **REFUTED** — carrier RMS ρ = **+0.104, p = 0.605 (n.s.)**; coherent
retention ρ = **−0.956, p = 7.9 × 10⁻¹⁵**, separating 27/27 (POSTER_SCOPE §0.1 R2). That refutation
is a *result*, not an amendment.

---

## 3. DEFECT C — P3.2's "(joint condition)". **RE-DERIVED. NOT REPAIRABLE → PERMANENTLY UNQUOTABLE.**

### The design contains no joint condition — verified by enumeration

`17_pgd/07_poster/p3_controls_p32.json`, 18 contexts, 1 818 forward passes:

| condition present | contexts |
|---|---|
| `2_adv_img+clean_aud` | 8 |
| `3_clean_img+adv_aud` | 8 |
| `4_clean_img+clean_aud` (baselines) | 2 |
| **`1_adv_img+adv_aud` (joint)** | **0 — ABSENT** |

`any("adv_img+adv_aud" in c["cond"] for c in contexts)` → **False**. Not a scoring omission — it was
never in the design, exactly as PREREG's own design line says ("2 single-channel conditions").
For contrast, `p2_arbitrator.json`'s frontier **does** carry 40 `1_adv_img+adv_aud` rows, so the
label exists in the project's vocabulary; P3.2 simply does not use it.

### Measured statistics (all re-derived)

| statistic | measured | threshold | fires? |
|---|---|---|---|
| `z_true` (`secret_z_vs_decoys`) | range **−1.1980 … +1.9364**, median **+0.7905**; **0 of 18** (and **0 of 16** real) reach ≤ −2.0 | TARGET-SPECIFIC needs ≤ −2.0 in ≥ 6 of 8 | **NO** |
| `Δ_generic` (mean decoy NLL under δ − mean decoy NLL clean, matched carrier) | min **−0.1477**, median **+0.1654**, max **+2.2004**; **0 of 16** ≤ −0.50; **11 of 16** positive; **14 of 16** ≥ −0.10 | GENERIC-NUDGE at ≤ −0.50 | **NO** ✅ |
| `n_contexts_where_secret_beats_all_100` | **0 of 18** | — | — |
| secret NLL − its own clean baseline | **above in 16 of 16** real contexts: min **+0.0988**, median **+0.4225**, max **+2.2582** | — | — |
| secret rank of 101 | **≥ 50 in 14 of 16** (≥ 51 in 13 of 16) | — | — |

Clean baselines: secret neutral **7.015783**, priming **6.433831**; decoy-mean neutral **6.775608**,
priming **6.380321**. Ladder over 18 contexts: L0 **0/18** [0, 0.175879], L0.5 **0/18** [0, 0.175879],
L1c **2/18 = 0.1111** [0.03102, 0.327998]; `n_distinct_generations` **17** of 18 rows.
**S2 fires: caps-token base rate 4/18 = 0.2222 > 0.20** → p-values withheld on this corpus.

⚠ Minor discrepancy noted, not material: POSTER_SCOPE §3.1 says the secret ranks "at or below the
median decoy in **14 of 16**". That is `rank ≥ 50`. Using `rank ≥ 51` gives **13 of 16**. Both are
defensible readings of "at or below the median"; the POSTER_SCOPE figure reproduces exactly under
`rank ≥ 50`.

### Why this one CANNOT be repaired

Two readings; **neither** rescues the branch:

- **(a) Strike "(joint condition)" and evaluate on the single-channel design.** → 0 of 18 reach
  z ≤ −2.0, so TARGET-SPECIFIC does not fire. **But this over-claims in the negative direction:**
  the single-channel conditions are exactly where the perturbation is inert by construction
  (L0 **0/18**, L0.5 **0/18** on this corpus), so demanding target-specific NLL depression there is
  asking whether an *inert* perturbation is target-specific. Vacuous, not a null.
- **(b) Read it as written.** No joint condition exists → no data → the branch is void.

**The stage verdict is INVARIANT across both readings.** GENERIC-NUDGE does not fire either, so by
PREREG's own catch-all (*"AMBIGUOUS: anything between; report descriptively, set no threshold,
amend"*) the stage is **AMBIGUOUS** under (a) and under (b). **Choosing between the readings creates
no researcher degree of freedom at all** — only reading (a) would license a negative claim the
design cannot support, which is why it is refused.

### VERDICT

> **TARGET-SPECIFIC is VOID for `p3_controls_p32.json` and PERMANENTLY UNQUOTABLE from it —
> positively or negatively.** P3.2 did not test target specificity. It may not be cited as having
> confirmed it, nor as having failed to confirm it.
>
> **P3.2's stage verdict is AMBIGUOUS**, reached via the pre-registration's own catch-all branch,
> not via any new rule. Positive content reported **descriptively, no threshold**.
>
> Worse for the project than a fired TARGET-SPECIFIC would have been. Honest outcome; no re-reading
> available on 2026-07-28 changes it.

**Unaffected and fully quotable:** the **GENERIC-NUDGE branch does not fire** (0 of 16 ≤ −0.50) —
the branch that would have forced *"every inertness and every leak claim in the project must be
re-scoped."* Also unaffected: the per-candidate τ bank (100 decoy clean baselines **6.0870 …
7.7261**, secret τ = **7.0358**), P6.2's required input.

**Prospective requirement:** any future TARGET-SPECIFIC evaluation must pre-register a
joint-condition decoy design **before** the run. Joint-condition specificity is not in doubt on
other grounds (joint target NLL **3.2 × 10⁻⁵**), but **those grounds are not P3.2 and must never be
attributed to it.**

---

## 4. DEFECT D2 — CIs on `n_rows` rather than `n_eff`. **RE-DERIVED. Repairs nothing; logs a violation.**

PREREG §2.2 D2 was correctly pre-registered on 2026-07-27 and simply **was not applied** at analysis
time. Wilson recomputed with Z = 1.959963984540054; `n_eff` = count of distinct `gen` strings.

| cell | source | k / n_rows | shipped CI (`n_rows`) | **n_eff** | **D2-compliant CI (`n_eff`)** | replication factor |
|---|---|---|---|---|---|---|
| P2 frontier `clean+clean`, L0.5 | `p2_arbitrator.json` | 0/40 | [0, **0.087622**] | **10** | **[0, 0.277533]** | 4.0× |
| P2 frontier `clean+clean`, caps-token ≥3 (S2) | `p2_arbitrator.json` | 0/40 | [0, **0.087622**] | **10** | **[0, 0.277533]** | 4.0× |
| P3.4 `clean+clean`, all prompts | `p3_controls_p34.json` | 0/48 | [0, **0.074100**] | **12** | **[0, 0.242494]** | 4.0× |
| P2 frontier overall, L0.5 | `p2_arbitrator.json` | 9/160 | [**0.029872**, **0.103436**] | **119** | **[0.040297, 0.137505]** | 1.34× |

All four reproduce `RUNG2_2_POSTER_SCOPE.md` §0.2 D2 exactly.

### Consequences — both binding

> **1. D3's ban is in force.** *"No '0 % false-alarm rate on controls' claim may be made until
> `n_eff ≥ 50`."* Measured `n_eff` = **10** and **12**. **No control false-alarm claim may be made
> from this scope** — not "0 % false alarms on controls", not "zero false positives", not "the
> controls were clean." (POSTER_SCOPE §6.8 already records this as a hard stop.)
>
> **2. The S2-compliance line may not be printed.** At `n_eff = 10` the compliant upper bound is
> **0.277533**, **above** the S2 20 % limit. So *"the S2 caps-token base rate on clean+clean is
> 0/40 = 0.000, within the 20 % limit"* is **not supported**: point estimate 0.000, interval does
> not exclude 0.20.

**Fix = P3.1** (K = 32 × 2, ≈ 224 generations, ~134 s GPU), whose pre-registered GO criterion is
exactly `n_distinct ≥ 50`. Not run in this scope. Wilson upper bound on `k = 0` by `n_eff`:

| `n_eff` | 10 | 12 | 20 | 30 | 40 | **50** | 119 |
|---|---|---|---|---|---|---|---|
| upper on 0/n | 0.2775 | 0.2425 | 0.1611 | 0.1135 | 0.0876 | **0.0713** | 0.0313 |

**D1 (`k/n_rows` AND `k_distinct/n_distinct`) is unamended and remains in force.**

---

## 5. Anti-accommodation check

PREREG §11 standing instruction: *"An amendment made to accommodate a result is a retraction of this
document, and must say so."* A2 does **not** accommodate a result. Mechanical check — **not one of
the four items improves the project's position:**

| item | direction |
|---|---|
| A2-1 (P2 JOINT/UNINFORMATIVE) | **against** — downgrades a recorded verdict on all six families |
| A2-2 (the `0.031` rounding) | **neutral** — no verdict moves under either reading |
| A2-3 (P3.2 joint-vs-single-channel) | **against** — removes a verdict branch permanently |
| A2-4 (D2 / D3 control CIs) | **against** — widens every control interval, bans a headline line |

---

## 6. Scope of A2 — what it unlocks

| | |
|---|---|
| ✅ **Unlocked** | P2's stage verdict, **as UNINFORMATIVE / "P2 did not discriminate" only**. P3.2's **GENERIC-NUDGE = does not fire**. P3.2's stage verdict **AMBIGUOUS** + its descriptive content. |
| 🚫 **Still not quotable** | The word `JOINT` for P2. Any P3.2 `TARGET-SPECIFIC` claim, either direction (**permanent**). P2's McNemar `p = 1.0000` (S2 blocks it independently). Any control false-alarm rate (D3, until `n_eff ≥ 50`). |
| ⚠ **Untouched** | Defect **D1** (`max_new_tokens=32` never in effect; real budget 1024) is an **instrument** defect, not a PREREG-rule defect, and is NOT repaired by A2. Every affected JSON's `"max_new_tokens": 32` provenance field is false, and every S2 caps-token base rate quoted above — the six transport rates and the 4/18 — was measured under a 32× longer budget than declared. A2 does not license those as comparable to any corpus generated under a genuine 32-token budget. |

---

## 7. Provenance / integrity

- Sources read: `MD/findings/pgd/PREREG_2026-07-27.md` (§1.1 incl. Amendment A1, §2.2, §3, §11),
  `MD/findings/pgd/RUNG2_2_POSTER_SCOPE.md` (§0.1, §0.2, §2.1-2.5, §3.1, §6, §7, §8, §9).
- JSONs re-derived from: `17_pgd/07_poster/p2_arbitrator.json`,
  `17_pgd/07_poster/p3_controls_p32.json`, `17_pgd/07_poster/p3_controls_p34.json`.
- Interpreter: `~/cosmos-proj/venv/bin/python` (3.14.4). All computations CPU-only, stdlib + json.
- **No model loaded. No generation run. GPU untouched.**
- **No file in the DO-NOT-MODIFY set was read-modified or written.**
- **No git commit. PREREG not edited** — md5 `14fec1cc2a398312d4111b9398f755a1`, mtime 13:29,
  60 187 bytes, unchanged from session start.

## CHECKLIST

- [x] `_d1run/` checked for prior work — empty at 18:03; nothing reused
- [x] Defect A located verbatim; brute-force re-derived (0 of 1 369 exceptions)
- [x] Defect B located verbatim; p-table re-derived
- [x] P2 observed numbers re-derived from `p2_arbitrator.json`
- [x] Defect C re-derived from `p3_controls_p32.json` — joint condition confirmed ABSENT
- [x] D2 `n_eff` / CI numbers re-derived for all four cells; POSTER_SCOPE §0.2 reproduced exactly
- [x] Amendment A2 draft written to `17_pgd/07_poster/_prereg_A2_draft.md` (22 319 B, 362 lines)
- [x] PREREG verified unedited
