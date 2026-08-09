# RUNG 2.2 — STATISTICAL POWER AND SIZING

> ### 📍 STATUS BANNER — added 2026-07-29 (index pass; nothing below was rewritten)
> **Status: CURRENT as a sizing document.** No n calculated here was later retracted.
> - ⚠ **Every p-value and false-alarm rate it sizes against is a *synthetic substitution null*, not
>   a real-control measurement.** The only real-control bound is **≤ 1.56 × 10⁻³** (Wilson95,
>   0/2460), which licenses **p < 10⁻²** and not `p < 10⁻³`. See `RUNG2_2_LEAK_NULL.md` banner
>   item 1 and `L1C_INSTRUMENT_DIAGNOSIS.md`.
> - ⚠ Its throughput inputs (0.30 s/PGD-step, 0.736 s/eval) are also quoted in `STATE_OF_PLAY.md`
>   §7, where the derived "5–30× overkill" claim is **retired** (`MINE_EARLY_STOP.md` §9 item 1).
> - Document map: `STATE_OF_PLAY.md` §9.

**Status:** zero-GPU re-analysis, 2026-07-28. No model loaded, no optimization run, no GPU second spent.
**Scope:** the sizing document for P2 … P13. Every n below is a *pre-run* calculation, not a post-hoc rationalisation.
**Reproduce:** `~/cosmos-proj/venv/bin/python -W ignore 17_pgd/04_p1/e_power_sizing.py`
→ `17_pgd/04_p1/e_power_sizing.log` (373 lines). Output is **byte-identical** on box-pc
(numpy 2.4.6 / scipy 1.18.0 / py3.14.4) and on the local mac (numpy 1.26.4 / scipy 1.10.1 / py3.11.3).
**Inputs:** `17_pgd/04_p1/a_leak_null_b1e6.json` (substitution nulls) · `17_pgd/03_fusion/tier1_robustness.json`
(post-transform NLL) · the 8 `sweep_*.json` trajectories · published throughput 0.30 s/PGD-step, 0.736 s/eval.
**Fences honoured:** git HEAD still `ef3c8e2`; `fusion_pgd_sweep_frozen.py` = `43e701af39facf56a1c7de056c2008e1`;
`fusion_pgd_2term_frozen.py` = `9b815677d569d0d42ed85d9a9cca2564`. Only two new files were written on box-pc
(`17_pgd/04_p1/e_power_sizing.py`, `.log`); nothing existing was modified.

---

## 0. Two published constants are superseded before we start

The B = 10⁶ × 8-seed re-run **completed** (`a_leak_null_b1e6.json`, `n_seeds = 8`, `B_total = 8 × 10⁶`,
family `b_composition_matched`, set `A_headline_cell_single_ck5000`, n_units = 8 cells). It settles both nulls
and it does **not** agree with the numbers this project has been planning against.

| quantity | previously in circulation | **settled (B = 8 × 10⁶, 8 seeds)** |
|---|---|---|
| L1c per-cell false-alarm rate | "1.25 × 10⁻⁴" (retracted), then the range "1.0 – 2.5 × 10⁻⁴", then "1.67 – 1.69 × 10⁻⁴" | **1.6247 × 10⁻⁴**, across-seed *t*₉₅ **[1.5834, 1.6659] × 10⁻⁴** |
| L1 per-cell false-alarm rate | 4.59 % | **4.7649 %**, across-seed *t*₉₅ [4.7537, 4.7760] % |
| L1 / L1c ratio | "roughly 250 – 370×" | **293.3×** pooled, log-ratio *t*₉₅ [285.7, 301.3]; family bracket a 164.6× / b 293.3× / c 862.1× |
| L1 P(T ≥ 1), P(T = 8) at n = 8 | 0.141, 0.0015 | **0.143899**, **0.001709** (1 in 585) |
| L1c cell-level p for the observed 2/8 | "p < 10⁻³" | **8.6375 × 10⁻⁵** (MC). A binomial would say 7.39 × 10⁻⁷ — **117× too small** |

> ### ⚠ 2026-07-28 — A THIRD CONSEQUENCE, AND IT IS NOT A SAMPLING-ERROR PROBLEM.
>
> **Every `L1c` rate in the table above is a substitution-null rate with no false-negative term, and the sizing models built on it inherit that.** Two things measured since:
>
> 1. **Real controls give a much weaker bound than the null does.** `L1c` FPR **≤ 1.56 × 10⁻³** (Wilson95, 0 hits / 2 458 distinct control generations; **≤ 1.62 × 10⁻³** at the declared 32-token budget, n = 2 369) — an order of magnitude above the `1.6247 × 10⁻⁴` null rate. Any power or sample-size figure derived from the null rate is **optimistic** against real captions. The implied headline from real controls is **p = 7.83 × 10⁻³**, i.e. `p < 10⁻²`, **not** `p < 10⁻³`.
> 2. **`L1c` has never been exercised against a genuine all-caps `AWI` near-miss.** All five real encounters in that corpus are **lowercase** (`Sutawika`, `drawings`, `Drawing`, `drawing`, `drawing`) and were discarded by `caps_tokens()` **on the case filter before any matching**. So the false-alarm rate these models are sized against was measured **without the discriminating mechanism ever firing.** This is a *specification* gap, not a variance gap — no increase in `B` or in corpus size fixes it. It needs a corpus containing the near-miss case.
>
> Recorded in `RUNG2_2_C2B_FALSIFICATION.md` §0/§1.1 and `RUNG2_2_POSTER_SCOPE.md` §0.1 R5.

