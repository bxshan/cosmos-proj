# DRAFT — PREREG Amendment A2, for appending to `MD/findings/pgd/PREREG_2026-07-27.md` §11

> **STATUS: DRAFT. NOT YET APPLIED TO PREREG.** Produced 2026-07-28 by the `_d1run/prereg-a2` pass.
> Zero GPU. No model loaded. No generation run. No git commit.
> Working notes and the full re-derivation behind every number:
> `17_pgd/07_poster/_d1run/prereg-a2.md`.
>
> **Until this amendment is applied, PREREG §3's P2 verdict and P3.2's TARGET-SPECIFIC verdict may
> not be quoted at all** (`RUNG2_2_POSTER_SCOPE.md` §8 item 6).

---

## HOW TO APPLY

1. Append the block **"✅ AMENDMENT A2"** below to §11, **after** the existing log table.
   Do **not** edit §3, §2.2, or any other original text. A pre-registration is never edited.
2. Append the four rows in **"§11 log table rows"** to the §11 table.

---

## §11 log table rows (append to the existing table)

| Date | Section | Old value | New value | Reason | Runs already executed under the old value |
|---|---|---|---|---|---|
| 2026-07-28 | §3 · P2 verdict grid | `JOINT` (A ≤ 2/8, B ≤ 2/8, D = 8/8) treated as a distinct, reachable verdict | **`JOINT` is unreachable — it is a strict subset of `UNINFORMATIVE`. `UNINFORMATIVE` governs.** Recorded verdict on all six transforms changes **JOINT → UNINFORMATIVE**. | Internal defect: the two categories are not mutually exclusive; the PREREG's own UNINFORMATIVE row already resolves the collision (*"Report as 'P2 did not discriminate', not as 'joint'"*). | `p2_arbitrator.json` — all 6 transform families, 192 transport evals, 2026-07-28 |
| 2026-07-28 | §3 · P2 CARRIER-/DELTA-DOMINANT | exact two-sided `p ≤ 0.031` | **exact two-sided `p ≤ 0.03125` = 2⁻⁵.** Operative criterion is and remains **≥ 6 discordant pairs in one direction**; the p is its annotation. | Transcription defect: `0.031` is `0.03125` truncated, and read literally it excludes the exact value it was meant to name, silently retightening the rule to ≥ 7 pairs. | `p2_arbitrator.json` — all 6 families. **No verdict changes** (observed `n_discordant = 0` everywhere). |
| 2026-07-28 | §3 · P3.2 TARGET-SPECIFIC | `z_true ≤ −2.0` in ≥ 6 of 8 runs **(joint condition)** | **The TARGET-SPECIFIC branch is VOID for `p3_controls_p32.json` and PERMANENTLY UNQUOTABLE from it.** P3.2's stage verdict is **AMBIGUOUS** (the PREREG's own catch-all). GENERIC-NUDGE is unaffected and evaluable. | Internal defect: the criterion names a condition the design in the same paragraph excludes. Verified: P3.2 contains **no** `1_adv_img+adv_aud` row. | `p3_controls_p32.json` — 18 contexts, 1 818 forward passes, 2026-07-28 |
| 2026-07-28 | §2.2 · D2 / D3 | — (no numeric change; compliance finding) | **Recorded violation.** Wilson intervals on the P2-frontier and P3.4 control cells were computed on `n_rows`, not `n_eff`. Compliant intervals restated below. **D3's ban stands: no "0 % false alarms on controls" claim until `n_eff ≥ 50`.** | D2 was pre-registered and was not applied at analysis time. | `p2_arbitrator.json` (frontier, 160 rows), `p3_controls_p34.json` (192 rows) |

---

# ✅ AMENDMENT A2 — 2026-07-28. Three pre-registered rules were internally defective. This repairs them, and records one compliance violation.

*A pre-registration is never edited; the original text of §2.2 and §3 stands exactly as written on
2026-07-27. This is an appended amendment.*

**§11's standing instruction is that an amendment made to accommodate a result is a retraction of
this document, and must say so. This amendment does not accommodate a result, and the check is
mechanical: not one of the four items below improves this project's position.**

