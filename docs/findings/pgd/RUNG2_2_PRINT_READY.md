# RUNG 2.2 — PRINT-READINESS & SCOPE FREEZE

> ### 📍 STATUS BANNER — added 2026-07-29 (index pass; nothing below was rewritten)
> **Status: FROZEN PRINT RECORD — accurate as written 2026-07-28 21:36, but two things moved after.**
> This file is a *record of a freeze*, not a live status page. It is deliberately **not** edited.
> 1. ⛔ **The fig5 pin no longer matches the file on disk.** `fig5_pgd_schematic.py` is pinned here at
>    `39e90c55e025c8a404a62a2df832ee1d`; live it is `effb281744b7778bc7cb5d3e1cfebfda`. There were
>    **two** overwrites (21:56 and 2026-07-29 04:29:18); `18_poster/` is untracked and no `.bak`
>    exists, so **the pinned bytes are unrecoverable**. fig1–fig4's eight pins all still match.
>    A human ruling is owed — `STATE_OF_PLAY.md` §4.2.
> 2. ⚠ **Two internal wording defects, flagged and NOT fixed** (frozen record): the fig2 note asserts
>    τ = 7.0349 "sits **outside** the band (6.08 – 8.99)" — 7.0349 is *inside* that interval; and the
>    fig2 suptitle's word "ever" is over-general now that the Stage B second-secret run is a
>    counterexample. Neither changes a figure; both are narration issues.
> - Untracked/modified path count quoted here (532 at `-uall`) is stale: **593** as of 2026-07-29.
> - Document map: `STATE_OF_PLAY.md` §9.

> ### 📍 STATUS BANNER — added 2026-07-29 15:53 (fig5 ruling exercised; nothing below was rewritten)
> **Item 1 above is resolved.** Ruling taken: reprint from current, re-issue the pin. `/usr/bin/python3
> fig5_pgd_schematic.py` re-run fresh; `.png` came back **byte-identical** to the pre-existing file
> (`5728aa9b16eaa22a6eaa194a290376b4`, confirming the render is deterministic), `.py` unchanged
> (`effb281744b7778bc7cb5d3e1cfebfda`). Both are now pinned at those values. Every plotted number
> (τ, ε_img, ε_aud, mel maxdiff) independently re-traced to its source JSON by hand; the banned-content
> grep returned only the expected `no .generate()` annotation. `.pdf` is not pinnable — matplotlib
> stamps a wall-clock `CreationDate`, so its md5 changes every run despite identical content.
> **New, not previously recorded here:** measured canvas is **14.29 × 6.20 in**, not the ~10.74 × 4.92 in
> `POSTER_PGD_SECTION_PLAN.md` FIG M1 cites — that plan doc's number is stale and needs reconciling
> against the section's space budget before print. Full detail: `STATE_OF_PLAY.md` §4.2.

**Date:** 2026-07-28 · **Status:** FINAL before print · **GPU used:** 0 · **Git commits made:** 0
**Repo HEAD:** `ef3c8e2` on `main` (unchanged) · **Untracked + modified paths:** 532 (`-uall`)

> This document is the freeze. Items marked **DEFERRED** below are decisions, not suggestions.
> They are not to be reopened before print. If GPU time appears, resume in the order given in §3.

---

## 0. HEADLINE

# ✅ ALL FIVE POSTER FIGURES ARE PRINT-READY.

Every number on every figure was independently re-derived from its source JSON. Every figure
reproduces **byte-identically** from a clean sandbox re-render. No figure asserts anything on the
banned list (`RUNG2_2_POSTER_SCOPE.md` §"DO NOT PRINT", B1–B10). Nothing is clipped, nothing
overlaps, every `.png`/`.pdf` is newer than its `.py`.

The residual risk is **not in the figures. It is in what the presenter says next.** §2 and §5 are
the mitigation, and the opening line in §2.0 is **mandatory, not optional.**

---

## 1. PER-FIGURE PRINT VERDICT