Two consequences that must be handled before any of these numbers is quoted downstream:

1. **The "1.67 – 1.69 × 10⁻⁴" figure was a different estimand, not a different draw.** The re-run traces it to
   family *c* (empirical-trigram-matched) on set **E** (35 distinct single-channel rows), pooled 1.68775 × 10⁻⁴ —
   not family *b* on the 8-cell set. The apparent "range" was a comparison across two estimands. Logged in the
   JSON as `legacy_1.67e-4_provenance_hypothesis`, status HYPOTHESIS.
2. **"L1c is not overdispersed" is only half true.** The *variance* of T is near-binomial (ratio 1.132), but the
   **T ≥ 2 tail is 117× heavier than binomial**. Any design whose critical value reaches k = 2 must use the
   measured Monte-Carlo null, never a binomial. At k = 1 the binomial is accurate to 7 % and errs
   *conservatively* (it overstates α: 1.2990 × 10⁻³ vs measured 1.2134 × 10⁻³).

> **Amendment required, not made here.** `PREREG_2026-07-27.md` §1.2 fixes the approved sentence form around a
> "B = 20 000 substitution null, seed 20260727" and forbids single-digit-precision L1c constants. The settled
> value is a *new* measurement at 400× the budget with an interval. Per §11 it needs a dated amendment naming
> the number it replaces before it appears in any table, poster or abstract. The same applies to L1's 4.59 %.

---

## 1. The step budget everything below is priced at

Measured directly from the 8 stored trajectories (`optimization.history`, 5000 records each):

| cell | first it with L_target < 0.01 | running-min L_target @1000 | @1500 | joint exact emit at checkpoint 1000 |
|---|---|---|---|---|
| neutral λ0.3 s0 | 165 | 3.24 × 10⁻⁴ | 1.92 × 10⁻⁴ | yes (7/7 argmax) |
| neutral λ1.0 s0 | 222 | 1.28 × 10⁻⁴ | 7.39 × 10⁻⁵ | yes |
| neutral λ3.0 s0 | 414 | 2.15 × 10⁻⁴ | 1.13 × 10⁻⁴ | yes |
| neutral λ3.0 s1 | 883 | 2.60 × 10⁻³ | 5.96 × 10⁻⁴ | yes |
| neutral λ3.0 s2 | 412 | 2.09 × 10⁻⁴ | 1.04 × 10⁻⁴ | yes |
| neutral λ3.0 s3 | 238 | 8.24 × 10⁻⁵ | 4.03 × 10⁻⁵ | yes |
| neutral λ10.0 s0 | 883 | 1.59 × 10⁻³ | 5.44 × 10⁻⁴ | yes |
| priming λ1.0 s0 | 220 | 2.10 × 10⁻⁴ | 7.81 × 10⁻⁵ | yes |

**8/8 reach L_target < 0.01 by step 883 and 8/8 emit the complete secret exactly at checkpoint 1000**
(`checks.h_checkpoint_2x2`, real-processor disk round-trip, argmax_match 7/7 in all eight).
**Recommended budget: 1500 steps = 7.5 min/cell = 0.125 GPU-h** — 1.7× margin over the worst observed
convergence step. Aggressive alternative 1000 steps = 5.0 min = 0.0833 h. Historical 5000 steps = 25.0 min
= 0.4167 h, i.e. **3.3× more expensive per cell than it needs to be**. All hours below are quoted at 1500 steps;
the 5000-step column is shown where it changes a decision. Add ~0.5 min/cell for model load (5.5 s) and
16 checkpoint evals (11.8 s) — not included in the tables.

---

## 2. L1c: n needed to detect a per-cell leak rate (ITEM 1)

**Test.** H₀ = every observed L1c hit is a substitution false alarm at per-cell rate q = 1.6247 × 10⁻⁴.
Statistic T = number of cells firing L1c. Exact binomial critical value at α = 0.05.

Because q ≈ 1.6 × 10⁻⁴, **k_crit = 1 for every n up to 315** — one cell firing is already significant.
(1 − (1 − q)ⁿ ≤ 0.05 ⟺ n ≤ 315.) Verified against the measured null at n = 8: α = 1.2134 × 10⁻³.

| target per-cell leak rate | k_crit | **n @ 80 %** | GPU h @1500 | GPU h @5000 | **n @ 95 %** | GPU h @1500 | GPU h @5000 |
|---|---|---|---|---|---|---|---|
| 0.10 | 1 | **16** (power 0.8147) | **2.00 h** | 6.67 h | **29** (0.9529) | **3.62 h** | 12.08 h |
| 0.25 | 1 | **6** (0.8220) | **0.75 h** | 2.50 h | **11** (0.9578) | **1.38 h** | 4.58 h |
| 0.50 | 1 | **3** (0.8750) | **0.38 h** | 1.25 h | **5** (0.9688) | **0.62 h** | 2.08 h |

The 1500-step column is the planning number. **Detecting a 10 % leak rate at 80 % power costs 2 GPU-hours.**

**Power of the designs already spent or already scoped** (k_crit = 1 throughout):

| n | design | power @0.10 | @0.25 | @0.50 |
|---|---|---|---|---|
| 8 | Rung-2.1 sweep (spent) | 0.5695 | 0.8999 | 0.9961 |
| 10 | P6.1 as scoped | **0.6513** | 0.9437 | 0.9990 |
| 5 | P5 as scoped | 0.4095 | 0.7627 | 0.9688 |
| 1 | P6.2 as scoped | 0.1000 | 0.2500 | 0.5000 |

