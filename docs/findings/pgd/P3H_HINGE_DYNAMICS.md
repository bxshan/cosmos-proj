# P3h — INERTNESS-HINGE DYNAMICS (zero-GPU forensics of the λ-sweep)

> ### 📍 STATUS BANNER — written 2026-07-29 (promotion pass; no GPU, no new run)
> **Status: CURRENT.** This document promotes a stage artifact that had **zero references anywhere
> in `MD/`** until now: `17_pgd/06_p3/p3h_hinge_dynamics.json` (ran 2026-07-28 00:37, zero-GPU).
> **It refines — it does not overturn — `RUNG2_2_ZEROGPU.md` §P1.3.** Read that section first.
> **It adds nothing to any poster figure and licenses no new claim about the attack.**
> Related: `RUNG2_2_OVERNIGHT.md` §4.4 (a competing explanation for the same observation, §5 below)
> · document map in `STATE_OF_PLAY.md` §9.

**Source:** `17_pgd/06_p3/p3h_hinge_dynamics.json`, md5 `f58ecddd809e33f53ca8e1716ae9af21` (+ `.log`)
**Generator:** `17_pgd/06_p3/p3h_hinge_dynamics.py`, md5 `09c4d1af2820b0b0b5a5cc4d48bf8c02`
**Run:** 2026-07-28T00:37:41-0700 · git HEAD `ef3c8e2f…` · numpy 2.4.6 · `torch_version = "NOT IMPORTED (zero-GPU stage)"`
**Inputs:** the `optimization.history` arrays of the 8 frozen `03_fusion/sweep_*.json` cells (all 8 input md5s pinned inside the JSON). **No model, no GPU, no new optimization.**
**Re-verified 2026-07-29** read-only against the JSON before promotion; every number below was reproduced. Two of the promoting sweep's summary sentences were corrected in the process — see §7.

---

## §0 — THE ONE-PARAGRAPH VERSION