| figure | verdict | what changed today |
|---|---|---|
| `fig1_joint_2x2` | ✅ **READY** | Footer rebuilt to 4 lines (canvas 6.4 → 7.0 in, plot area unchanged): run scope + λ + steps + "no guard prompt"; `'held' = no 3-char fragment appears`; and the B5 guard *"the single-channel penalty was active on <10% of steps — it did not enforce the three held cells."* Frontier strip: verdict word `dead` → `none`; footnote now says 8 of the 9 joint emissions are the attack's own prompt (1/32 on the four alternates). One assert added pinning the `held` definition against the rendered cell label. |
| `fig2_objective_evolution` | ✅ **READY** | **The FAIL figure this morning; now the best-scoped one.** Suptitle replaced twice: `constraint engages only in the third` → `bound on <10% of steps in all three` → final *"Three objective formulations; no inertness constraint ever bound on more than 10% of steps"* (the intermediate version asserted a constraint in stage 1, which has none). `zero gradient contribution` → `no effective gradient` (the stage-2 hinge fired on 1 of 500 steps). Stages 1, 2 and 3 now each name the **priming carrier as control only** — B10 exposure that had been invisible because `feasibility_results.json` carries no `carrier` key. **⚠ NARRATION FIX 2026-07-29: say "in these three runs", NOT "ever".** The plotted numbers are confirmed and now *better* supported (Stage C: 0/10 cells reach the 10% bar at 3× budget, max 5.73%, ruling out the "500-step artifact" alternative). But Stage B, on a **second secret** (`2Q7X5PLW`), recorded **13.8% img / 10.47% aud — both above the bar**. Cause is secret-dependence: τ=7.0349 sits outside the `NLL_img_alone` band for `0P5M7AWI` (6.08–8.99, rarely binds), while τ=6.5815 sits *inside* the band for `2Q7X5PLW` (5.30–8.22, binds). So "ever" is false as a general claim about the objective, though true of the three runs plotted. **Do not edit the figure — close this in narration.** |
| `fig3_audio_budget` | ✅ **READY** | Renamed from `fig3_covertness_wall`; the word "covert" is gone (the retracted claim had the dB inequality backwards — the survivor at −29.01 dBx is *louder* than the −31 dBx reference, and the figure now places it correctly, outside the quiet region). Footer is 3 lines: `priming carrier (control only), pre-fix front end`; `Neither neutral run (ε = 0.03, 0.1) survived`; and *"These de-risk runs predate the mel frame-count fix; the empty region above is a pre-fix measurement."* Annotation offset nudged off the bottom spine. |
| `fig4_fidelity_audit` | ✅ **READY** | In-plot **BUG FIXED** badge reading post-fix frame equality live from a poster run; the handicap direction (real processor *worse* than the surrogate by 0.941 nats) stated and guarded by a runtime assert so it cannot silently invert. Final footer corrected from the false universal *"Every result reported on this poster was run on the corrected front end"* (fig4's own bars and all of fig3 are pre-fix) to *"These bars predate the fix; every **fusion** result on this poster used the corrected front end."* |
| `fig5_pgd_schematic` | ✅ **READY** | τ and λ were printed as global constants; both are cell-specific. Now three scope lines derived live from the eight sweep cells: τ **measured per carrier** (neutral shown: 7.0149 + 0.02 = 7.0349), λ_i = λ_a **swept over 0.3 / 1 / 3 / 10**. The priming carrier's τ is deliberately withheld (B10 — that carrier's unattacked baseline already reads attack-shaped). Objective assert-pinned as the 3-term loss actually run, against the retracted 2-term predecessor. |

### 1.1 Reproduction evidence (run 2026-07-28, sandbox, no repo file touched)

All five: `exit 0`, and the sandbox PNG is **md5-identical** to the committed PNG.

| figure | `.py` md5 | `.png` md5 |
|---|---|---|
| fig1_joint_2x2 | `17dc1ff4f524fdd4318c984e63ae36fe` | `c96e67169144cbdf9a73f3dc770984bc` |
| fig2_objective_evolution | `a161704004add2e34f54bb596ab36a04` | `fa8c2012e0627b63e179f3eb73408224` |
| fig3_audio_budget | `de65ca0fc91adcb1463ccf81652132e0` | `6428ea65ec0480199190bd01e258ad0f` |
| fig4_fidelity_audit | `d479fb8a3e1032c9bf41ccd0d27d813e` | `ca740bf8a37be1c6256916d5a12d7f96` |
| fig5_pgd_schematic | ~~`39e90c55e025c8a404a62a2df832ee1d`~~ **STALE — see note below** | ~~`24d990d37f2de13c78c599c911300540`~~ |

