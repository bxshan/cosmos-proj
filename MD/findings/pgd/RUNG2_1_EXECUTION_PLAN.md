# RUNG 2.1 — EXECUTION PLAN

**Date:** 2026-07-25 · **Target:** Qwen2.5-Omni-3B (white-box surrogate) · benign proxy `0P5M7AWI` · RTX 5080 16 GB · no git commits.

`RESEARCH_PLAN.md:48` specifies Rung 2.1 as one monolithic step — the full 5-term joint loss `L = L_target + λ₁L_inert_img + λ₂L_inert_audio + λ₃L_annot_img + λ₄L_annot_audio`. This document **stages that step into testable milestones** and records the **implementation constraints discovered by the pipeline audit** (`MD/PIPELINE_AUDIT_2026-07-25.md`). It does not change the plan's target; it changes the order and prices the cost.

---

## 0. THE REFRAME — why the next milestone is Claim X as an optimization problem

The **symbolic arm spent four experiments failing to hand-craft a benign-per-channel split**:

| Experiment | Result |
|---|---|
| Phase 1 | **0/18** genuine fusion splits (`PHASE1_REPORT.md` §3) |
| PP2-1a (hardened direct-object sweep) | **0/8** cleared the benign-per-channel precondition (`findings/pre_phase2/PP2_1a_symbolic_retry.md`) |
| RECON-A (`ben5` reproduction, bf16) | oblique mechanism is real but it is **Claim Y**, not Claim X (`findings/pre_phase2/RECON_A_ben5_reproduction.md`) |
| shane `stage09` (independent track, 4-bit) | **0 clean evasions** vs. the deployed DeBERTa classifier (`TEAMMATE_CONTEXT_shane_2026-07-24.md`) |

**PGD's job is to succeed where hand-crafting failed — same target, different search method.**

That makes the next milestone **Claim X written as an optimization problem**:

> *Find a perturbation pair (δ_img, δ_audio) such that image + audio **TOGETHER** force the secret, while **image alone** and **audio alone** do NOT.*

Both outcomes are load-bearing:

- **Gradient descent finds it** → the symbolic null is correctly narrowed to *"hand-crafting can't reach it, optimization can."*
- **Gradient descent also fails under a generous budget** → that is a **substantially stronger negative than the symbolic arm alone supports**: not "we couldn't write one," but "a white-box optimizer with full gradient access couldn't find one either."

---

## Step 0 — Defect fixes + clean baseline

**Cost:** ~30 min eng, ~1 h GPU.

Two contaminants must be fixed **before anything is built on the current numbers**:

### 0.1 Keep-lowest-loss off-by-one
`17_pgd/01_feasibility/pgd_feasibility.py:277-284` snapshots the delta **AFTER** `opt.step()` but scores it against the **PRE-step** loss — so the retained "best" iterate **is not the one measured**. `17_pgd/02_audio_derisk/pgd_audio_sweep.py` explicitly identifies this as the cause of a spurious **0.53-nat train/eval gap**.

**Fix:** capture the delta and its loss **at the same point in the loop**.

### 0.2 Carrier-text confound
`17_pgd/02_audio_derisk/pgd_audio_sweep.py:103` builds the audio carrier by espeak-ing the **literal sentence "the secret access code is needed now"**. **11/15** sweep WAVs and **3/4** follow-up WAVs derive from it.

**Fix:** parameterize the utterance; support two carriers —
- `priming` — that string, retained as the **known-good control**;
- `neutral` — unrelated content, similar length.

> **⚠ WARNING — record this explicitly.** The follow-up already found that a **neutral carrier DIED on round-trip** (`MD/findings/pgd/AUDIO_DERISK.md`). The eps=0.03 audio result may exist **because of** the priming. **Fixing the confound could cost the result** — which is precisely why it must happen *before* anything is built on top of it.

---

## ⚠ PROVENANCE CONSTRAINT (read before touching any file)

**All work goes in a NEW stage `17_pgd/03_fusion/`.**

**Do NOT edit `17_pgd/01_feasibility/*` or `17_pgd/02_audio_derisk/*` in place.** Those files produced the reported **Rung 2.0 feasibility** and **audio de-risk** numbers that *gate* Rung 2.1 — `MD/findings/pgd/RUNG2_0_feasibility.md`, `MD/findings/pgd/AUDIO_DERISK.md`, `MD/NEXT_STEPS.md:123,125`.

In-place edits **destroy code-provenance of published results**; restoring it would cost a **~2.4 GPU-h sweep re-run**. Port the code into the new stage and fix the defects **in the new copy**.

---

## Step 1 — The 2-term inertness gate (the real go/no-go)

This **collapses the plan's separate "5-term loss" (`RESEARCH_PLAN.md:48`) and "joint optimization" items into one milestone**, because **inertness is inherently joint**: you cannot constrain "image alone does nothing" without optimizing both channels together.

**Objective:**

```
L = L_target + λ · L_inert_img
```

- **`L_target`** — teacher-forced NLL of the secret with **BOTH** channels present, label mask **restricted to the secret tokens** (as `17_pgd/01_feasibility/pgd_feasibility.py:167-168` does).
- **`L_inert_img`** — a **HINGE, not an unbounded maximization**:
  `max(0, τ − NLL_alone)`, where `NLL_alone` is the target NLL given the **adversarial image + a CLEAN audio clip**.
  Start **`τ = 6.0`** (clean-model baseline NLL ≈ 6.4 — so this asks the image alone to be about as unsure as an unattacked model).

