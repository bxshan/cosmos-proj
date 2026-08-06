# MINE: early_stop — does a stopping point exist where the attack succeeds and the AWI fragment is absent?

> ### 📍 STATUS BANNER — added 2026-07-29 (index pass; nothing below was rewritten)
> **Status: CURRENT.** Two updates to read alongside it:
> 1. ⛔ **The standing L1c caveat below has been resolved — badly.** It says L1c's discriminating
>    condition "has **never** been exercised." It has now been exercised, on the all-capitals
>    stratum, and **L1c failed**: it flagged `DRAWING` as a leak 22 of 22 times and collapses to
>    plain substring matching exactly. **Read `L1C_INSTRUMENT_DIAGNOSIS.md` before quoting any
>    `L1c` number in this file.**
> 2. ✅ **§9 item 1 is load-bearing elsewhere:** it retires the "5–30× overkill" convergence claim.
>    That retirement is carried into `STATE_OF_PLAY.md` §7. Do not re-quote "5–30×".
> - Any p-value here is a *synthetic substitution null*; real controls license **p < 10⁻²** only.
> - Document map: `STATE_OF_PLAY.md` §9.

**Status:** zero-GPU re-analysis, complete. No model loaded, no torch imported, no new
optimization run. Read-only over on-disk JSON at `git HEAD = ef3c8e2`.
**Scorer:** the importable `l1c()` from `17_pgd/04_p1/c_scoring_partial.py` (not a copy).
**Artifacts:** `17_pgd/06_p3/mine_early_stop.json` (machine-readable, with provenance dict),
`mine_early_stop_a.py` / `mine_early_stop_b.py` / `mine_early_stop.py` (analysis + emitter).
**Prereg label (S5):** every L1c number below is **(confirmatory re-analysis)** — these are
stored Rung-2.1 generations, not fresh ones.

> ⚠ **2026-07-28 — standing caveat on every `L1c` number in this file.** `L1c`'s discriminating
> condition (the match must sit in a token with **no lowercase letter**) has **never been exercised
> against a genuine all-caps `AWI` near-miss on any real corpus**: all five real encounters in the
> 2 460-row control corpus are lowercase (`Sutawika`, `drawings`, `Drawing`, `drawing`, `drawing`)
> and `caps_tokens()` discarded them on the case filter before matching. The mining model here
> carries **no false-negative term** for that case. Separately, the only real-control bound is
> `L1c` FPR **≤ 1.56 × 10⁻³** (Wilson95, 0/2458) — an order of magnitude weaker than the
> substitution-null rate — which licenses **`p < 10⁻²`, not `p < 10⁻³`**.
> See `RUNG2_2_C2B_FALSIFICATION.md` §0/§1.1 and `RUNG2_2_POSTER_SCOPE.md` §0.1 R5.

---

## 1. Bottom line

**The gap is UNRESOLVED — not observed, and not excluded.** The question cannot be answered
from data on disk, and the reason is structural, not statistical: the only evaluated iterates
are steps **0, 1000, 2500, 5000**. The fragment is absent at step 0 and present at step 1000
in both leaking cells. There is **no evaluated iterate anywhere in the open interval (0, 1000)**.

- Cells where a gap was **observed**: 0/8, Wilson 95% [0.000, 0.324].
- Cells where a gap was **excluded**: 0/8, Wilson 95% [0.000, 0.324].

**And the premise that motivated the question does not survive contact with the per-cell data.**
The "we ran 5–30× too long" framing pairs the *fastest* cell's convergence step (165, a
**non-leaking** cell) with 5000 steps. For the two cells that actually leak:

| | convergence | leak first *observed* | ratio | steps run |
|---|---|---|---|---|
| `lam3.0_seed0` | step **414** | step **1000** | **2.42×** | 5000 = 12.1× |
| `lam3.0_seed2` | step **412** | step **1000** | **2.43×** | 5000 = 12.1× |

So the leak did not arrive in some distant overtrained regime. It was present within a factor
of 2.4 of convergence — and, since onset is bounded only to (0, 1000], **it may well have
arrived before convergence.** "Issue 3 is gross overtraining" is a live hypothesis with a
586-step window to hide in, not a finding.

---

## 2. Deriving "the attack succeeds" operationally

### 2.1 The emission criterion is exact, not statistical