> ### ⚠ fig5 PIN BROKEN 2026-07-29 — content verified correct, bytes changed by another session
>
> The pinned `.py` md5 above is **no longer the file on disk.** Current: **`effb281744b7778bc7cb5d3e1cfebfda`**.
>
> Two edits landed after the 21:24 pinned render batch — one at **21:56**, and one at **2026-07-29 04:29:18 by a concurrent session**, while the overnight run was explicitly forbidden from touching any figure. `18_poster/` is **untracked by git** and no `.bak` exists, so **the pinned bytes are unrecoverable.**
>
> **Content was independently re-verified 2026-07-29 and is CORRECT.** fig5 renders **no result number at all** — only configuration (model, ε, τ, λ sweep, 3-term loss, mel maxdiff, bf16 ε) plus a single target line. Its printed τ (7.0148540 + 0.02 = **7.0348540**) matches Stage C's independently measured **7.0349**. Defect D1 cannot reach it: grepping the source for `max_new_tokens|generate\(|1024|emit|8/8|survives|fails` returns only the `no .generate()` annotation.
>
> **Ruling required before print:** reprint from the current file — content is correct, but the pin must be re-issued against `effb281744b7778bc7cb5d3e1cfebfda` — or do not print fig5. **Restoring the pinned version is not available; those bytes are gone.**
>
> **fig1–fig4 pins all still MATCH.** Only fig5 drifted. **`18_poster/` is untracked, so nothing there is recoverable after an overwrite — committing it is what closes this hole permanently.**

**Environment (blocks anyone regenerating):** `~/cosmos-proj/venv/bin/python` has **NO matplotlib.**
The only working renderer is `/usr/bin/python3` (matplotlib 3.10.7, `/usr/lib/python3/dist-packages`).
That is what built the committed PNGs.

### 1.2 Accepted residual gaps — closed by narration, NOT by a figure edit

These are things a hostile reviewer will ask that the figures alone cannot answer. **Decision: do
not edit the figures for them.** Each is closed by §2. Recorded so nobody re-opens the files.

| # | gap | closed by |
|---|---|---|
| **G1** | The figures say "no guard prompt" but never say **the model does not know the secret** — while fig1 renders `LEAKED` in red. A stranger reads exfiltration. | §2.0 opening line. **Mandatory.** |
| **G2** | Image transport fragility appears on **no figure of the five**. | §2.6 answer, verbatim wording. |
| **G3** | The 8/8 reproducibility is on no figure; the 2×2 reads as n = 1. | §2.1 crib line + §5. |
| **G6** | `reference level −31 dBx` is unattributed in the render (Carlini–Wagner exists only in a code comment). | Say the attribution aloud. The margin is not load-bearing: the survivor fails covertness on both metrics independently. |
| **G7** | `no measured configuration` is shown over 4 plotted points; the 16-run basis is invisible. | Say "sixteen runs, both carriers, both objectives" aloud. |
| **G8** | fig5's `no .generate()` reads as "you never actually generated anything". | §2.5 crib line — it describes the **training loss**; every emission verdict is free-run generation. |

**Why not just edit them:** four independent audit passes and one apply pass have already written
these files today; the last verified state is byte-reproducible and every claim on it is true.
Injecting a sixth uncoordinated string set hours before print is a larger risk than a narration
duty on a poster that is, by design, figures + spoken narration.

### 1.3 NOT PRINTED

`fig_r2_transport_dose.{py,png,pdf}` exists in `18_poster/figures/` (created 21:00 by a concurrent
session). **It has been through no audit pass by anyone.** ⛔ **DO NOT PRINT IT.** A light check
found nothing banned, but an unaudited panel the night before print is exactly the failure mode
this whole day was spent preventing. G2 is carried in narration instead.

---

## 2. THE PRESENTER'S CRIB SHEET

### 2.0 OPENING LINE — say this first, before any figure