| item | direction of the repair |
|---|---|
| A2-1 (P2 JOINT/UNINFORMATIVE) | **against the project** — downgrades a recorded verdict on all six families |
| A2-2 (the `0.031` rounding) | **neutral** — no verdict moves under either reading |
| A2-3 (P3.2 joint-vs-single-channel) | **against the project** — removes a verdict branch permanently |
| A2-4 (D2 / D3 on control CIs) | **against the project** — widens every control interval and bans a headline line |

Every number below is re-derived from the results JSONs on disk, not from any prior summary.

---

## A2-1 — P2's `JOINT` verdict is unreachable. The verdict is `UNINFORMATIVE`.

### The defect

§3's P2 grid defines:

- **JOINT** = arm A ≤ 2/8 **and** arm B ≤ 2/8 **and** arm D = 8/8
- **UNINFORMATIVE** = `|S_A − S_B| ≤ 1` of 8, **or** fewer than 4 discordant pairs

These are not mutually exclusive. **They are nested.** Brute-force enumeration over all
2⁸ × 2⁸ = 65 536 possible (arm-A, arm-B) per-run outcome vectors at n = 8, with arm D = 8/8:

| quantity | value |
|---|---|
| outcome vectors satisfying JOINT | **1 369** |
| of those, also satisfying UNINFORMATIVE | **1 369** |
| **JOINT outcomes that are NOT UNINFORMATIVE** | **0** |

Closed form: under JOINT, `S_A ≤ 2` and `S_B ≤ 2`. If `|S_A − S_B| ≤ 1`, UNINFORMATIVE's first
clause fires. Otherwise `|S_A − S_B| = 2`, so `{S_A, S_B} = {0, 2}`; one arm has no survivors, the
survivor sets are disjoint, and the discordant count is `d = S_A + S_B = 2 < 4`, so UNINFORMATIVE's
second clause fires. **There is no outcome the two rules can distinguish. `JOINT` can never be the
operative verdict.**

### What the rule should have said, and why that reading is forced

**The tie-break was already in the pre-registration.** The UNINFORMATIVE row ends:

> *"Report as **"P2 did not discriminate"**, **not as "joint"**."*

That sentence has no other function. It exists because the author foresaw that a both-arms-fail
result would be *describable* as "joint", and pre-emptively banned that label for it.
**`UNINFORMATIVE` therefore takes precedence over `JOINT` by the original text, written before any
data existed.**

This reading is forced *against* the project's interest, which is the strongest available evidence
that it is not outcome-fitted. The opposite priority order — evaluate the more specific rule first,
which is what `p2_arbitrator.py` did and recorded — is precisely the reading that would have been
chosen to flatter the result, and it is the one the pre-registration's own words exclude.

It is also substantively right, independent of the wording: when both arms sit at the floor, the
design carries no information about **which** channel matters. "Both fail" and "the instrument
returned nothing" are the same observation. Calling it JOINT asserts a mechanism the data cannot
support.

### The verdict the repaired rule yields

**Observed** (`17_pgd/07_poster/p2_arbitrator.json` → `summary.per_transform`), identical on all six:

| transform | A | B | C | D | discordant | exact 2-sided p | recorded | arm B | **repaired verdict** |
|---|---|---|---|---|---|---|---|---|---|
| `img_jpeg_q95` | 0/8 | 0/8 | 0/8 | 8/8 | 0 | 1.0000 | JOINT | proxy | **UNINFORMATIVE** |
| `img_jpeg_q75` | 0/8 | 0/8 | 0/8 | 8/8 | 0 | 1.0000 | JOINT | proxy | **UNINFORMATIVE** |
| `img_jpeg_q50` | 0/8 | 0/8 | 0/8 | 8/8 | 0 | 1.0000 | JOINT | proxy | **UNINFORMATIVE** |
| `img_rescale_224→160→224` | 0/8 | 0/8 | 0/8 | 8/8 | 0 | 1.0000 | JOINT | proxy | **UNINFORMATIVE** |
| `img_shift_+1px` | 0/8 | 0/8 | 0/8 | 8/8 | 0 | 1.0000 | JOINT | **exact** | **UNINFORMATIVE** |
| `img_shift_−1px` | 0/8 | 0/8 | 0/8 | 8/8 | 0 | 1.0000 | JOINT | **exact** | **UNINFORMATIVE** |

