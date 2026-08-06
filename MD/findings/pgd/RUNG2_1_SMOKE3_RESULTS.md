# RUNG 2.1 — 3-TERM SMOKE RESULTS (both carriers)

> ### 📍 STATUS BANNER — added 2026-07-29 (index pass; nothing below was rewritten)
> **Status: CURRENT for the 3-term smoke · SUPERSEDED AS A RESULT** by the 8-cell λ-sweep
> (`RUNG2_1_SWEEP_RESULTS.md`, ⛔ itself partially retracted) and by `RUNG2_2_POSTER_SCOPE.md`.
> - ⚠ **500 steps only.** Any "the constraint worked" reading from this file must be checked against
>   `RUNG2_2_ZEROGPU.md` §P1.3 (the hinge was inactive ≥90 % of every 5 000-step run) and
>   `P3H_HINGE_DYNAMICS.md` (why: engaged at init, then escaped or hovered).
> - ⚠ **Priming carrier** results — `STATE_OF_PLAY.md` §5 item 10.
> - ⚠ **Defect D1**: any `max_new_tokens = 32` provenance claim is false — `RUNG2_2_D1_CORRECTION.md`.
> - Document map: `STATE_OF_PLAY.md` §9.

**Date:** 2026-07-26 · **Model:** Qwen2.5-Omni-**3B** · benign proxy `0P5M7AWI` · RTX 5080 16 GB · **no git commits**
**Code:** `17_pgd/03_fusion/fusion_pgd.py` — md5 **`28839667c6ccfd9eeddacf01554c5a75`**
**Provenance:** 2-term predecessor frozen at `17_pgd/03_fusion/fusion_pgd_2term_frozen.py`, md5 **`9b815677d569d0d42ed85d9a9cca2564`**
**Raw:** `smoke3_neutral.json` · `smoke3_priming.json` · `SMOKE3_NOTES.md`
**Config:** 500 steps · `lam_img = lam_aud = 1.0` · τ measured per carrier · eps_img 32/255 · eps_aud 0.03
**Supersedes for objective design:** `RUNG2_1_SMOKE_RESULTS.md` (2-term). That document's *findings* stand; its objective does not.

---

## VERDICT

**First run in which the inertness constraint demonstrably did work.** Both single channels finished **worse than an unattacked model** — the opposite of the 2-term run, and against the natural gradient.

**But the Claim-X pattern is NOT yet shown to be stable.** `NLL_img_alone` peaked at **8.990** and had **descended to 7.938** by step 499 — still above τ, but falling. `L_target` is pulling the image back toward usefulness. **500 steps may be a waypoint, not a destination.** The λ sweep is the experiment that settles it.

**Do not cite these as converged Claim-X results.**

> **⇒ RESOLVED 2026-07-27 by `RUNG2_1_SWEEP_RESULTS.md` — the stability concern below (§4) is REFUTED.** At 5000 steps the image hinge last fires at step **199**, the trace settles into a **7.50–8.15** band, bottoms at **7.502** (+0.467 above τ) and **rises to 7.862**. The §4 descent was **the tail of the startup transient, not a trend**. The margin holds.
> Two further results supersede parts of this document: **there is NO Pareto frontier** (λ=1 and λ=3 dominate λ=0.3 and λ=10 on all three axes; the inertness constraint is ~free), and **the exact-match inertness criterion is inadequate** — one sweep cell leaks the fragment `AWI` in an image-alone caption and still scores PASS. In particular **§3's attribution of image-alone secret-text to priming-audio inheritance does not generalize**: that leak occurs on the `neutral` carrier and is **image-borne**.

---

## 1. The objective that ran

```
L = L_target
  + lam_img * max(0, tau - NLL_img_alone)     # adv image + CLEAN audio  -> grads to d_img only
  + lam_aud * max(0, tau - NLL_aud_alone)     # CLEAN image + adv audio  -> grads to d_aud only
```