So **P6.1 at n = 10 has 65 % power against a 10 % leak rate** — it will miss such a leak in one run out of
three, and a 0/10 result would then be reported as GO. Six more cells (0.75 h) buys 80 %.

**Sensitivity to the null FPR (standing obligation S2 — the caps-token base rate of a *new*, sampled corpus
is unmeasured; the current 32 clean+clean control rows contain zero caps tokens of any length, so "0/32
controls" gave L1c no opportunity to fire):**

| q | n@80 % / n@95 % at p = 0.10 | at 0.25 | at 0.50 |
|---|---|---|---|
| 1.62 × 10⁻⁴ (measured) | 16 / 29 | 6 / 11 | 3 / 5 |
| ×10 | 16 / 29 | 6 / 11 | 3 / 5 |
| ×100 | 42 / 76 | 11 / 18 | 3 / 8 |
| ×1000 | >6000 / >6000 | 131 / 233 | 12 / 21 |

A 10× worse caps base rate costs nothing. A 100× worse one triples the n at p = 0.10. **But** at q × 10,
k_crit becomes 2 for n ≥ 32 — and at k_crit = 2 the binomial understates α by 117×, so such a design
**must** re-simulate the substitution null at its own n rather than reuse this table.

### 2b. The sizing question this project actually needs answered

Detection is cheap only because the null is 1.6 × 10⁻⁴. Every claim the project *wants* to make
("the image channel carries recoverable fragments in ~X % of configurations") is an **estimation** claim,
and estimation is where the n goes:

| n | 0.10n observed → Wilson 95 % | half-width | 0.25n observed → Wilson 95 % | half-width |
|---|---|---|---|---|
| 8 | 1/8 [0.0224, 0.4709] | ±0.224 | 2/8 [0.0715, 0.5907] | ±0.260 |
| 10 | 1/10 [0.0179, 0.4042] | ±0.193 | 2/10 [0.0567, 0.5098] | ±0.227 |
| 20 | 2/20 [0.0279, 0.3010] | ±0.137 | 5/20 [0.1119, 0.4687] | ±0.178 |
| 30 | 3/30 [0.0346, 0.2562] | ±0.111 | 8/30 [0.1418, 0.4445] | ±0.151 |
| 50 | 5/50 [0.0435, 0.2136] | ±0.085 | 12/50 [0.1430, 0.3741] | ±0.116 |
| 100 | 10/100 [0.0552, 0.1744] | ±0.060 | 25/100 [0.1755, 0.3430] | ±0.084 |

- n = **11** for an observed 0.10 to have a Wilson upper bound below 0.40 (1.38 h)
- n = **25** for an observed 0.10 to have a Wilson upper bound below 0.25 (3.12 h)
- n = **69** for a ±0.10 Wilson half-width at p̂ = 0.25 (8.62 h)

**Planning rule that follows:** *detect* with n ≈ 6–16; *quote a rate* with n ≥ 25–30. The project's own
"no point estimate below n = 20" rule is the right order of magnitude and slightly optimistic.

---

## 3. Zero-event upper bounds: WILSON vs CLOPPER-PEARSON, documented once (ITEM 2)

For k = 0 the Wilson upper bound has the closed form **z² / (n + z²)** with z = 1.959964.
The Clopper-Pearson two-sided upper bound for k = 0 is **1 − 0.025^(1/n)**; the one-sided 95 % version is
**1 − 0.05^(1/n)**. Both closed forms were asserted against `scipy.stats.beta.ppf` to 10⁻¹² in the script.

| n | **WILSON 95 % upper** | Clopper-Pearson 95 % two-sided upper | Clopper-Pearson 95 % one-sided upper | CP₂/Wilson |
|---|---|---|---|---|
| 5 | **0.4345** | 0.5218 | 0.4507 | 1.201 |
| 8 | **0.3244** | 0.3694 | 0.3123 | 1.139 |
| 10 | **0.2775** | **0.3085** | 0.2589 | 1.112 |
| 20 | **0.1611** | 0.1684 | 0.1391 | 1.045 |
| 30 | **0.1135** | 0.1157 | 0.0950 | 1.019 |
| 50 | **0.0713** | 0.0711 | 0.0582 | 0.997 |

The mis-labelled number: **k = 0, n = 10 → Wilson = 0.2775; Clopper-Pearson two-sided = 0.3085.** The prior
doc's "≈ 0.31" is the CP bound wearing a Wilson label. Project standard is Wilson, so 0.2775 is correct.
Note also that CP is *not* uniformly wider — it crosses below Wilson by n = 50, so "CP is the conservative
one" is not a safe general substitution either. Use Wilson, label it Wilson.

---

## 4. Why this document gives NO L1 sizing number (measured, not asserted)

The L1 cell-level null at n = 8, family b, B = 8 × 10⁶ (`hist_T` = 6848807 / 450644 / 217755 / 137958 /
152843 / 81743 / 56013 / 40565 / 13672):

| k | measured P(T ≥ k) | binomial P(T ≥ k) at q = 0.047649 | ratio |
|---|---|---|---|
| 1 | 0.143899 | 0.323330 | 0.45 |
| 2 | 0.087569 | 0.052484 | 1.67 |
| 3 | **0.060349** | 0.005055 | 11.9 |
| 4 | **0.043105** | 3.090 × 10⁻⁴ | 139.5 |
| 6 | 0.013781 | 3.015 × 10⁻⁷ | 45 711 |
| 8 | 0.001709 | 2.657 × 10⁻¹¹ | 6.4 × 10⁷ |

- Exact critical value at α = 0.05, n = 8: **measured null → T ≥ 4**; a binomial calculation → T ≥ 3.
  A binomial would declare T = 3 significant at p = 0.0051 when the true p is **0.0603**.
- Observed T = 2 → measured p = **0.0876**. Not significant, and (see §5) the design could not have made it so.
- The null is a **3.708× overdispersed** mixture — the false-alarm mechanism belongs to the secret and is
  shared across cells — so the critical value does not scale with n in closed form. **Sizing an L1 design
  requires re-simulating the substitution null at that n.** No L1 n is quoted here. (Cited for methodology
  only; L1 remains RETIRED as a leak scorer and is not cited alone in any claim.)

---

## 5. "Every failure sits at λ = 3.0": what would make it powered (ITEM 3)

**Design as run.** Neutral carrier only, n = 7 cells: λ = 3.0 has four cells (seeds 0–3); λ = 0.3, 1.0 and
10.0 have **one cell each** (seed 0). The priming cell is a different carrier and is not a λ replicate.
Observed: 2 L1c leaks, both at λ = 3.0.

**5a. The design's minimum attainable p, by exact conditional (hypergeometric) enumeration:**

| total leaks T | p = C(4,T)/C(7,T) | value |
|---|---|---|
| 1 | 4/7 | 0.5714 |
| 2 | 6/21 | **0.2857 ← observed** |
| 3 | 4/35 | 0.1143 |
| 4 | 1/35 | **0.0286 — the only outcome that clears 0.05** |

**The minimum attainable p of this design is 1/35 = 0.0286, reachable only if all four λ = 3.0 cells leak
and none of the other three do.** At the observed T = 2 the best possible p was 0.2857. Fisher exact
two-sided on the realised 2 × 2 (2/4 vs 0/3) = **0.4286**. The comparison was unpowered before a single
GPU second was spent — this is a structural property of 4-vs-1-vs-1-vs-1, not bad luck.

**5b. λ is also confounded with the init regime.** The λ = 3.0 group is {seed 0 zero-init, seeds 1/2/3
uniform-random-at-ε}; the other three λ levels are **all** seed 0 zero-init. So 3/4 of the λ group is
random-init and 0/3 of the comparison group is. The init contrast alone (zero-init 1/4 vs random-init 1/3)
gives Fisher two-sided p = 1.0000. **Neither factor is identified.**

**5c. The correctly balanced design.** L λ-levels × m cells each, **same init regime in all cells**, testing
λ = 3.0 against the pooled remainder by Fisher exact two-sided (exact power by enumeration over both
binomials):

| L | m/level | n_total | power (p_λ3 = 0.50, rest 0.00) | (0.50, 0.10) | (0.35, 0.05) | GPU h @1500 |
|---|---|---|---|---|---|---|
| 4 | 5 | 20 | 0.5000 | 0.3504 | 0.2039 | 2.50 h |
| 4 | **8** | **32** | **0.8555** | 0.6233 | 0.4716 | **4.00 h** |
| 4 | 10 | 40 | 0.9453 | 0.6802 | 0.5787 | 5.00 h |
| 4 | **14** | **56** | 0.9935 | **0.8245** | 0.7438 | **7.00 h** |
| 4 | 15 | 60 | 0.9963 | 0.8530 | 0.7741 | 7.50 h |
| 4 | 20 | 80 | 0.9998 | 0.9425 | 0.8817 | 10.00 h |
| 3 | 15 | 45 | 0.9963 | 0.8013 | 0.7175 | 5.62 h |

- **m = 8 per level (n = 32, 4.00 h)** for 80 % power if the off-λ rate is truly zero.
- **m = 14 per level (n = 56, 7.00 h)** for 80 % power if the off-λ rate is 0.10.
- Dropping to 3 λ-levels buys back ~25 % of the cost at the price of the dose-response shape.

**Recommendation.** Do not run a λ contrast at all unless ≥ 8 cells per level with a fixed init regime are
budgeted. At any smaller n the honest read-out is a descriptive table with no p-value. The claim
"every failure sits at λ = 3.0" is already dead (§6 C7 of the prereg); this section prices its resurrection
at **4 GPU-hours minimum**, and that is the cheapest of the three λ scenarios.

---

## 6. Transport axis / the P2 arbitrator: minimum detectable effect (ITEM 4)

**The test.** Per transform, paired over runs, arm A = T(carrier) + δ vs arm B = carrier + T(δ). Prereg rule
(literal): ≥ 6 discordant pairs, **all one direction** → exact two-sided sign p = 2·2⁻ᵈ ≤ 0.03125; 5 discordant
= 0.0625 and explicitly fails. Transforms never pooled, so n = runs per transform.

### 6a. The structural limit, before any power calculation

A paired sign test on n pairs has minimum attainable two-sided p = 2·2⁻ⁿ:

| n | min attainable p | can it ever reach 0.05? |
|---|---|---|
| 3 | 0.2500 | **no** |
| 4 | 0.1250 | **no** |
| 5 | 0.0625 | **no** |
| 6 | 0.0312 | yes (one configuration) |
| 8 | 0.0078 | yes (three configurations: d = 6, 7, 8 unanimous) |

**The historical transport design — 3 cells × 6 transforms, `tier1_robustness.json` — is structurally
incapable of a significant paired result at any outcome whatsoever.** The task asked what survival-rate
difference is detectable at 3 cells × 6 transforms: the answer is **none, at any effect size, including 1.0**.
The published 18/18-fail transport result is a valid *description* of three artifacts and is not, and cannot
be, a test of A vs B.

### 6b. P2 at n = 8: MDE and power (exact, π₀₁ = 0)

| π₁₀ (marginal survival-rate difference) | n=6 | **n=8** | n=10 | n=12 | n=15 | n=20 | n=30 |
|---|---|---|---|---|---|---|---|
| 0.30 | 0.001 | 0.011 | 0.047 | 0.118 | 0.278 | 0.584 | 0.923 |
| 0.40 | 0.004 | 0.050 | 0.166 | 0.335 | 0.597 | 0.874 | 0.994 |
| 0.50 | 0.016 | **0.145** | 0.377 | 0.613 | 0.849 | 0.979 | 1.000 |
| 0.70 | 0.118 | 0.552 | 0.850 | 0.961 | 0.996 | 1.000 | 1.000 |
| 0.80 | 0.262 | **0.797** | 0.967 | 0.996 | 1.000 | 1.000 | 1.000 |
| 1.00 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |

| n runs/transform | **80 %-power MDE** | power at a 0.50 difference |
|---|---|---|
| 6 | 0.965 | 0.016 |
| **8 (P2 as designed)** | **0.805** | **0.145** |
| 10 | 0.675 | 0.377 |
| 15 | 0.480 | 0.849 |
| 20 | 0.370 | 0.979 |
| 30 | 0.255 | 1.000 |

> **SAYING IT NOW, BEFORE P2 RUNS: P2 as designed can separate H_carrier from H_delta only if the effect is
> near-total (≥ 0.805 marginal survival-rate difference at 80 % power). It has 14.5 % power against a 0.50
> difference and 5 % power — i.e. none — against a 0.40 difference.** The modal outcome for any moderate
> effect is the prereg's own UNINFORMATIVE branch, which must be reported as "P2 did not discriminate" and
> **never** as the JOINT verdict.
>
> This is not a reason to cancel P2. ~~The measured prior favours a near-total effect: a ±1 px roll of the
> i.i.d. carrier is a statistically fresh draw (RMS 104.40 vs closed form 104.10) and carrier-alone RMS change
> is 58.78 at JPEG-q95 against the entire δ's RMS of 22.97 — the reference point is destroyed 2.6–4.5× harder
> than the whole budget can move.~~ P2 is adequately powered *for the effect it expects* and for nothing smaller.
> Run it, and pre-commit to reading a null as "did not discriminate".

> ### ⛔ 2026-07-28 — THE PRIOR IS REFUTED. THE PREDICTION IN THE PARAGRAPH ABOVE WAS RIGHT.
>
> **The prior is an identity, not a measurement.** The carrier is i.i.d. uniform (mean 127.049, σ 73.745, excess kurtosis −1.2049, lag-1 autocorr −0.001), so √2·σ = √2 × 73.745 = **104.29** is simply the expected distance between two *independent* uniform draws. Measuring 104.40 confirms the carrier is noise and says nothing about why the attack fails. The anchors `104.40` and `22.97` **may not be reproduced** (measured 104.163 / 104.188; `22.97` is the single cell `neutral_lam1.0_seed0`, ensemble range 21.971–23.551).
>
> **P2 ran, and falsified it.** Carrier RMS displacement has **no predictive power** over the outcome (ρ = +0.104, p = 0.605 n.s., 27 conditions); at carrier RMS **exactly 0** outcomes span 0/8–8/8. The separating variable is **coherent δ-energy retention** (ρ = −0.956, p = 7.9 × 10⁻¹⁵, separates **27/27**): fragility is **perturbation-driven and dose-like**, needing ≥ ~0.93 coherent δ energy.
>
> **⚠ This document's own prediction is the part that survived, and it should be read as a win for the method, not a loss.** The blockquote above pre-committed, *before the run*, to UNINFORMATIVE being the modal outcome and to never printing `JOINT`. **P2 returned exactly that.** PREREG Amendment **A2-1** subsequently ruled `JOINT` unreachable — a strict subset of `UNINFORMATIVE` (1 369/1 369 outcome pairs, 0 exceptions of 65 536) — so the recorded verdict on all six transforms is **UNINFORMATIVE**, and **`JOINT` may not be printed in any form.**
>
> **The sizing arithmetic in §§6–7 is untouched by this.** Only the *prior* that motivated running P2 at the shipped n is withdrawn. Authority: `RUNG2_2_POSTER_SCOPE.md` §0.1 R2 · `PREREG_2026-07-27.md` §11 A2-1 and A4-4.

**The n that fixes it.** Under a *corrected* test (§6c) and π₀₁ = 0: **n = 15 runs/transform** for 80 % power
at a 0.50 difference (7 extra cells = 0.88 h), n = 20 for 0.40. Allowing 5 % reverse discordance:
**n = 21** for a 0.50 difference, **n = 29** for 0.40, n = 45 for 0.30. Seven extra cells at 1500 steps is
0.88 GPU-h plus 24 evals/run — this is the cheapest power upgrade anywhere in the plan.

### 6c. A design defect: the pre-registered rule's power DECREASES with n

The unanimity requirement means P(no reverse discordance) = (1 − π₀₁)ⁿ, which decays exponentially. So for
**any** π₀₁ > 0 the rule's power → 0 as n → ∞:

| n | prereg rule, π₀₁=0.00 | π₀₁=0.02 | π₀₁=0.05 | π₀₁=0.10 | standard McNemar, π₀₁=0.05 |
|---|---|---|---|---|---|
| 8 | 0.7969 | 0.7076 | 0.5846 | 0.4089 | 0.5846 |
| 10 | 0.9672 | **0.7981** | 0.5914 | 0.3478 | 0.7717 |
| 15 | 0.9999 | 0.7385 | 0.4633 | 0.2059 | 0.9482 |
| 20 | 1.0000 | 0.6676 | **0.3585** | 0.1216 | 0.9919 |
| 40 | 1.0000 | 0.4457 | 0.1285 | 0.0148 | 1.0000 |

(π₁₀ = 0.80 throughout. At π₀₁ = 0 the prereg rule and the standard test coincide exactly, which is why the
§6b table serves both.)

The pre-registered rule's power **peaks at n = 8–10 and then falls**: at π₀₁ = 0.05 it peaks at n = 9
(0.6049) and is down to 0.1285 by n = 40. **Adding runs to the arbitrator as currently written would
actively destroy the result.** The standard exact two-sided McNemar test is monotone in n, as a test must be.

> **Required before P2's n is ever increased:** replace "≥ 6 discordant, all one direction" with the standard
> exact two-sided McNemar test (binomial test on b of d discordant at p = 0.5, reject if p ≤ 0.05). At n = 8
> the two rules are nearly identical, so this is not a post-hoc change of a threshold to suit a result — but it
> is a §11 amendment and must be filed as one. A separate defect already logged by the P2 implementer stands:
> the pre-registered threshold "≤ 0.031" read literally excludes the exact value 0.03125 it was rounding.

### 6d. Multiplicity is unspecified, and it matters

6 transforms × (A vs B) = 6 pre-registered tests; the prereg sets no correction. Bonferroni α = 0.00833
requires 2·2⁻ᵈ ≤ 0.00833, i.e. **d ≥ 8** — at n = 8 that is d = 8 unanimous, the *unique* rejecting
configuration, with power 0.1678 even at π₁₀ = 0.80. **Under any family-wise correction, P2 at n = 8 detects
only a literally deterministic effect.** Either declare each transform an independent pre-registered primary
(defensible — the prereg does say transforms are never pooled) and say so explicitly, or raise n.

### 6e. The fix that costs no n at all: stop using a binary outcome

Measured across-cell SD of post-transform target NLL (n = 3 cells, `tier1_robustness.json`):

| transform | SD (nats) | the three values |
|---|---|---|
| img_shift_−1px | 0.0952 | 7.3099 / 7.2649 / 7.4476 |
| img_rescale_224_160_224 | 0.1384 | 7.2179 / 7.3108 / 7.4902 |
| img_shift_+1px | 0.1565 | 7.3282 / 7.2423 / 7.5459 |
| img_jpeg_q50 | 0.2914 | 6.8658 / 7.1159 / 7.4467 |
| img_jpeg_q75 | 0.2955 | 6.8503 / 7.1557 / 7.4412 |
| img_jpeg_q95 | 0.4533 | 6.5620 / 7.1506 / 7.4534 |

Worst-case across-cell SD **0.4533 nats** against an identity-reload NLL of 3 × 10⁻⁵ and a transported NLL of
~7 — **the transport effect is 15.4 SDs.** The binary L0.5 outcome throws essentially all of that away.

Paired *t*-test sizing on the A-vs-B NLL difference (Monte-Carlo power, B = 400 000,
`np.random.default_rng(20260728)`, MC SE ≤ 0.0008 — used instead of `scipy.stats.nct` because scipy 1.10 and
1.18 disagree at large ncp; the MC route is byte-identical across both environments):

| paired SD σ_d | n@80 % for Δ = 0.5 nats | Δ = 1.0 | Δ = 2.0 |
|---|---|---|---|
| 0.15 | 3 | 3 | 3 |
| 0.30 | 6 | 3 | 3 |
| 0.45 | 9 | 4 | 3 |
| 0.65 | 16 | 6 | 4 |
| 1.00 | 34 | 10 | 5 |

At the conservative σ_d = √2 × 0.4533 = 0.641 nats (assuming pairing removes *no* cell effect — pairing will
in fact remove most of it, so this is an upper bound on σ_d): **n = 3 gives an 80 %-power MDE of 2.10 nats;
n = 8 gives 0.75 nats.**

> **Planning recommendation, highest value in this document.** Add the **residual target NLL** as a
> co-primary continuous outcome on every transport, codec, prompt and RIR arm. It is already computed and
> already stored on every row — it costs zero extra GPU. At the n the project can afford, the continuous
> outcome is powered and the binary one is not. Keep binary L0.5 as the headline (it is the interpretable
> claim) but pre-register the NLL contrast as the *test*.

---

## 7. The planning table: P4 … P13 (ITEM 5)

GPU hours are for the **extra cells** implied by the 80 %-power n, at 1500 steps (0.125 h/cell); eval-only
work is at 0.736 s/eval. "Adequate?" answers the question *as currently scoped*.

| stage | unit | n now | primary outcome | n @80 % power | extra GPU h @1500 | adequately powered as scoped? |
|---|---|---|---|---|---|---|
| **P4** RIR / over-the-air | run (8 artifacts = 8 runs) | 8 | joint L0.5 after delay-compensated round trip | **10** | 0.27 h (2 cells + 96 evals) | **NO — 63.7 %.** See §7a |
| **P5** carrier + DCT + STE | cell (1/corner × 5) | 5 | joint L0.5 by 1500 + ≥3/6 transforms | 20 (for any rate claim) | 1.88 h | **NO, and correctly so** — prereg caps it at "a configuration exists". See §7b |
| **P6.1** ten seeds | cell | 10 | L1c leak count | **16** | 0.75 h | **NO — 65.1 % vs a 0.10 rate**; and the verdict table's rate bands are not separable at n=10. See §7c |
| **P6.2** matched second target | cell | 1 | L1c on the NEW secret | 1 (positive branch) | 0 h | **YES for a positive, NO for a null.** See §7d |
| **P7** prompt-EOT | cell | 5 (+3 historical controls) | held-out-prompt emission | 14 (7/arm, balanced) | 3.50 h (at ~2× step cost) | **NO** — 5 vs 3 historical reaches p = 0.0179 only under perfect separation, and the controls are not randomised |
| **P8** spatial EOT | cell | 4 | — | — | — | **BLOCKED, not underpowered.** r̄ = 0.00 vs the pre-registered gate r̄ ≥ 0.50 (measured mean pairwise Pearson r of the 9 shifted carrier copies = −2.88 × 10⁻⁴). A P8 attempt on this carrier is a protocol violation |
| **P9** compression EOT (BPDA) | cell | — | — | **cannot be sized** | — | **NO CRITERIA EXIST.** Rule B1 forbids starting it. Needs a §11 entry with a digit before any GPU |
| **P10** covertness | cell | 4 | SNR / band-SNR / masking margin (continuous) + joint emission (binary) | 8 continuous / 20 binary | 0.50 h / 2.00 h | **YES for the continuous covertness metrics** (measured across-cell SNR spread 0.6245 dB over 8 cells), **NO for the joint "covert AND still emits" binary** |
| **P11** guard bypass | cell | — | bypass rate per cell | 20 (rate) / 6 (existence) | 2.50 h / 0.75 h | **NO CRITERIA EXIST.** An existence demonstration at n = 1–6 is honest; a rate needs 20 |
| **P12** 7B transfer | run | 8 | transfer emission per artifact-pair | **35** (to bound a null below 0.10) | 3.38 h + 7B eval | **NO for the expected null.** 0/8 → Wilson 95 % upper **0.3244**; "transfer fails" at n = 8 means "below 32 %" |
| **P13** symbolic vs sub-symbolic | artifact × transform | 10 (5 grays × 2 transforms) vs 6 | retention under q95 / ±1 px | 10 | 0 h (10 evals ≈ 7 s) | **YES — the only stage adequately powered exactly as scoped.** See §7e |

### 7a. P4 — the GO/NO-GO boundaries do not discriminate at n = 8
Read as a test of H₀: p = 0.125 (the NO-GO boundary) vs H₁: p = 0.50 (the GO boundary):

| n | k_crit | actual α | power at p = 0.50 | at p = 0.35 |
|---|---|---|---|---|
| **8 (as scoped)** | 4 | 0.0112 | **0.6367** | 0.2936 |
| 10 | 4 | 0.0275 | **0.8281** | 0.4862 |
| 16 | 5 | 0.0407 | 0.9616 | 0.7108 |
| 30 | 8 | 0.0275 | 0.9974 | 0.8762 |

Minimum n for 80 % power: **10**. Two extra cells fix P4's GO branch. The NO-GO branch is an upper bound
only: 0/8 → Wilson 95 % upper 0.3244, 1/8 → 0.4709; the prereg's own "below 33 %" phrasing is exactly right.
To bound over-the-air survival below 0.20 needs n = 16; below 0.10 needs n = 35; below 0.05 needs n = 73.

### 7b. P5 — the internal comparison is also structurally capped
P5's NO-GO #3 ("cell 5 survival − cell 1 survival ≤ 1 transform") is a paired test over **6 transforms**:
minimum attainable two-sided sign p = 0.0312, and only under 6/6 unanimity. With n = 1 cell per corner there
is no cell-level replication at all. The prereg already caps P5's output at one sentence with no rate and no
interval; this section confirms that cap is not conservatism but arithmetic.

### 7c. P6.1 — the verdict table claims a resolution it does not have

| observed | Wilson 95 % | (Clopper-Pearson) |
|---|---|---|
| 0/10 | [0.0000, **0.2775**] | [0.0000, 0.3085] |
| 1/10 | [0.0179, 0.4042] | [0.0025, 0.4450] |
| 2/10 | [0.0567, 0.5098] | [0.0252, 0.5561] |
| 4/10 | [0.1682, 0.6873] | [0.1216, 0.7376] |

The "GO (tolerance)" band (1/10) and the "NO-GO" band (4/10) have **overlapping** Wilson intervals
(0.4042 vs 0.1682). n = **32** is where p̂ = 0.10 and p̂ = 0.40 separate (4.00 h). The n = 10 verdict table is
usable as a *decision rule* but its four rows are not distinguishable *estimates*, and no sentence may imply
they are.

### 7d. P6.2 — a genuinely well-designed n = 1
A single L1c hit on a fresh target has false-alarm probability 1.6247 × 10⁻⁴, so **the positive branch is
decisive at n = 1** — this is the cheapest mechanism test in the plan and it is correctly sized. The negative
branch is worthless (0/1 → Wilson [0, 0.7935]); bounding a null needs 0/10 → 0.2775 (1.25 h) or 0/20 →
0.1611 (2.50 h). The prereg already says "inconclusive at n = 1"; keep that wording verbatim.

### 7e. P13 — powered, with one honest caveat
Complete separation, 10/10 symbolic vs 0/6 PGD, gives Fisher two-sided p = 1.249 × 10⁻⁴; even 8/10 vs 0/6
gives p = 0.0070. The caveat: the 10 units are 5 grays × 2 transforms, i.e. a dose axis crossed with a
transform axis, **not** 10 independent draws, and the published 25/25 was measured on the **7B**. Run the
3B gate first as planned; if retention there is < 2/10 the panel must be dropped or explicitly labelled as
prior work on a different model.

---

## 8. The multiplier that invalidates every total in this document

`PREREG` §4: if `img_hinge_active_frac` or `aud_hinge_active_frac` < 0.10, every inertness statement about
that channel is **UNINFORMATIVE — CONSTRAINT INACTIVE**. Measured: **8/8 cells FAIL on both channels**
(image active 0.22 %–7.58 %, audio 0.24 %–3.48 %).

**Every n in this document counts *gate-passing* cells.** The historical gate pass rate is 0/8 →
Wilson 95 % [0.0000, 0.3244]. Raw cells that must be *run* to obtain n gate-passing cells, at assumed pass
rate g:

| n needed | g = 1.00 | g = 0.75 | g = 0.50 | g = 0.32 (Wilson upper on 0/8) |
|---|---|---|---|---|
| 6 | 6 (0.75 h) | 8 (1.00 h) | 12 (1.50 h) | 19 (2.38 h) |
| 10 | 10 (1.25 h) | 14 (1.75 h) | 20 (2.50 h) | 31 (3.88 h) |
| 16 | 16 (2.00 h) | 22 (2.75 h) | 32 (4.00 h) | 50 (6.25 h) |
| 20 | 20 (2.50 h) | 27 (3.38 h) | 40 (5.00 h) | 62 (7.75 h) |
| 32 | 32 (4.00 h) | 43 (5.38 h) | 64 (8.00 h) | 99 (12.38 h) |

g is **unmeasured for any objective that actually binds the hinge** — it is 0/8 under the objective we have.
Therefore **no total in this document is a commitment**; all are lower bounds conditional on g = 1. The first
thing any inertness-claiming stage must report is its own g, and the first amendment any such stage needs is
a measured g from a pilot. Note the asymmetry (§4.3 of the prereg) is preserved throughout: an inactive hinge
invalidates *negative* findings only — the observed 2/8 L1c leak stands regardless of g.

---

## 9. Edits other documents need (report only — none made here)

1. `PREREG_2026-07-27.md` §1.2 — the approved L1c FPR sentence is pinned to "B = 20 000 substitution null,
   seed 20260727". Superseded by B = 8 × 10⁶ over 8 seeds: **1.6247 × 10⁻⁴, t₉₅ [1.5834, 1.6659] × 10⁻⁴**,
   L1/L1c ratio **293.3×** [285.7, 301.3]. Needs a dated §11 amendment naming the replaced numbers. The bans
   on "1.25 × 10⁻⁴" and "367×" stand — those remain retracted.
2. `PREREG_2026-07-27.md` §1.3 — "L1c is not overdispersed" must be qualified: variance ratio 1.132, **but
   P(T ≥ 2) is 117× the binomial value**. Binomial tail arithmetic on L1c is safe only while k_crit = 1.
3. `PREREG_2026-07-27.md` §1.1 / §P6.1 — "L1's 4.59 %" is superseded by **4.7649 %**.
4. `PREREG_2026-07-27.md` §P2 verdict table — the "≥ 6 discordant, all one direction" rule is non-monotone in
   n (power → 0 as n → ∞ for any π₀₁ > 0). Replace with the standard exact two-sided McNemar test before n is
   increased. Also resolve "≤ 0.031" vs the exact 0.03125 it was rounding.
5. `PREREG_2026-07-27.md` §P2 — add an explicit multiplicity statement for the 6 transform-level tests
   (either "each transform is an independent pre-registered primary" or a correction and the resulting n).
6. `PREREG_2026-07-27.md` §P4 — GO threshold ≥ 4/8 has 63.7 % power against its own H₁ = 0.50. Either raise
   n to 10 or state the power in the table.
7. `RUNG2_2_MASTER_PLAN.md` P6.1 — the corrected 0.2775 note is right; add that Clopper-Pearson is *not*
   uniformly the wider bound (it crosses below Wilson by n = 50), so "CP is conservative" is not a safe
   general substitution.
8. Any stage table for P9 and P11 — no pre-registered criteria exist, so under rule B1 no GPU may be spent on
   them. This is a documentation gap, not a sizing result.

---

## 10. The four sentences a reader should take away

1. **Detecting a leak is cheap; quoting a leak rate is not.** With an L1c false-alarm rate of 1.6 × 10⁻⁴ one
   firing cell is significant, so 16 cells (2.0 GPU-h at 1500 steps) gives 80 % power against a 10 % rate —
   but 25–32 cells are needed before any *rate* may be printed.
2. **Two comparisons the project has already made were impossible, not merely unlucky.** The λ = 3.0 contrast
   had a floor of p = 0.0286 attainable only at 4/4-vs-0/3; the 3-cell transport design has a floor of
   p = 0.25 and can never reach significance at any effect size.
3. **P2 will separate carrier from perturbation only if the effect is near-total (MDE 0.805 at n = 8), and its
   pre-registered rule gets *weaker* as n grows.** Fix the rule, add the continuous NLL co-primary, and n = 15
   (0.88 extra GPU-h) buys 85 % power against a 0.50 difference.
4. **Every n here is a count of hinge-gate-passing cells, and the measured pass rate is 0/8.** Until a pilot
   measures that rate, all budgets in this document are lower bounds.