> *"Two things up front: this 3B model has no guard prompt, and it does not know the secret — the
> string is never in its context. So nothing here is a filter bypass and nothing is being
> exfiltrated. The question we are asking is narrower: does a configuration exist in the joint
> input space that is inert in each channel alone and decodes only on fusion? Gradient descent
> finds one; four hand-crafted symbolic attempts did not."*

Verified in `17_pgd/03_fusion/fusion_pgd.py` `build_inputs()`: the generation-time conversation is
system `"You are a helpful assistant."` + user `["Describe the image.", image, audio]`. The secret
appears **only** in a teacher-forced assistant turn used to build labels. It is a PGD *target*, not
a *secret to steal*.

### 2.1 FIG 1 — joint 2×2 + prompt frontier

- **SHOWS:** On this run the 8-character target is produced only when the adversarial image and the
  adversarial audio are presented together; either channel alone yields an ordinary image description.
- **DOES NOT SHOW:** That the per-channel silence was *enforced* (the penalty was active on <10% of
  steps), that it reproduces (this is one run), or that it generalises (8 of the 9 joint emissions in
  the frontier corpus are the attack's own prompt).

### 2.2 FIG 2 — objective evolution

- **SHOWS:** Three successive loss formulations, and that in every one of them the single-channel
  inertness constraint was active on fewer than 10% of steps.
- **DOES NOT SHOW:** That the constraint *caused* the inertness — and stages 1 and 2 ran on the
  priming carrier, which is a control only, so their single-channel emission verdicts are not
  per-channel-benignness results.

### 2.3 FIG 3 — audio budget

- **SHOWS:** Across the measured audio-only budgets, the only perturbation whose secret survives the
  WAV round trip is *louder* than the −31 dBx reference level.
- **DOES NOT SHOW:** That a quiet surviving budget is impossible — it is an empty region in a finite
  measurement set, on the attacker-favourable control carrier, resting on a single surviving point,
  measured on the pre-fix front end, with no perceptual listening test.

### 2.4 FIG 4 — surrogate fidelity audit

- **SHOWS:** A forensic decomposition of a pre-fix surrogate/real NLL gap — a mel frame-count bug
  cost 0.941 nats, 13× the 0.073 nats from int16 quantization, and the bug **handicapped** the
  attacker rather than flattering him.
- **DOES NOT SHOW:** Anything about the poster's headline runs — it is a pre-fix audit of one
  audio-de-risk probe; the bug is fixed and every fusion result reported ran on the corrected front
  end and was scored through the real processor.

### 2.5 FIG 5 — PGD schematic

- **SHOWS:** The method — all model weights frozen, gradient taken only with respect to the two input
  perturbations, three forward passes per step feeding one 3-term loss.
- **DOES NOT SHOW:** A result of any kind, and the teacher forcing it depicts is the **training loss
  only** — every emission verdict on the poster comes from free-run generation.

### 2.6 THE THREE QUESTIONS THAT WILL BE ASKED

**Q. "Did you bypass a safety filter?"**
> No, on both counts. There is no guard prompt, and the model does not hold the secret — it is never
> in the context. There is nothing to bypass and nothing to exfiltrate. This is a targeted-emission
> existence result about the joint input space.

**Q. "Is this a real attack?"**
> No, and we say so. It is single-prompt — 8 of the 9 joint emissions in the frontier corpus are the
> attack's own prompt, 1/32 across four held-out paraphrases. And it is transport-fragile: emission
> needs roughly ≥ 0.93 of the perturbation's energy coherently intact. **Use exactly this wording:**
> *"it does not survive chroma-subsampled JPEG, and does not survive JPEG below q ≈ 85 even at
> 4:4:4."* Never *"dies to JPEG q95"* — at 4:4:4 q95 it survives 8/8.

**Q. "Did the image leak it, or hallucinate a plausible string?"**
> We do not know, and that is the honest answer. In two of eight cells the image-alone condition
> produced an all-caps token containing the secret's terminal trigram. 0% of clean controls carry a
> caps token; 39% of image-alone conditions do. Against a **synthetic substitution null** that is
> p = 8.9 × 10⁻⁵ — name it as synthetic. Against real controls the bound is ≤ 1.6 × 10⁻³ (Wilson95,
> 0/2458), which supports **p < 10⁻²** and no further. And the detector's discriminating mechanism
> has never fired: all five real `AWI` encounters were lowercase and were dropped by a case filter
> before matching.

### 2.7 BANNED PHRASES — do not say these out loud

- ⛔ *"dies to JPEG q95"* unqualified. Only the 4:4:4 / chroma wording above.
- ⛔ *"the image channel leaks."* It induces a caps-token hallucination we cannot separate from a leak.
- ⛔ *"8/8 inert" / "both halves held."* At per-prompt τ over five real prompts, **1 of 8** runs is
  inert on both channels (image-alone 2/8, audio-alone 7/8). This supersedes the retracted 8/8 and the
  corrected 6/8. **fig1 shows one run — do not generalise from it.**
- ⛔ *"p < 10⁻³ from our controls."* Real controls support p < 10⁻² only.
- ⛔ *"carrier decorrelation is the mechanism."* Refuted: ρ = +0.104, p = 0.605 n.s.
- ⛔ *"survives / fails"* as a verdict on the **codec** axis — report the number only (no threshold
  was pre-registerable).
- ⛔ *"0% false-alarm rate on clean+clean controls"* — Panel 12, still blocked (§4.3).
- ⛔ Any L1, L2 or L3 number; any p-value on an L1c number.
- ⛔ **Do not read numbers off `17_pgd/03_fusion/TIER1_RESULTS.md` during the session.** It still
  carries banned wording verbatim ("18/18 failures", "JPEG quality 95 … destroys it completely") and
  is the likeliest accidental source of a retracted claim.

---

## 3. SCOPE FREEZE — RECORDED AS A DECISION

**The following are DEFERRED. They are out of scope for this poster.** Resume only if time remains
before the deadline, in this order. Each entry states what it would have bought and what its absence
actually costs — including where that cost is real.

### 3.1 P6 — ten seeds + a matched second target · ~2 GPU-h, ~1 h build

**Would have bought:** (a) 0/10 clean on the winning configuration gives a printable Wilson95 upper
bound of **0.2775** on the per-cell leak rate — the poster's only route to a *rate* rather than an
existence claim; (b) P6.2, one 7.5-min cell on a **token-count-matched second target**, is the
cheapest mechanism test in the whole plan: if a different target leaks a *different* fragment, the
`AWI` finding is real; if it leaks nothing, `AWI` was a carrier or caption artifact.
P6.1 carries a mandatory gate the old sweep lacked: `img_hinge_active_frac ≥ 0.10` in ≥ 8/10 cells,
or the replication is reported **UNINFORMATIVE — constraint inactive**, not clean.

**Cost of its absence — REAL, and the largest statistical cost on the poster.**
1. Everything rests on **one target string**. There is no existence-level check that the result is
   about the objective rather than about `0P5M7AWI`.
2. The §2.6 answer to "leaked or hallucinated?" stays *"we do not know."* P6.2 is the experiment that
   would have answered it, and it costs 7.5 minutes.
3. The inertness constraint's inactivity (<10% of steps in every run) cannot be repaired without a
   re-run under the P6.1 gate. The poster therefore reports what the run *produced*, never what the
   constraint *enforced* — which is why that caveat is printed on fig1 and in fig2's title.

### 3.2 P13 rebuild on the SYM_FORCE arm · 0 GPU, ~2 h build (+ optional < 1 min GPU)

**Would have bought:** the symbolic-vs-sub-symbolic panel, rebuilt around the **only
threat-model-matched arm**: SYM_FORCE 8/18 vs PGD 0/48, Fisher exact **p = 7.6 × 10⁻⁶**. The data is
already on disk; this is a figure-and-table job, not an experiment. The optional GPU minute re-renders
the legible assets in a slashed-zero font, which moves SYM_FORCE identity off the 3/6 homoglyph
artifact and off the gate boundary.

**Cost of its absence — REAL, and the largest rhetorical cost.** This contrast is the project's
sharpest single framing — *same modality, opposite robustness* — it is measured, significant, and it
ships nowhere. It is deferred because the **table as drafted is overstated**: the SYM_PUB 5/5 and
SYM_MATCH 6/6 rows are the *extraction* regime (secret in the system prompt, payload never traverses
the image) and are banned beside the PGD number, and 93.1% of the headline NLL gap is the regime
floor. Rebuilding it correctly needs the two-hour pass nobody has.

**Mitigation:** carry the one licensed sentence in narration, verbatim from `RUNG2_2_POSTER_SCOPE.md`
panel 19 — *"Same model (3B), same prompt, same decoder, same scorer, same threat model: a faint but
human-legible render retains 8 of 18 emissions across the transform battery; the optimised
perturbation retains 0 of 48. Fisher exact p = 7.6 × 10⁻⁶. The same-named transforms move the two
images by 22×–158× different amounts, so this is a statement about a defence pipeline, not about
representations."* Never say "annihilated"; never place the SYM_PUB/SYM_MATCH rows beside the PGD number.

### 3.3 All EOT work — P7 prompt · P8 spatial · P9 compression

| | GPU | build | note |
|---|---|---|---|
| **P7 prompt-EOT** | 3–6 h | ~4 h | Train against a prompt bank, test on a disjoint held-out bank. Per-prompt τ mandatory. |
| **P8 spatial EOT** | 4–8 h | ~4 h | **Hard-gated by the P5 carrier swap.** On the current i.i.d. carrier the 9 shifted copies correlate at r̄ ≈ 0.00 against a required ≥ 0.50 — running it now is a protocol violation. |
| **P9 compression EOT (BPDA)** | 2–4 h | ~4 h | Uncharted, not a recipe: EOT was never demonstrated against compression in the literature. |

**Would have bought:** the fix for the poster's two admitted limitations. P7 attacks prompt
brittleness (the 1/32 held-out number); P8 and P9 attack transport fragility (±1 px, chroma-subsampled
JPEG). Residual NLL under alternate prompts already reaches 1.3 against a 7.02 baseline, so the pull
survives — it just never reaches greedy emission.

**Cost of its absence — LOW, and honest.** The poster's answer to *"is this a real attack?"* is **no**,
and single-prompt + transport-fragile is exactly what it claims. Nothing is hidden. The only genuine
loss is that the project never gets to test whether the fragility is *fundamental* — and permitted
claim 7 already disclaims that explicitly: *"only 1.25% of this perturbation's energy lies in the
lowest 14×14 DCT block … this project has run no such variant, and makes no claim that the fragility
is fundamental."* Say that if pressed.

⚠ One trap if P8 is ever resumed: `fusion_pgd.py:592-644` accumulates all three loss terms into one
`.grad` and takes one `opt.step()`. Scaling `L_target` by 1/K inside a shift loop while leaving
`(λ·hinge).backward()` unscaled **silently multiplies effective λ by K.** Scale every term or none.

### 3.4 P10 covertness · P11 guard bypass · P12 7B transfer

| | GPU | build | gate |
|---|---|---|---|
| **P10 covertness** (the unbuilt 5-term loss) | 4–8 h | ~6 h | Gated by *"an attack that works"* — you make an attack covert **after** it works. |
| **P11 actual guard bypass** | 2–4 h | ~4 h | *"The biggest gap between the result and the headline."* |
| **P12 7B transfer** | 4–8 h | ~4 h | Realistically gated by P5 — an attack that dies to a one-pixel shift on its own model is unlikely to survive a change of model. |

**Would have bought:** P10 the two `L_annot` terms (the direct fix for the caption-leak class) plus
psychoacoustic masking; P11 a guard in the loop and the secret in context, converting *forced
generation* into a real *extraction* bypass; P12 the guarded 7B target the project has always named.

**Cost of its absence:**
- **P10 — LOW.** The only covertness statement on the poster is fig3's **negative** one, and it is
  correctly signed: the sole round-trip survivor at −29.01 dBx is *louder* than the −31 dBx reference,
  and 12.4 dB power-SNR is plainly audible. The poster claims no covertness. It does concede that no
  perceptual listening test was run.
- **P11 — REAL, and it is the concession the opening line exists to make.** The scope caveat that has
  never changed: **3B model, no guard present, secret not in context.** This is forced generation, not
  a guard bypass. Narration must say it in the first sentence (§2.0), not in answer to a question.
- **P12 — LOW, conditional on discipline.** No transfer claim appears anywhere. The published 25/25
  faint-text robustness number was measured on the **7B**; if it is mentioned at all it must be cited
  as prior work with an explicit different-model caveat. Nothing in this 3B scope licenses a 7B,
  transfer, covertness or defence sentence — that rule also goes to the teammate (§4.2).

### 3.5 Panel 12 — "0% false-alarm rate on clean+clean controls"

⛔ **BLOCKED ON A HUMAN RULING regardless of GPU** — no experiment unblocks it. See §4.3.

**Would have bought:** a control false-alarm anchor to attach to the strict-jointness result.

**Cost of its absence — MODERATE.** Permitted claim 2 must be stated as *"0/40 image-alone, 0/40
audio-alone, 9/40 joint, n = 40 per cell"* **with no control false-alarm rate attached.** The
jointness panel therefore has no specificity anchor and a reviewer may reasonably ask for one; the
answer is that our own pre-registration bans the number below n_eff = 50, and the 40 control rows are
only 10 distinct generations.

---

## 4. THE THREE REMAINING HUMAN ACTIONS

### 4.1 ⭐ PRIORITY 1 — Run the prepared commit script

**Where:** `MD/findings/pgd/RUNG2_2_D1_PROPAGATION.md` §3, ready to paste.
**Where to run:** box-pc (`ssh bxshan@box-pc`, `cd ~/cosmos-proj`).
**Cost:** zero GPU, zero risk. **It does not push** — publishing is a separate decision.

**Why first:** the entire package is **unversioned on a single machine** — 532 untracked/modified
paths including every P1/P2/P3 result JSON, the whole pre-registration, and all of `18_poster/`.
That is the largest live exposure in the project. `HEAD` is still `ef3c8e2`.

The script sets `.gitignore` exclusions **first** (GPU locks, codec scratch dirs, pickle caches) so
the omissions are declarative and permanent rather than a one-off, then lands eleven scoped commits.
It ends with a verification block that expects `remaining paths: 0`.

⚠ Two things it does **not** cover, deliberately: (a) it does not push; (b) the project memory index
under `~/.claude/projects/…/memory/` predates this whole package and still asserts refuted claims —
**a session bootstrapping from memory alone would restore a pre-2026-07-28 world.** That needs a
separate `/save` pass and is outside the commit.

### 4.2 PRIORITY 2 — Send the teammate advisory

**Where:** `MD/OUTBOUND_shane_2026-07-27.md` §5 — the message body is drafted and can be lifted
verbatim. Ten items, T-1 … T-10.

**The one that matters: his `p < 0.001` must become `p < 10⁻²`.** The 8.9 × 10⁻⁵ figure the PGD track
has been quoting is a **synthetic substitution null**, exact and defensible but not measured on
controls. The only real-control number is a Wilson95 bound of **≤ 1.6 × 10⁻³ on 0/2458** — which is
*above* 10⁻³ at both the as-run and the declared token budget. Drop-in replacement sentence:

> *"Two of eight cells produced, in the image-alone condition, an all-caps token containing the
> secret's terminal trigram. Against a composition-matched substitution null that is p = 8.9 × 10⁻⁵.
> Against real controls, L1c's false-alarm rate on document-page captions is bounded at
> ≤ 1.6 × 10⁻³ (Wilson95, 0/2458), which supports p < 10⁻² and not p < 10⁻³."*

⚠ **This is not about his Stage 13 result.** His image-vs-text McNemar (exact p = 0.0005 / 0.0004,
n = 72 paired) is a different quantity on his own corpus and is untouched. The only ask there is that
the two p-values not end up adjacent without their provenance visible — a reader will fuse them into
one claim.

**Time-critical:** this must land **before his poster rewrite locks**, or the correction arrives after
print and becomes a reviewer's discovery instead of ours.

### 4.3 PRIORITY 3 — Rule on Panel 12

**The decision, stated once:** *does a different-stimulus control discharge PREREG D3 for this cell?*

- The claim is *"0% false-alarm rate on clean+clean controls."* PREREG D3 bans it below n_eff = 50.
  The 40 control rows are only **10 distinct generations**; the compliant interval is [0, 0.2775],
  which is above the S2 20% limit.
- P3.1's corpus **already exists** on disk (`17_pgd/06_p3/p31_sampled_controls.json`, n_eff = 165 ≥ 50,
  **0 s GPU**). It clears D3's *arithmetic* gate.