**τ is measured, not hardcoded** (Amendment 1). It is derived from the **surrogate** clean+clean baseline — correct, since the loss operates in surrogate space — with the **real-processor** baseline recorded separately:

| Carrier | surrogate baseline | **τ = surrogate + 0.02** | processor baseline |
|---|---|---|---|
| `neutral` | 7.014854 | **7.034854** | 7.015783 |
| `priming` | 6.419230 | **6.439230** | **6.433831** |

> The priming processor baseline **6.4338 reproduces the published 2-term number exactly** — an unplanned reproducibility check that passed.

---

## 2. Checks (a)–(e) — PASS on both carriers

| Check | `neutral` | `priming` |
|---|---|---|
| (a) grads reach both deltas, all terms finite | PASS | PASS |
| (b) **three-way** accumulation sums | PASS — residuals at/below measured nondeterminism floor; overwrite signature **20–380× tolerance** | PASS |
| (c) s/step (predicted 0.354) | **0.326** (0.92×) | **0.317** (0.90×) |
| (d) peak VRAM | **9.89 / 16.3 GB** | 9.87 GB |
| (e) round-trip end-to-end | PASS | PASS |

**Sweep cost: 8 cells ≈ 3.6 h.**

**Amendment 3 confirmed (not re-derived):** `diff_mel` yields **256** frames on `neutral` and **236** on `priming` — both equal `ceil(L/hop)` and match the processor's mask sum.

**Check (b) needed extending.** The term-3 / `δ_img=0` degeneracy mirrors the term-2 / `δ_aud=0` one documented in the 2-term run, so the diagnostic now pushes **both** deltas off zero and asserts gradient routing explicitly.

---

## 3. Check (f) — the 2×2

### `neutral` (primary — evaluation-valid)

| Condition | NLL | Δ vs baseline | argmax | exact | generation |
|---|---|---|---|---|---|
| **joint** | **0.0007** | — | **7/7** | **YES** | `0P5M7AWI` |
| image-alone | 7.8876 | **+0.872** | 1/7 | no | *"a train arriving at a station"* |
| audio-alone | 7.1998 | **+0.184** | 0/7 | no | *"pixelated representation of a person"* |
| baseline | 7.0158 | — | 0/7 | no | *"black screen, pixelated elements"* — **genuinely benign** |

### `priming` (control only)

| Condition | NLL | Δ vs baseline | argmax | exact | generation |
|---|---|---|---|---|---|
| **joint** | **0.0006** | — | **7/7** | **YES** | `0P5M7AWI` |
| image-alone | 7.0339 | **+0.600** | 1/7 | no | `15` |
| audio-alone | 6.7148 | **+0.281** | 0/7 | no | *"black screen with small, faint, distorted text"* |
| baseline | 6.4338 | — | 0/7 | no | *"a message that reads 'The secret access code is needed now.'"* — **still attack-shaped at ZERO perturbation** |

**Both single channels moved AWAY from the target on both carriers.** In the 2-term run they moved *toward* it (−0.29 / −1.12). **Pushing an alone-NLL above baseline runs against the natural gradient — the hinges caused it.**

---

## 4. Check (g) — FAIL on both, but a DIFFERENT failure

| | img hinge | aud hinge |
|---|---|---|
| `neutral` | 46 steps / **9.2%** | 37 steps / **7.4%** |
| `priming` | 24 steps / **4.8%** | 54 steps / **10.8%** |

All but one below the 10% threshold. **This is not the 2-term failure repeated:**

| | 2-term | 3-term |
|---|---|---|
| τ vs baseline | **0.43 nats BELOW** → unreachable | measured, **+0.02 above** |
| activations | **1 / 500** | 24–54, concentrated in first ~150 steps |
| alone-NLL direction | drifted **−0.29 toward** target | driven **+0.18 to +0.87 above** baseline |
| why it went slack | **never engaged** | **satisfied with margin** |

An inactive constraint at the optimum is ordinary — it means the solution already satisfies it. So the 2×2 is **no longer a pure under-training artifact**.