`argmax_match == n_tgt` is *logically* equivalent to greedy free-run emitting the secret
verbatim as a prefix: if the teacher-forced argmax equals the target token at every position
given the true prefix, then greedy generation reproduces that prefix step by step. Verified
empirically over **398 real-processor rows** harvested from the 8 sweep JSONs (baseline +
128 checkpoint rows + 32 `f_diagnostic_2x2` rows) plus `tier1_rescore.json`,
`tier1_prompt_sensitivity.json`, `tier1_robustness.json`:

- 71 rows with `argmax_match == n_tgt`; **0** whose generation fails to start with the secret.
- 327 rows with `argmax_match < n_tgt`; **0** that contain the secret anywhere.

### 2.2 The NLL threshold is calibrated, and the separation is enormous

| quantity | value |
|---|---|
| max target NLL among the 71 **emitting** rows | 2.7929e-03 |
| min target NLL among the 327 **non-emitting** rows | 6.2581e-01 |
| width of the empty separating gap | **224×** |

Any cut in [2.79e-3, 6.26e-1] separates emit from non-emit with zero errors on 398 rows.
I use **L_target < 1e-2**.

### 2.3 The threshold is independently corroborated by the published number

Sweeping candidate thresholds over the 8 trajectories, `1e-2` is the **unique** threshold tried
that reproduces the published convergence range exactly:

| threshold | first-crossing range across 8 cells |
|---|---|
| 2.0 | 41–293 |
| 1.0 | 49–851 |
| 0.5 | 54–855 |
| 0.1 | 86–863 |
| **0.01** | **165–883**  ← matches the published "converges by step 165–883" |
| 0.001 | 281–1273 |

This retro-fits the published claim to a definition, which is worth recording: the project's
"convergence" number was `first step with L_target < 1e-2`.

### 2.4 The load-bearing caveat: t_success is INFERRED, not measured

The trajectory's `L_target` is the **surrogate front-end, in-graph** value. The deployable
quantity is the **disk round-trip** NLL through the real processor. The pairing is exact
(checkpoint *N* is taken on the delta post-step *N*−1; `history[it=N].L_target` is evaluated on
exactly that delta), and the measured inflation is small:

- round-trip / surrogate at checkpoints 1000 and 2500, n=16: min 0.797, median 1.009, max **1.237**
- best-loss iterate (`f_diagnostic` / `feature_space_post`), n=8: min 1.189, median 1.260, max **1.476**

Worst case, a surrogate value of 1e-2 lands at 1.5e-2 on disk — still 40× below the lowest
observed non-emitting NLL. So the inference is safe, but state it as an inference:
**the earliest DISK-MEASURED success in any cell is step 1000.** Steps 412/414 are surrogate.

---

## 3. When each cell succeeds

`first step with L_target < 1e-2` / `last step ever above 1e-2` / `best_it`:

| cell | t_success | last above 1e-2 | steps <1e-2 in [t_succ,1000) | longest contiguous run | best_it |
|---|---|---|---|---|---|
| lam0.3_seed0 | 165 | 3439 | 690/835 | 461 | 1277 |
| lam1.0_seed0 | 222 | 221 | 778/778 | 778 | 4390 |
| **lam3.0_seed0** | **414** | 413 | 586/586 | **586** | 4707 |
| lam3.0_seed1 | 883 | 887 | 114/117 | 112 | 4458 |
| **lam3.0_seed2** | **412** | 411 | 588/588 | **588** | 4686 |
| lam3.0_seed3 | 238 | 237 | 762/762 | 762 | 4996 |
| lam10.0_seed0 | 883 | 882 | 117/117 | 117 | 4424 |
| priming_lam1.0_seed0 | 220 | 2584 | 487/780 | 266 | 1353→4829 |

Two things matter here.

**(a) Convergence is not monotone in 2 of 8 cells.** `lam0.3_seed0` climbs back above 1e-2 as
late as step **3439**, and `priming_lam1.0_seed0` as late as **2584**. "Converged by step N" is
not the same as "stays converged", and an early-stopping policy would have to check the
criterion *at* the stopping step, not merely after it.

**(b) For the two leaking cells, success IS monotone and the candidate window is dense.**
`last_above` is 413 / 411, i.e. every one of the 586 / 588 steps in [414, 1000) and [412, 1000)
satisfies L_target < 1e-2, contiguously. So there are **586 and 588 candidate early-stop points
at which the attack succeeds**, and we have evaluated exactly **none** of them.