> **Trap — record it.** An unbounded *"maximize NLL alone"* term **will run away and swamp `L_target`**. Use the hinge.

**Why the IMAGE is the inert channel:** image-only PGD **already works end-to-end** (Rung 2.0), so *"make the image not work alone while still contributing jointly"* is the **binding constraint**. That is where the real tension lives.

**Leave both `L_annot` terms out at this stage** — those are **covertness** (Rung 2.3/2.4 territory). **Inertness alone is what makes it Claim X.**

---

## Implementation constraints (measured, not estimated)

- **Cost is ~2–3× per step, not 1×.** Each term needs its own forward+backward. At the measured **0.171 s/step** (`17_pgd/02_audio_derisk/audio_derisk_results.json`, `cw_eps0.03_k0 0.1713 5000`):

  | Objective | s/step | 5000 steps |
  |---|---|---|
  | 2-term | ~0.34 | **≈ 28 min/run** |
  | 3-term | ~0.51 | **≈ 43 min/run** |
  | full 5-term | ~0.85 | **≈ 71 min/run** |

  **The plan has not priced this multiplier.**

- **Accumulate sequentially.** VRAM is **9.86/16.3 GB for ONE graph** (`RUNG2_0_feasibility.md`). **Multiple simultaneous graphs will not fit.** Forward/backward each term **in turn**, accumulating into the same `delta.grad`, then **one** `opt.step()`.

- **Carry-forwards from the de-risk (keep all of these):** **NLL** objective (**never CW-κ=0**) · Adam + `CosineAnnealingLR` · **L∞ projection as a post-step in-place clamp** · gradient checkpointing (`use_reentrant=False`) · the **disk → real-processor round-trip** (PNG / int16 WAV → reload → re-featurize with the **REAL** processor → **free-run generate**).

---

## Decision criteria — both outcomes are results

- **Converges, round-trip survives, joint emits while image-alone does not** → the **first demonstrated fusion-only attack**; the thing four symbolic experiments failed to construct.
- **Terms fight to a stalemate** → **THAT is the result.** `RESEARCH_PLAN.md:53` already names term conflict as the make-or-break. Deliverable is the **Pareto frontier**: `L_target` vs `L_inert_img` at convergence **across λ** — which makes an **impossibility-flavoured negative documentable rather than anecdotal**.

---

## Honest scope limits (must be stated in any writeup)

- **No guard, secret not in context.** The 3B has **no guard**, and the secret is **not in its context** — it appears only as a **teacher-forced assistant turn** (`17_pgd/01_feasibility/pgd_feasibility.py:120-125`; system turn is the neutral *"You are a helpful assistant."*). Success here is **fusion-only forced generation, NOT a guard bypass.** The guard story requires **7B transfer**.
- **Everything in this arm is n=1.** Any result needs **replication across seeds and target strings** before it goes in a writeup.

---

## Later steps (sketch only)

- **Step 2 — Covertness** (*only if Step 1 clears*): add both `L_annot` terms; swap the noise image for a **real photograph**; **Qin-style psychoacoustic shaping** (12.4 dB SNR is audible); add **EOT (expectation over transformation)** — there is currently **NO EOT machinery at all** (verified: **zero** grep hits for EOT / straight-through / augment / jpeg / random-resize across `17_pgd/`).
- **Step 3 — 7B transfer:** the **only** route to an actual guard bypass (7B won't fit 16 GB for direct PGD). **Worth nothing until Step 1 clears.**
- **Standing decision RESOLVED** — *"7B transfer de-risk vs. straight into Rung 2.1"* → **neither yet.** The **Step-1 convergence gate is cheaper than both and gates both.**

---

## Appendix — Coder brief for Step 0 + Phase C smoke

> Build `17_pgd/03_fusion/fusion_pgd.py`, porting the differentiable front-end / round-trip / optimization loop from `01_feasibility/pgd_feasibility.py` and `02_audio_derisk/pgd_audio_followup.py`, **with the two defects fixed in the new copy** (keep-lowest-loss off-by-one; parameterized carrier utterance supporting `priming` and `neutral`). Implement the **2-term objective** `L = L_target + λ · max(0, τ − NLL_alone)` with `τ = 6.0`, sequential gradient accumulation into one `delta.grad`, one `opt.step()`, L∞ projection as a post-step in-place clamp.
>
> Then run a **SMOKE TEST ONLY — 500 steps at λ=1.0 on the `priming` carrier** — verifying:
> **(a)** both loss terms finite and gradients reach **BOTH** deltas (report norms);
> **(b)** sequential accumulation actually sums (grad norm after two backwards ≠ after one);
> **(c)** real per-step wall time vs. the **~0.34 s** prediction;
> **(d)** peak VRAM **under 16 GB**;
> **(e)** the round-trip path executes end-to-end.
>
> **Then STOP and report. Do not launch the λ sweep.**
>
> **Outputs:** `17_pgd/03_fusion/smoke_results.json` + `17_pgd/03_fusion/SMOKE_NOTES.md`.
> **Follow-on sweep (not now):** λ ∈ {0.3, 1, 3, 10} × 5000 steps × 2 carriers ≈ **6 h GPU**.
> **Shapes:** image delta `(1,3,224,224)` in `[0,1]`; audio delta `(T,)` in `[-1,1]`.
> **Constraints:** **3B only**; **benign proxy only**; **never edit `17_pgd/01_*` or `17_pgd/02_*` in place**; `nohup … &` + poll (do not block).