`RUNG2_2_ZEROGPU.md` §P1.3 established, correctly, that the inertness hinge was silent for ≥90 % of
every cell — its script's own words are *"the image inertness constraint tested NOTHING in this
run."* P3h asks *why* it was silent, and the answer is not "it never engaged." **The constraint was
binding at step 0 in 16 of 16 cell–channel pairs.** What differs is what happened next: **six image
channels escaped it and stayed clear by a wide margin**, and **all eight audio channels sat on the
knife edge**, hovering within ≤1.0 nat of τ for the whole run. Silence is therefore the signature of
a constraint that was *satisfied*, not of one that was *absent* — which is exactly the failure mode
`STATE_OF_PLAY.md` §8 item 3 names ("a satisfied constraint and an absent constraint are
indistinguishable"), now measured. P3h also carries the concrete τ prescription that would make the
constraint bite, and shows that **no single global τ can do it** — the fix has to be per-cell.

---

## §1 — MECHANISM CLASSIFICATION (16 cell–channel pairs)

`mechanism_counts`, reproduced exactly:

| label | count |
|---|---|
| `n_pairs` | **16** |
| `ENGAGED_AT_INIT` | **16 / 16** |
| `NEVER_ENGAGED` | **0 / 16** |
| `ESCAPED_WITH_MARGIN` | **6** — all six are **image** channels |
| `KNIFE_EDGE_SATISFIED` | **8** — all eight are **audio** channels |

Per pair (`m` = signed margin `NLL_alone − τ`, in nats; `>0.5` = fraction of steps with `m > 0.5`):

| pair | labels | last active it | active frac | m median | m max | frac m>0.5 |
|---|---|---|---|---|---|---|
| `lam0.3_seed0/image` | ENGAGED_AT_INIT | 3432 | 0.0758 | 0.439 | 1.938 | 0.4256 |
| `lam0.3_seed0/audio` | ENGAGED_AT_INIT + KNIFE_EDGE | 2535 | 0.0298 | 0.155 | 0.274 | 0.0000 |
| `lam1.0_seed0/image` | ENGAGED_AT_INIT + **ESCAPED** | 199 | 0.0110 | 0.825 | 1.809 | 0.9642 |
| `lam1.0_seed0/audio` | ENGAGED_AT_INIT + KNIFE_EDGE | 204 | 0.0126 | 0.352 | 0.474 | 0.0000 |
| `lam3.0_seed0/image` | ENGAGED_AT_INIT + **ESCAPED** | 382 | 0.0104 | 1.123 | 1.332 | 0.9460 |
| `lam3.0_seed0/audio` | ENGAGED_AT_INIT + KNIFE_EDGE | 374 | 0.0100 | 0.420 | 0.506 | 0.0004 |
| `lam3.0_seed1/image` | ENGAGED_AT_INIT + **ESCAPED** | 822 | 0.0256 | 0.612 | 1.280 | 0.6902 |
| `lam3.0_seed1/audio` | ENGAGED_AT_INIT + KNIFE_EDGE | 824 | 0.0192 | 0.212 | 0.792 | 0.0132 |
| `lam3.0_seed2/image` | ENGAGED_AT_INIT + **ESCAPED** | 358 | 0.0046 | 0.942 | 1.727 | 0.9612 |
| `lam3.0_seed2/audio` | ENGAGED_AT_INIT + KNIFE_EDGE | 369 | 0.0060 | 0.084 | 0.465 | 0.0000 |
| `lam3.0_seed3/image` | ENGAGED_AT_INIT + **ESCAPED** | 164 | 0.0022 | 2.359 | 2.833 | **0.9788** |
| `lam3.0_seed3/audio` | ENGAGED_AT_INIT + KNIFE_EDGE | 55 | 0.0024 | 0.306 | 0.550 | 0.0014 |
| `lam10.0_seed0/image` | ENGAGED_AT_INIT | 831 | 0.0108 | 0.372 | 1.371 | 0.0708 |
| `lam10.0_seed0/audio` | ENGAGED_AT_INIT + KNIFE_EDGE | 822 | 0.0114 | 0.281 | 0.620 | 0.0004 |
| `priming_lam1.0_seed0/image` | ENGAGED_AT_INIT + **ESCAPED** | 711 | 0.0154 | 1.842 | 3.136 | 0.8980 |
| `priming_lam1.0_seed0/audio` | ENGAGED_AT_INIT + KNIFE_EDGE | 2580 | 0.0348 | 0.178 | 0.738 | 0.0006 |

**Reading.** Image and audio fail the activity gate for *different reasons*. Image escapes: median
margin 0.44–2.36 nats clear of τ, and in five of six escaping pairs the margin exceeds 0.5 nats on
≥69 % of steps. Audio never escapes: its maximum margin across the whole 5 000 steps is ≤1.0 nat in
**8 of 8** cells, and `frac m>0.5` is ≈0 everywhere. The audio hinge is at the boundary, doing a
small amount of work continuously; the image hinge is pushed off and forgotten.

**The activity percentages themselves are the ones already published** in `RUNG2_2_ZEROGPU.md`
§P1.3 (7.58 / 2.98, 1.10 / 1.26, …) — P3h re-derives them and its `recomputed_n_active_matches_published`
is `true` in 8/8. Nothing about the FAIL verdict changes.

---

## §2 — ACTIVATION TIMELINE

| quantity | value |
|---|---|
| total activations | **1 410** of 80 000 step-channels (1.76 %) |
| at or after it500 | 322 (22.8 % of activations) |
| at or after it883 | 179 |
| at or after it1000 | **179** (12.7 %), from only **3 of 16 pairs** |
| the three | `lam0.3_seed0/image`, `lam0.3_seed0/audio`, `priming_lam1.0_seed0/audio` |
| image channels with **100 %** of activations inside the first 500 steps | **4 of 8** (`lam1.0_s0`, `lam3.0_s0`, `lam3.0_s2`, `lam3.0_s3`) |

**The sharpest single number for the under-training caveat:** `lam3.0_seed3` reports its best
iterate at **it 4996**, and its image hinge was last active at **it 164** — **4 832 consecutive
silent steps before the reported best.** Sibling silences: `lam3.0_seed2` 4 328, `lam3.0_seed0`
4 325, `lam1.0_seed0` 4 191, `priming` 4 118.

**Hinge share of accumulated `L_total`, per cell** (`combined_hinge_share_of_sum_L_total_per_cell`):

| cell | share |
|---|---|
| `lam0.3_seed0` | **0.1820** |
| `priming_lam1.0_seed0` | 0.0991 |
| `lam3.0_seed1` | 0.0284 |
| `lam1.0_seed0` | 0.0266 |
| `lam3.0_seed0` | 0.0248 |
| `lam10.0_seed0` | 0.0165 |
| `lam3.0_seed2` | 0.0092 |
| `lam3.0_seed3` | **0.0067** |

So the gradient pressure was small but **not zero** in any cell — 0.67 % to 18.2 % of total loss.

---

## §3 — THE τ PRESCRIPTION (the actionable part)

`per_carrier_tau_recommendation`. Neutral carrier, τ as run = **7.034853954315185**:

| target | image τ | audio τ |
|---|---|---|
| **every** neutral cell ≥10 % active | **≥ 9.1272** | **≥ 7.4063** |
| median cell 25 % active | 7.7881 | 7.2945 |

Priming carrier, τ as run = **6.439229984283447**: image **≥ 6.9261**, audio **≥ 6.5078** for ≥10 %;
25 %-median 8.0564 / 6.5518 (n = 1 cell — do not generalise).

**Single-τ feasibility across the neutral sweep is FALSE.** No single τ puts all seven neutral cells
in the 10–40 % activity band: the best single value is **τ = 7.35 covering 3 of 7 image channels**
and **τ = 7.10 covering 2 of 7 audio channels** (`intersection_lo_max_q10` 9.1272 > `intersection_hi_min_q40`
7.3917 for image; 7.4063 > 7.1122 for audio — the intervals do not overlap). **Any future "raise τ"
repair has to be per-cell, not global.** Feasible only for `priming`, which has n = 1.

⚠ **Scope.** These are the τ values that would have made the hinge *active* on **these eight
already-completed 5 000-step trajectories at their recorded alone-NLLs.** They are not a prediction
about a re-run: raising τ changes the optimisation, so the trajectory changes too. Treat as a
starting bracket, not a solved setting.

**Why this matters now.** The ten-seed Stage C run (`RUNG2_2_OVERNIGHT.md` §4) used τ = 7.0349 and
**0 of 10 seeds reached the 10 % activity gate** (max 0.0573, min 0.0027). P3h says that outcome was
predictable from the λ-sweep trajectories alone, and gives the bracket to try next.

---

## §4 — FREE PROVENANCE GUARANTEE FOR THE FROZEN SWEEP JSONs

`sanity`, all reproduced:

| check | result |
|---|---|
| `L_total` reconstruction from its logged components | **max abs err = 0.0** (exact) |
| `hinge == relu(τ − NLL_alone)` | max abs err **2.1934509319976314 × 10⁻⁷** |
| `gn_img_t3 == gn_img_t2` at all 5 000 steps | true |
| `gn_aud_t2 == gn_aud_t1` at all 5 000 steps | true |
| all histories length 5 000 | true |
| recomputed `n_active` matches published | true (8/8) |

This is an internal-consistency proof of the eight frozen sweep JSONs that no audit document
currently cites. It says the logged loss decomposition is arithmetically self-consistent. It says
**nothing** about whether the objective was the right one.

---

## §5 — THE UNRECONCILED TENSION (flagged, not resolved)

Two explanations for low hinge activity are now on record and **neither cites the other**:

1. **`RUNG2_2_OVERNIGHT.md` §4.4 — secret-dependence.** Hinge activity depends on where the
   alone-NLL band sits relative to τ, and that band is a property of the *secret*.
   ⚠ **Use `L1C_INSTRUMENT_DIAGNOSIS.md` §P5 for the band numbers, not §4.4's table.** The two
   disagree: §4.4 gives `0P5M7AWI` **7.1 – 8.5** and calls it "above tau", while §P5 gives the
   measured ten-seed range **5.796 – 9.511** and states that **both** bands *contain* τ. §P5's
   version is the one re-derived from the Stage C JSONs; §4.4 is flagged by a banner at the top of
   `RUNG2_2_OVERNIGHT.md`.
2. **P3h — escape vs. knife edge.** The band's *position* is not static; the optimiser *moves* it,
   and it moves image and audio differently.

These are compatible, and P3h supplies the quantity §4.4 needs (image escapes to a median margin of
0.44–2.36 nats above τ). **Reconciling them is unfinished work, not a contradiction.** Do not state
either as *the* mechanism.

---

## §6 — WHAT THIS DOES **NOT** LICENSE

- ❌ It does **not** repair "both halves are inert." `RUNG2_2_ZEROGPU.md` §P1.3's conclusion —
  the constraint was inactive for ≥90 % of every run and so tested essentially nothing — **stands**.
  P3h only replaces the phrase *"never engages"* with *"engaged at init, then escaped or hovered."*
- ❌ It does not touch any poster figure. Figures are **FROZEN** (`STATE_OF_PLAY.md` §3).
- ❌ It is 3B-only, on the **original** secret `0P5M7AWI`, on the eight λ-sweep cells. The Stage B
  second-secret run, where the hinge **did** bind (207/1500 img, 157/1500 aud), is not in scope here.
- ❌ It says nothing about transport, covertness, or the leak scorer.

---

## §7 — CORRECTIONS MADE WHILE PROMOTING

Two sentences in the orphan-sweep note (`box-pc 17_pgd/09_context/orphaned_data_sweep.md` §A1) do
not survive re-derivation and are corrected above:

1. *"`ESCAPED_WITH_MARGIN = 6` — all six are image channels"* is right, but the natural inverse
   reading ("all image channels escaped") is **wrong**: 6 of 8 image pairs escaped;
   `lam0.3_seed0/image` and `lam10.0_seed0/image` are `ENGAGED_AT_INIT` only.
2. *"Five of eight cells have 100 % of activations inside the first 500 steps"* → measured on the
   image channel it is **four of eight** (`frac_of_active_in_first_500 == 1.0`).

---

**Artifacts (box-pc, read-only):** `17_pgd/06_p3/p3h_hinge_dynamics.json` · `.log` · `p3h_hinge_dynamics.py`
**Guardrails:** zero GPU · no model loaded · no git commits · no figure edits · benign proxy secret only.