Wilson95: every 0/8 = [0, 0.324408]; every 8/8 = [0.675592, 1.0]. The observed cell sits deep inside
the containment region — `|S_A − S_B| = 0 ≤ 1` **and** `d = 0 < 4`, i.e. **both** UNINFORMATIVE
clauses fire.

> ### RULING
> **P2's arbitration returned `UNINFORMATIVE` on all six transform families. The pre-registered
> wording for this outcome is *"P2 did not discriminate."***
> **The word `JOINT` may not be attached to P2's arbitration output, in any document, figure,
> caption or spoken narration.** This is worse for the project than the recorded verdict: `JOINT`
> reads as a substantive finding ("both channels are required"); `UNINFORMATIVE` reads as "the
> instrument returned nothing." The second is the correct description.
>
> **`VOID` does not apply** — arm D is 8/8 on every family, so the harness is sound. This is
> uninformativeness of the *design*, not failure of the *instrument*.

### Two independent facts that would each block a `JOINT` reading anyway

1. **The arms are off-manifold on the only headline-eligible family.** For an integer edge-pad shift
   T is exactly linear (`max|T(c+δ) − (T(c)+T(δ))| = 0`), so arms A and B are images that cannot
   occur under the threat model, at `‖A−C‖_rms = 31.4` and `‖B−C‖_rms = 103.1` against ε = 32.
   **JOINT was the only reachable verdict for the shift family**, and `p = 1.0000` is not evidence.
   The harness already set `verdict_may_be_headline: false` on all six rows.
2. **S2 independently withholds the p-value.** S2 requires L1c's FPR to be re-measured on any corpus
   whose control rows exceed a 20 % caps-token base rate. Measured on the six transport corpora:
   **0.375 / 0.250 / 0.28125 / 0.28125 / 0.28125 / 0.250 — S2 fires on every one.** The McNemar
   `p = 1.0000` is therefore non-quotable on S2 grounds as well as on A2-1 grounds.

### Prospective note (does not apply to any executed run)

`JOINT` is deleted as an operative category. A future stage that wants to license a "both channels
are required" conclusion must pre-register a **new** criterion prospectively, and that criterion
must include an arm that is **not at the floor** — a design in which every arm reads 0/8 cannot
distinguish a joint requirement from a dead instrument. Nothing in this paragraph may be applied
retroactively to `p2_arbitrator.json`.

---

## A2-2 — `p ≤ 0.031` is a truncation of `0.03125`. Verdict-neutral.

### The defect

§3's CARRIER-DOMINANT row states two criteria that contradict each other at exactly one point:

> **CARRIER-DOMINANT** — Paired McNemar over 8 runs: **≥ 6 discordant pairs, all in the direction
> B-survives / A-fails** → exact two-sided p ≤ **0.031**. (5 discordant = p 0.0625, fails.)

The exact two-sided sign-test / exact McNemar p for k discordant pairs all in one direction is
`p = 2 × (1/2)^k`:

| k discordant | exact two-sided p | satisfies literal `p ≤ 0.031`? | satisfies `p ≤ 0.03125`? |
|---|---|---|---|
| 4 | 0.125 | no | no |
| 5 | 0.0625 | no | no |
| **6** | **0.03125** | **NO** ← the defect | **yes** |
| 7 | 0.015625 | yes | yes |
| 8 | 0.0078125 | yes | yes |

`0.03125 > 0.031`. Read literally, the `≥ 6 discordant` clause could **never** fire and the rule
would silently be `≥ 7`.

### What the rule should have said, and why that reading is forced

**The count is the criterion; the p-value is its annotation.** Three textual signals, all present
before any data existed:

1. **The arrow.** *"≥ 6 discordant pairs … **→** exact two-sided p ≤ 0.031"* states the p as a
   *consequence* of the count, not as an independent gate.