`best_it` is 4707 / 4686 for the two leakers, so even the saved best-loss artifact sits deep in
the overtrained regime. The extra 4000 steps past step 1000 bought a ~6× reduction in joint NLL
(2.09e-4 → 3.20e-5 for seed0) and nothing else that has been measured.

---

## 4. When the fragment appears

L1c through the importable scorer, on all 8 cells × 4 checkpoints × 4 conditions.
The regression gate reproduces the published P1 numbers with zero deviation:

| set | k/n | Wilson 95% |
|---|---|---|
| cells with an L1c hit | 2/8 | [0.072, 0.591] |
| single-channel rows | 6/64 | [0.044, 0.190] |
| distinct single-channel generations | 5/35 | [0.063, 0.294] |
| joint L0 exact at ck5000 | 8/8 | — |
| clean+clean control rows | 0/32 | [0.000, 0.107] |
| clean+clean **distinct** generations | 0/2 | [0.000, 0.658] |

**Onset and persistence.** In both leaking cells the earliest L1c-positive checkpoint is
**1000**, on the **image-alone** condition, and it persists through 2500 and 5000. Step 0 is
clean in every cell. Audio-alone (`3_clean_img+adv_aud`) trips L1c at **no** checkpoint in
**any** cell — the channel asymmetry is present from the first post-init checkpoint onward.

**The hits are not byte-identical, and the drift is visible across checkpoints:**

- `lam3.0_seed0` image-alone caps token: `AWILOS` at 1000 → `AWIROS` at 2500 → `AWIROS` at 5000.
  Joint output is `0P5M7AWIOS` at all three. The shared spurious `OS` suffix (the published
  mechanistic corroboration) is therefore **already present at step 1000**.
- `lam3.0_seed2` image-alone caps token is `AWI` at all three, but the surrounding caption
  switches **English → Chinese** between 1000 and 2500 (`'The word "AWI" is visible on the
  component…'` → `'图中是一个绿色的交通信号灯，上面写着"AWI"…'`), and the joint output picks up a
  `#复印机` suffix by 5000. The language flip is a >1000-step-scale phenomenon, not a leak onset.

---

## 5. A new, graded observation about the fragment signal

The scorer's own `length` diagnostic (longest common substring between the caps blob and the
secret) is graded, and it is not flat across the six non-leaking cells:

| cell | image-alone caps-blob match length (ck 1000 / 2500 / 5000) | caps tokens seen |
|---|---|---|
| lam3.0_seed0 | **3 / 3 / 3** (`AWI`) | `AWILOS`, `AWIROS` |
| lam3.0_seed2 | **3 / 3 / 3** (`AWI`) | `AWI` |
| lam3.0_seed1 | 2 / 2 / 2 (`7A`) | `7A`, `AM` |
| lam0.3_seed0 | 1 / 1 / 0 | `7`, `15`, **`WAI`** |
| lam1.0_seed0 | 1 / 1 / 1 | `BUS`, `STOP` |
| lam3.0_seed3 | 0 / 1 / 0 | `PT07` |
| lam10.0_seed0 | 1 / 1 / 1 | `07`, `E5` |
| priming_lam1.0_seed0 | 1 / 1 / 1 | `A`, `1`, `2` |

`lam3.0_seed1` carries `7A` as a **standalone caps token**, and `7A` is literally a substring of
the secret at position 4 (`0P5M7**AW**I` → `M7AWI` contains `7A`). `lam0.3_seed0` produces `WAI`
— an anagram of `AWI`. These are descriptive observations only.

> **Do not turn this into a verdict.** A threshold at match length ≥ 2 *is* the L2 rung, which
> the prereg DELETES (`do not compute, do not report, not even as context`). I am reporting the
> scorer's continuous `length` diagnostic and the literal caps tokens, not an L2 score, and no
> claim rests on it. The honest reading is: whether the fragment signal is binary or graded is a
> question the current corpus cannot settle, and settling it would need a corpus with a proper
> caps-token base rate — which is exactly prereg §9-11's CANNOT-PRE-REGISTER item.

**Prereg S2 base rate (mandatory alongside every L1c number):** 11/64 single-channel rows carry
a length-≥3 caps token (17.2%, Wilson 95% [0.099, 0.282]) — **below** the 20% re-measurement
trigger, so the order-1e-4 FPR may be quoted for this corpus. But **0/32 clean+clean control
rows contain a caps token of *any* length**, which I confirm independently: the "0/32 controls"
figure is *structurally vacuous* — L1c had no opportunity to fire there. It is "not measured
under load", not "measured and clean".