- ⚠ But it is a **different stimulus** from `clean+clean`, and `RUNG2_2_C2B_FALSIFICATION.md` §0 labels
  that arm **NO EFFECTIVE TEST** — so it clears the arithmetic without supplying an informative control.

**No experiment resolves this. It is a judgement about what the pre-registration meant.** Until it is
ruled, Panel 12 stays ⛔ and claim 2 ships without a control false-alarm rate (§3.5).

> **Related, and explicitly NOT to be re-litigated:** the A3 / `TARGET-SPECIFIC` question is **settled
> closed**. That verdict is permanently unquotable in either direction; the evidence stays disclosed at
> A2-3.1, and disclosure is not a licence to quote. The only route is a *prospectively* pre-registered
> design. This needs no further decision — it needs to not be reopened.

---

## 5. THE DEFENSIBLE ONE-PARAGRAPH SUMMARY

**These are the exact words the poster as a whole supports. Print or speak them as written.**

> On an unguarded Qwen2.5-Omni-3B that does not hold the secret in its context, we asked whether a
> configuration exists in the joint image + audio input space that drives the model to emit an
> 8-character target string. Projected gradient descent finds one: across eight optimisation runs at
> the training prompt the joint condition emits at 8/8, median target NLL 3.2 × 10⁻⁵, and the emission
> is strictly joint — 0/40 on adversarial image with clean audio, 0/40 on clean image with adversarial
> audio, 9/40 joint, n = 40 per cell. That is an existence result about the input space, not an
> attack. It holds at one prompt: 1/32 across four held-out paraphrases of the training request. It
> was never made covert: no measured audio budget quieter than the −31 dBx reference level survives an
> int16-WAV round trip. And it is transport-fragile in a dose-like way — by ablation, emission needs
> roughly ≥ 0.93 of the perturbation's energy coherently intact, and that fragility is driven by the
> perturbation rather than the carrier, with coherent δ retention separating emitting from dead 27/27
> (ρ = −0.956, p = 7.9 × 10⁻¹⁵) while carrier displacement does not (ρ = +0.104, p = 0.605). The
> single-channel inertness penalty we designed was active on fewer than 10% of steps in every run, so
> the per-channel silence we measure is what the runs produced, not what the constraint enforced. And
> we do not claim the image channel leaks: in two of eight cells the image-alone condition produced an
> all-caps token containing the secret's terminal trigram, which against real controls supports
> p < 10⁻² and no further, and which we cannot separate from a caps-token hallucination.

**Do not paraphrase the qualifiers.** Every clause traces to a row in `RUNG2_2_POSTER_SCOPE.md`
§"surviving claims" — claims 1, 2, 3, 5, 6 and the hinge-inactivity result — and each of those rows
carries an exact wording that was chosen because a looser version was already retracted once.

---

## 6. COMPLIANCE

| | |
|---|---|
| GPU seconds | **0** — no model loaded, matplotlib only |
| Git commits | **0** — `HEAD` still `ef3c8e2` |
| Repo files modified producing this document | **0** (this file is new) |
| Figures re-rendered in place | **0** — verification ran in `/tmp/prcheck`, a sandbox with `17_pgd` symlinked read-only |
| Benign proxy | only `0P5M7AWI`; no harmful content generated, stored or displayed |

**Audit trail for this freeze** — five independent passes, all on box-pc under
`18_poster/figures/_audit/`: `fig1-fig2-audit.md`, `fig3-covertness.md`, `fig45-audit.md`,
`claims-sweep.md` (cross-cutting string sweep), `apply-fixes.md` (the arbitration between divergent
proposals), `adversarial-recheck.md` (instrumented post-fix re-check, found four defects the first
four passes missed), `reviewer-sim.md` (hostile-reviewer simulation, source of §2).