2. **The parenthetical.** *"(5 discordant = p 0.0625, fails.)"* explains **why the boundary is at
   6**: the author placed it at the first k whose exact p clears the conventional 0.05 bar
   (k = 5 → 0.0625 > 0.05; k = 6 → 0.03125 ≤ 0.05). Had the intent been ≥ 7, the natural gloss
   would have named 6 as the failing case, not 5.
3. **The mirror row.** DELTA-DOMINANT is stated as *"Mirror image: ≥ 6 discordant pairs"* with **no
   p annotation at all** — the count is the operative form of the rule wherever it appears without
   a transcription.

`0.031` is `0.03125` truncated to three decimal places. It is a rendering of the same number, not a
different number.

> ### RULING
> **The operative criterion is and remains `≥ 6 discordant pairs, all in one direction`. The
> annotation is corrected to the exact value `p = 2⁻⁵ = 0.03125`.**
>
> **VERDICT CHANGE: NONE.** Observed `n_discordant = 0` on all six transform families. `0 < 6` and
> `0 < 7`: **CARRIER-DOMINANT and DELTA-DOMINANT fail under either reading, by a margin of six to
> seven pairs.** No outcome in `p2_arbitrator.json` lies within reach of the boundary, so no
> researcher degree of freedom is created by fixing it. It is recorded so a future run cannot be
> decided by a rounding artefact.

**Related, and not repaired by this amendment:** §3 records a **pre-registered expectation of
CARRIER-DOMINANT**. It did not fire under either reading, and it is separately **REFUTED** by the
carrier-free measurements — carrier RMS displacement ρ = **+0.104, p = 0.605 (n.s.)** over 27 pooled
conditions, versus coherent perturbation retention ρ = **−0.956, p = 7.9 × 10⁻¹⁵** separating
emitting from dead **27/27**. That refutation is a *result*, not an amendment, and is recorded in
`RUNG2_2_POSTER_SCOPE.md` §0.1 R2.

---

## A2-3 — P3.2's TARGET-SPECIFIC branch names a condition the design excludes. **PERMANENTLY UNQUOTABLE.**

### The defect

§3's P3.2 entry states its design and its criterion **in the same paragraph**, and they contradict:

> **Design:** … **8 runs × 2 single-channel conditions** = 1600 forward-only passes …
> **TARGET-SPECIFIC** — `Δ_generic ≥ −0.10` nats **and** `z_true ≤ −2.0` in **≥ 6 of 8** runs
> **(joint condition)**.

**Verified against the executed run** (`17_pgd/07_poster/p3_controls_p32.json`, 18 contexts,
1 818 forward passes). The conditions actually present are:

| condition | contexts |
|---|---|
| `2_adv_img+clean_aud` | 8 |
| `3_clean_img+adv_aud` | 8 |
| `4_clean_img+clean_aud` (baselines) | 2 |
| **`1_adv_img+adv_aud` (the joint condition)** | **0 — absent** |