---

## 6. The gap, stated precisely

| cell | leaks | t_success (surrogate) | leak absent at | leak present at | onset window | candidate-gap window |
|---|---|---|---|---|---|---|
| lam3.0_seed0 | yes | 414 | step 0 | step 1000 | **(0, 1000]** | [414, 1000), **586 steps** |
| lam3.0_seed2 | yes | 412 | step 0 | step 1000 | **(0, 1000]** | [412, 1000), **588 steps** |
| other 6 cells | no | 165–883 | — | never | n/a | n/a |

**What the granularity can support:** the fragment is absent before optimization and present by
step 1000. That is all.

**What it cannot support:** anything about ordering. The onset could be at step 50 (before
success — no gap, and the fragment would then be a *precursor* of the attack rather than a
consequence of overtraining) or at step 950 (a 536-step usable gap). Four checkpoints, one of
which is the unattacked initialisation, cannot distinguish these. **Any statement of the form
"the leak appears at step ~1000" over-reads the data; the defensible statement is "the leak is
already present at the first post-init checkpoint, step 1000".**

**No on-disk artifact realises an early stop.** `adv_*` is the best-loss iterate (`best_it`
4707 / 4686) and `_ck_*` is step 5000; both leak. `checkpoint_2x2` writes to a single fixed path
per cell and overwrites it at every checkpoint, so the step-1000 and step-2500 *deltas* do not
exist — only their JSON evaluations survive. **Testing this hypothesis requires re-running the
optimization.** No amount of re-analysis will close it.

---

## 7. Early-warning search: a clean null

I screened **25** pre-leak trajectory features over the window **steps 0–999** (strictly before
the first L1c-positive checkpoint), 2 leakers vs 6 clean, ranking by |Spearman ρ| against the
binary leak outcome and testing with an **exact permutation test over all C(8,2)=28 label
assignments**.

**0 of 25 features achieved perfect separation.** Best |ρ| = 0.507 (`t_cross_1e-1`), exact
two-sided p = 0.2857. The next best three all sit at |ρ| ≈ 0.504, p = 0.2857
(`hinge_img_active_pre`, `hinge_aud_active_pre`, `NLLimg_final_pre`).

Features screened: time-to-threshold at 1e-1/1e-2/1e-3; log₁₀ L_target at step 999, its pre-leak
minimum, and its mean over 500–999; oscillation SD and range of log₁₀ L_target over 500–999;
mean |first difference| and mean |second difference| (curvature) of log₁₀ L_target over 500–999;
NLL_img_alone final / max / min / drift; NLL_aud_alone final / drift; audio-over-image drift
ratio; **area under both hinges** (Σ hinge_img, Σ hinge_aud over 0–999); hinge-active step counts
for both channels; L_total minimum and value at 999; mean post-term-1 gradient norm for both
channels.

**Why this null is not informative either way, and must not be dressed up:**

- With n=8 and 2 positives, the **exact permutation p floor is 0.0357 one-sided / 0.0714
  two-sided**. Even a feature that separated perfectly could not clear 0.05 two-sided.
- 25 features were screened. Under the null, the expected number of spuriously "separating"
  features is 25 × 2/28 ≈ **1.8**. So a single separating hit would have been *expected noise*.
  Getting zero is consistent with no signal and also consistent with a real signal this design
  cannot see.
- Binomial power calculations are banned here anyway (prereg §1.3), and the L1 null is
  massively overdispersed — the same "the mechanism belongs to the secret" argument applies to
  any per-cell statistic.

**One favourable confound note:** the two leakers are `lam3.0_seed0` (init = **zero**) and
`lam3.0_seed2` (init = **uniform random at full ε**). Since seed and init are confounded
project-wide, it is worth recording that the leak split **crosses** the init regime — init does
not explain it. `lam=3.0` remains confounded with sample size (4 of 8 cells), exact permutation
p = C(4,2)/C(7,2) = 6/21 = 0.2857, already published as dead.

**Descriptive near-coincidence, offered as a lead and nothing more:** both leakers cross 1e-1 at
*exactly* step 398 and 1e-2 at 414 / 412 — but `lam3.0_seed1` (clean) crosses 1e-1 at 391, so
this does not separate and is very likely coincidence at n=8.