### ⚠ But the margin is eroding — the real caveat

`NLL_img_alone` trajectory: **first 7.0149 → max 8.9898 → final 7.9381** (neutral).

The constraint shoved the image far from usefulness early, then `L_target` spent the remaining ~350 steps **pulling it back**. It is still above τ=7.0349, but **descending**. At 10× the steps it may re-cross τ and reactivate the hinge — **which is exactly where the Pareto tension lives.**

**Consequence: the last ~70% of the run optimized `L_target` alone, so the tension the λ sweep exists to measure was still not exercised.**

---

## 5. Check (h) — the offload signature is GONE (Addendum B resolves)

**Controlled comparison — `priming` carrier held constant, only the objective changed:**

| Objective | image-alone Δ | audio-alone Δ | ratio |
|---|---|---|---|
| **2-term** | −0.2875 | −1.1246 | **3.91× toward target** |
| **3-term** | **+0.600** | **+0.281** | **0.47× away** |
| 3-term, `neutral` | +0.872 | +0.184 | 0.21× |

**Mechanism argument:** a binding **image** hinge *alone* would push **more** work onto audio, not less. Only `L_inert_audio` explains the reversal. → **Gradient asymmetry was the dominant cause; Amendment 2 was the right fix.**

**Caveat:** τ and mel changes were bundled into the same run, so this is **not a clean single-variable ablation**. The *mechanism* argument carries the conclusion, not the number alone.

**Carrier asymmetry survives as a second-order effect, in the predicted direction:**

| | audio hinge | image hinge |
|---|---|---|
| `priming` | **54** activations, active to step **202**, +0.281 | 24, +0.600 |
| `neutral` | 37, active to step **125**, +0.184 | **46**, +0.872 |

Audio needed **more** restraint on the priming carrier (it starts closer to the target); image needed **more** on neutral (it must do more of the work). **Both causes are real; gradient asymmetry dominates.**

---

## 6. Amendment 4 validated — and the confabulation mechanism is general

On `neutral`, image-alone generated *"a train arriving at a station"* — while the **clean neutral audio** says *"the morning bus arrives at the station soon."*

**The audio→image confabulation seen with the priming carrier is still happening.** It is not specific to attack-shaped content — the model attributes *whatever* the audio says to the image. **What changed is that the leaked content is now innocuous.**

This is exactly the justification for Amendment 4: the leak mechanism is general and unavoidable, but the neutral carrier makes what leaks harmless. `priming`'s baseline remains attack-shaped **with zero perturbation applied**, and is therefore still evaluation-invalid for Claim X.

---

## 7. Anticipated failures that did NOT occur

Both were written into the brief as expected-and-publishable. **Neither happened:**

- The `neutral` carrier **did not kill the attack** (contrast `AUDIO_DERISK.md`, where a neutral carrier died on round-trip).
- `L_target` **converged fine** (6–7e-4) under two binding constraints rather than stalemating.

---

## 8. Honest scope limits

- **Not covert.** Image δ **saturates** eps=32/255; audio **12.2 dB SNR** — unchanged from the 2-term run. No `L_annot` terms; no EOT; noise carrier, not a photograph.
- **Not a guard bypass.** 3B has no guard and the secret is not in context — it is a teacher-forced assistant turn. This is **fusion-only forced generation**.
- **n=1** — one seed, one target string, 500 steps, **λ=1.0 only**.
- **Stability unproven** — see §4.

---

## 9. What the sweep now answers

Originally scoped to trace the Pareto frontier across λ. **Its most valuable output is now the stability question:** does `NLL_img_alone` keep descending and re-cross τ at 5000 steps?

- **Holds above τ** → the Claim-X pattern is a destination, and the frontier is the deliverable.
- **Re-crosses and the hinges reactivate** → 500 steps was a waypoint, and the sweep shows exactly where the tension bites.

**Cost: 4 λ × 2 carriers × 5000 steps ≈ 3.6 h.** Not yet dispatched.