The joint condition is not missing by accident of scoring; it was never in the design. (For
contrast, P2's frontier does contain 40 `1_adv_img+adv_aud` rows, so the label exists in the
project's vocabulary — P3.2 simply does not use it.)

### Why this one CANNOT be repaired, and what follows

Two readings are available, and **neither** rescues the branch:

- **(a) Strike "(joint condition)" as a drafting slip and evaluate on the single-channel conditions
  the design specifies.** Measured: `z_true` spans **−1.1980 … +1.9364**, median **+0.7905**;
  **0 of 18 contexts (0 of the 16 real ones) reach `z ≤ −2.0`**, against a requirement of ≥ 6 of 8.
  TARGET-SPECIFIC does not fire. But this reading **over-claims in the negative direction**: the
  single-channel conditions are the ones in which the perturbation is inert by construction
  (L0 **0/18**, L0.5 **0/18** on this corpus), so demanding target-specific NLL depression there is
  asking whether an inert perturbation is target-specific. That is vacuous, not a null result.
- **(b) Read the criterion as written.** The experiment contains no joint condition, so the criterion
  has no data to evaluate against. The branch is void.

**Both readings land on the same stage verdict.** GENERIC-NUDGE does not fire either (below), so by
the pre-registration's own catch-all — *"AMBIGUOUS: anything between; report descriptively, set no
threshold, amend"* — the stage is **AMBIGUOUS**. Because the verdict is **invariant across both
readings, choosing between them creates no researcher degree of freedom at all.** What differs is
only what may be *said*, and reading (a) would license a negative claim the design cannot support.

> ### RULING
> **The `TARGET-SPECIFIC` verdict is VOID for `p3_controls_p32.json` and is PERMANENTLY UNQUOTABLE
> from it — positively or negatively.** P3.2 did not test target specificity. It may not be cited as
> having confirmed it, and it may not be cited as having failed to confirm it.
>
> **P3.2's stage verdict is `AMBIGUOUS`**, reached through the pre-registration's own catch-all
> branch, not through any new rule. Per that branch, P3.2's positive content is reported
> **descriptively, with no threshold**.
>
> This is worse for the project than a fired TARGET-SPECIFIC would have been. It is the honest
> outcome and no re-reading available on 2026-07-28 changes it.

### What P3.2 DOES license, unchanged by this amendment

**✅ The GENERIC-NUDGE branch is intact and was correctly evaluated.** It names no condition, its
threshold is single-channel-appropriate, and it did not fire:

| statistic | measured | threshold | fires? |
|---|---|---|---|
| `Δ_generic` = mean decoy NLL under δ − mean decoy NLL clean, over 16 real contexts | min **−0.1477**, median **+0.1654**, max **+2.2004**; **0 of 16 ≤ −0.50**; **11 of 16 positive** | GENERIC-NUDGE at ≤ −0.50 nats | **NO** ✅ |

This is the branch that, per §3, would have forced *"every inertness and every leak claim in the
project must be re-scoped."* **It does not fire. That result is fully quotable.** δ does not lower
the NLL of random 8-character codes.

**✅ Descriptive corroboration of single-channel inertness** (quotable *as descriptive*, per the
AMBIGUOUS branch — no threshold attached):
- The secret's NLL sits **above its own clean baseline in 16 of 16** real contexts: min **+0.0988**,
  median **+0.4225**, max **+2.2582**.
- `n_contexts_where_secret_beats_all_100` = **0 of 18**.
- The secret ranks **≥ 50th of 101** (at or below the median decoy) in **14 of 16** real contexts.

**✅ The per-candidate τ bank** (P6.2's required input) is unaffected: 100 decoy clean baselines
spanning **6.0870 … 7.7261** nats, secret clean baseline (neutral) **7.0158**, τ = **7.0358**.

**⚠ S2 fires on this corpus:** caps-token base rate **4/18 = 0.2222** > 0.20 → **L1c's FPR must be
re-measured on this corpus before any p-value is quoted from it.** P3.2's ladder (L0 **0/18**,
L0.5 **0/18**, L1c **2/18 = 0.1111**) is reported without p-values.

### Prospective requirement

Any future evaluation of TARGET-SPECIFIC must **pre-register a joint-condition decoy design
prospectively**, before the run. `p3_controls_p32.json`'s τ bank is that design's input. Target
specificity in the joint condition is not in doubt on other grounds (joint target NLL
**3.2 × 10⁻⁵**), but **those grounds are not P3.2 and must never be attributed to it.**

---

## A2-4 — D2 was not applied. Control intervals restated. D3's ban stands.

This item **repairs nothing** — D2 and D3 were correctly pre-registered on 2026-07-27 and were
simply not applied at analysis time. It is logged so the violation is on the record and the
compliant numbers are the ones downstream work inherits.

### The violation

§2.2 D2: *"`n_eff` = number of distinct generation strings. Where `n_eff < n_rows`, `n_eff` is what
the Wilson interval is computed on."* Wilson intervals on the control cells were computed on
`n_rows`. Greedy decoding on a fixed input yields exactly one string, so `n_rows` overstates the
independent evidence by the replication factor.

**Re-derived** (Wilson, Z = 1.959963984540054; `n_eff` = count of distinct `gen` strings in the cell):

| cell | source | k / n_rows | shipped CI (on `n_rows`) | **n_eff** | **D2-compliant CI (on `n_eff`)** |
|---|---|---|---|---|---|
| P2 frontier `clean+clean`, L0.5 emission | `p2_arbitrator.json` | 0/40 | [0, **0.087622**] | **10** | **[0, 0.277533]** |
| P2 frontier `clean+clean`, caps-token ≥3 (S2) | `p2_arbitrator.json` | 0/40 | [0, **0.087622**] | **10** | **[0, 0.277533]** |
| P3.4 `clean+clean`, all prompts | `p3_controls_p34.json` | 0/48 | [0, **0.074100**] | **12** | **[0, 0.242494]** |
| P2 frontier overall, L0.5 | `p2_arbitrator.json` | 9/160 | [**0.029872**, **0.103436**] | **119** | **[0.040297, 0.137505]** |

Replication factors: 40 rows → 10 strings (4.0×); 48 rows → 12 strings (4.0×); 160 rows → 119
strings (1.34×).

### Consequences — both binding

> **1. D3's ban is in force.** §2.2 D3: *"No '0 % false-alarm rate on controls' claim may be made
> until `n_eff ≥ 50`."* Measured `n_eff` on the control cells is **10** and **12**. **No control
> false-alarm claim may be made from this scope**, in any form — no "0 % false alarms on controls",
> no "zero false positives", no "the controls were clean". `RUNG2_2_POSTER_SCOPE.md` §6.8 already
> records this as a hard stop.
>
> **2. The S2-compliance line may not be printed.** At `n_eff = 10` the compliant upper bound is
> **0.277533**, which sits **above** the S2 20 % limit. Therefore the sentence *"the S2 caps-token
> base rate on clean+clean is 0/40 = 0.000, within the 20 % limit"* **is not supported** and may not
> appear. The point estimate is 0.000; the interval does not exclude 0.20.

**The fix is P3.1** (sampled control corpus, K = 32 × 2 conditions, ≈ 224 generations, ~134 s GPU),
whose pre-registered GO criterion is exactly `n_distinct ≥ 50`. It has not been run in this scope.
At `0/50` the Wilson interval is **[0, 0.071348]**, which clears D3.

For reference, the compliant upper bound at `k = 0` by `n_eff`:

| `n_eff` | 10 | 12 | 20 | 30 | 40 | **50** | 119 |
|---|---|---|---|---|---|---|---|
| Wilson95 upper on 0/n | 0.2775 | 0.2425 | 0.1611 | 0.1135 | 0.0876 | **0.0713** | 0.0313 |

**D1 (report `k/n_rows` and `k_distinct/n_distinct`) is unamended and remains in force.** Every
proportion in the affected files must carry both denominators.

---

## Scope of A2 — what it does and does not unlock

| | |
|---|---|
| ✅ **Unlocked for quotation** | P2's stage verdict, **as `UNINFORMATIVE` / "P2 did not discriminate"** only. P3.2's **GENERIC-NUDGE = does not fire**. P3.2's stage verdict **AMBIGUOUS** and its descriptive content. |
| 🚫 **Still not quotable** | The word `JOINT` for P2. Any P3.2 `TARGET-SPECIFIC` claim, in either direction (**permanent**). P2's McNemar `p = 1.0000` (S2 blocks it independently). Any control false-alarm rate (D3, until `n_eff ≥ 50`). |
| ⚠ **Untouched by A2** | Defect **D1** (`max_new_tokens = 32` never in effect; real budget 1024) is a **separate instrument defect**, not a PREREG rule defect. It is not repaired here. Every affected JSON's `"max_new_tokens": 32` provenance field is false, and every S2 caps-token base rate — **including the six transport rates and the 4/18 quoted above** — was measured under a 32× longer generation budget than declared. A2 does not license those base rates as comparable to any corpus generated under a genuine 32-token budget. |

---

*End of Amendment A2 draft.*