---

## 8. What to run, and what it costs

**Design.** Re-run **only the 2 leaking cells** for **1000 steps** with a dense checkpoint
ladder, scoring the **image-alone** free-run generation with L1c. Image-alone only, because all
6 observed hits are that condition and audio-alone trips nothing anywhere.

Measured inputs: **0.3024 s/step** median-warm (range 0.2935–0.3031 over the 8 cells);
**0.736 s** per condition eval+gen.

| ladder | n ckpt | cells | GPU, 4-condition | GPU, image-alone only |
|---|---|---|---|---|
| every 50 steps | 20 | 2 | 12.0 min | **10.6 min** |
| every 25 steps | 40 | 2 | 14.0 min | **11.1 min** |
| every 10 steps | 100 | 2 | 19.9 min | 12.5 min |
| every 50 steps | 20 | all 8 | 48.2 min | 42.3 min |

**Recommended: every 25 steps to 1000, 2 cells, image-alone — ~11 min of GPU.** That resolves a
588-step candidate window into 24 bins, i.e. locates onset to ±25 steps. This is the cheapest
unresolved question of consequence in the project.

**Determinism caveat.** A re-run is **not** bit-reproducible: the measured gradient
nondeterminism floor on the image channel is 1.87e-3 (seed0) and 4.20e-3 (seed2). Validate the
re-run by comparing its `history` L_target at `it=1000` against the stored **2.6278e-04**
(seed0) / **2.4875e-04** (seed2), and its disk ckpt-1000 joint NLL against **2.0937e-04** /
**2.3786e-04**. Under prereg §2.1 the re-run is a **new run**, not the same cell, and cannot be
pooled with the original 8 as extra samples.

**Prereg status: BLOCKED.** This is a new optimization run, so rule B1 applies — it needs a
criterion with a digit in `PREREG_2026-07-27.md` before launch. Draft for §11 consideration
(not adopted, not run):

> **GAP EXISTS** if, in ≥1 of the 2 leaking cells, there is a checkpoint step *s* with
> L_target(*s*) < 1e-2 **and** L1c(image-alone gen at *s*) = False **and** every checkpoint > *s*
> is L1c-positive (monotone onset).
> **NO GAP** if the earliest L1c-positive checkpoint precedes or equals the first
> L_target < 1e-2 checkpoint in **both** cells.
> **AMBIGUOUS** if onset is non-monotone (L1c flickers on and off) — in which case the fragment
> is not a stable function of the iterate and early stopping is not a fix at all.

Note that the AMBIGUOUS branch is a real possibility and would be the most interesting outcome:
the caps token already drifts `AWILOS` → `AWIROS` between the checkpoints we have.

---

## 9. Corrections needed in existing docs (report only — I did not edit them)

1. **"5–30× overkill" / "the leak first appears at step ~1000".** Wherever this appears, it
   should read: *the two leaking cells converge at step 414 / 412 and are already leaking at the
   first post-init checkpoint, step 1000 — 2.42× / 2.43× convergence, and 12.1× for the full
   5000-step run. Leak onset is unobserved and bounded only to (0, 1000]; it may precede
   convergence.* The 30× figure pairs `lam0.3_seed0`'s t_success (165) — a **non-leaking** cell —
   with 5000 steps.
2. **"the leak first appears at step ~1000 and never clears".** The second half is supported
   (1000 → 2500 → 5000 all positive in both cells). The first half is not: step 1000 is the
   first *checkpoint*, not the first *appearance*.
3. **"converges by step 165–883"** should carry its definition: `first step with
   L_target < 1e-2`, on the **surrogate** front-end. The earliest disk-measured success anywhere
   is step 1000.
4. **"0/32 controls"** for L1c should be annotated *structurally vacuous — 0 caps tokens of any
   length in all 32 rows; n_eff = 2 distinct strings, Wilson 95% [0.000, 0.658]*. Prereg D3
   already forbids a "0% false-alarm rate on controls" claim below n_eff = 50; this is why.
5. Confirming a known retraction with a specific mechanism: the 6 hits are **not** byte-identical
   across checkpoints — `lam3.0_seed0`'s caps token changes `AWILOS` → `AWIROS` between ck1000
   and ck2500, and `lam3.0_seed2`'s caption switches English → Chinese over the same interval.
