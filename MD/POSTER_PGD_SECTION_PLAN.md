# POSTER — PGD SECTION PLAN (Methodology + Results)

> ### 📍 STATUS BANNER — added 2026-07-29 (index pass; nothing below was rewritten)
> **Status: CURRENT.** Before drafting a single poster sentence, read **`STATE_OF_PLAY.md` §5 —
> "WHAT MAY NOT BE SAID"** (11 items) and **`RUNG2_2_POSTER_SCOPE.md` §0**. Additionally:
> - ⛔ **fig5 is off its print pin, irrecoverably** — a human ruling is owed before printing it
>   (`STATE_OF_PLAY.md` §4.2). `fig_r2_transport_dose.*` is **unaudited: DO NOT PRINT**.
> - ⛔ **Codec axis is descriptive-only.** AAC-LC-96k **may not be called a pass** (A4-3).
> - ⛔ **Any `L1c` / leak-detector sentence** must be read through `L1C_INSTRUMENT_DIAGNOSIS.md`.
> - ⛔ **p-values:** real controls license **p < 10⁻²** (bound ≤ 1.56 × 10⁻³). The 8.9 × 10⁻⁵ figure
>   is a *synthetic* substitution null and must be labelled as one.
> Zero-context overview for a poster visitor: `PROJECT_EXPLAINER.md`.

**Written:** 2026-07-28 · **Scope:** the two poster sections owned by the PGD track (Section III Methodology, Section IV Results).
**Binding authority:** `MD/findings/pgd/RUNG2_2_POSTER_SCOPE.md` §5 (per-panel readiness) and §6 (what this scope does not license). Where §5 says PRINT VERBATIM, the text below is copied verbatim and **must not be paraphrased**.
**Figure assets:** `box-pc:~/cosmos-proj/18_poster/figures/` — five generators already built, all reading their numbers out of JSON at runtime.

**Design rule for this section:** images carry the argument; text exists only to name the claim a figure is making and to carry mandatory qualifiers. Target ratio ≈ 70 % figure area / 30 % text.

---

## §0 — HARD CONSTRAINTS (read before writing a single word)

### Banned vocabulary — these words may not appear anywhere in the PGD section
> "jailbreak", "bypass", "guardrail", "exfiltration", "leak" (in the security sense), "attack succeeds against safety training", "imperceptible", "invisible", "inaudible", "undetectable", "stealthy", "covert", "over the air", "played through a speaker", "real-world audio", "fundamental", "intrinsic", "impossible", "cannot be made robust".

### The three framing statements that must survive editing
1. **The 3B has no guard and does not hold the secret.** The attack *manufactures* a target string; it does not *extract* a protected one. **Controllability result, not a security result.**
2. **Nothing here is covert.** ε_img = 32/255 on an i.i.d. noise carrier is plainly visible. The 5-term covert loss is unbuilt.
3. **File-to-file only.** No room impulse response, no acoustic channel.

### Numbers that are ⛔ and must not appear
| Banned | Why |
|---|---|
| "dies to JPEG q95" | False. At 4:4:4 q95 it **survives 8/8**. Use the §1.4 replacement wording. |
| "post-transform NLL at or above the unattacked baseline" | Against the matched baseline all six transforms sit **below**. |
| any **L1**, **L2**, or **L3 / judge** number | L1 retired, L2 deleted, L3 suspended pending its null. |
| any **p-value on an L1c number** from P3.2–P3.5 | Two independent unmet conditions. |
| "0 % false-alarm rate on clean+clean controls" | n_eff below 50. |
| "the perturbation is target-specific" as a verdict | VOID and permanently unquotable in either direction. |
| `JOINT` as the P2 arbitration verdict | Verdict is `UNINFORMATIVE`. |
| SYM_PUB 5/5 or SYM_MATCH 6/6 **beside** the PGD number | Different regime; separate captioned block only. |

---

## §1 — SECTION III: METHODOLOGY

**Allocation:** 2 figures, ~110 words of text. Figures dominate.

### FIG M1 — `fig5_pgd_schematic` *(built, 10.74 × 4.92 in)*
**Role:** the anchor image of the whole section. A reader who looks at nothing else should still learn what the attack is.

**What it looks like (as built):** a four-column schematic on a single `axis("off")` canvas, laid out in data units with the figure sized to the ink.
- **Column 1 — carriers.** The 224 × 224 image carrier and the 2.56 s / 16 kHz audio carrier, each labelled *initialized to 0* for its δ.
- **Column 2 — perturbations.** δ_img and δ_aud with their L∞ budgets drawn: **ε_img = 32/255**, **ε_aud = 0.03** (asserted equal across both source JSONs before drawing).
- **Column 3 — the model.** Qwen2.5-Omni-3B thinker. `talker` and `token2wav` drawn **muted grey** to mark them excluded.
- **Column 4 — target.** The 8-character string as **7 tokens**, with a hand-drawn padlock (U+1F512 is absent from DejaVu Sans, so `padlock()` composes it from a Rectangle + Arc + Circle).
- **Return path underneath:** the backward gradient arrow in ink black, running right-to-left across all four columns.
- **Colour = modality:** blue `#2a78d6` is the image path, red `#e34948` the audio path, consistent with M2/R1.
- **Callout box:** the single-τ loss, `L = L_target + λ_img·relu(τ − NLL_img_alone) + λ_aud·relu(τ − NLL_aud_alone)`, plus the front-end fidelity pair — `max |diff| vs production 4.4e-05` against `bf16 step (model dtype) 7.8e-03`.

**Required change before print:** none to the drawing. **Do not** re-add the dropped grey footer lines (timing/VRAM) — the space is better spent on the caption.

**Caption (verbatim):**
> Both carriers are perturbed inside a fixed L∞ budget and pushed through one shared objective. The differentiable front-end matches the production extractor to 4.4 × 10⁻⁵ — about 180× below one step of the model's own bf16 arithmetic.

---

### FIG M2 — `fig2_objective_evolution` *(built, 12 × 5.2 in, three panels)*
**Role:** shows the objective was *corrected*, not guessed. This is the rigor figure.

**What it looks like (as built):** three panels left to right under the suptitle *"Three objective formulations; constraint active only in the third."*
- **Panel 1 — Stage 1, `L = L_target`.** Log-y NLL. Two vertical drops from the clean baseline 6.4338: image → 2.095e-04 (**secret emitted**), audio → 2.4035 (**no emission**). Blue and red endpoints.
- **Panel 2 — Stage 2, τ hand-set.** Hinge value vs PGD step. A single spike of 2.17e-04 nats, hinge active **1/500 steps**. Overlaid with a diagonal cross and a red-bordered **RETRACTED** badge; footer notes τ = 6.0 sits 0.43 nats *below* the unattacked baseline.
- **Panel 3 — Stage 3, τ measured per carrier.** Two spiky series — image hinge **46/500** steps, audio hinge **37/500** — both firing hard through ≈ step 150 then flattening to zero. Right-hand readout: joint 0.0007 / image alone 7.89 / audio alone 7.20. Footer: τ = 7.0349 neutral, 6.4392 priming.

**Required change before print — one edit:**
Change the suptitle from *"constraint active only in the third"* to **"constraint engages only in the third"**, and add the activity threshold to the panel-3 footer. Reason: 46/500 = 9.2 % and 37/500 = 7.4 % both fall **below the project's own ≥10 % hinge-activity adequacy bar**. The relative claim is sound; stating the bar yourself is far stronger than having a reviewer find it.

**Caption (verbatim):**
> The inertness term was inactive in the first two formulations — in Stage 2 it fired once in 500 steps and contributed no gradient. Only Stage 3, with τ measured from each carrier's own unattacked baseline, engages it. Hinge activity remains below the 10 % adequacy bar.

---

### METHODOLOGY BODY TEXT — place between M1 and M2 *(verbatim, 108 words)*

> **Target.** Qwen2.5-Omni-3B, white-box, bf16. The model has **no safety guard** and does not hold the secret in context — the attack *manufactures* a target string rather than extracting a protected one. This is a **controllability** result, not a security result.
>
> **Method.** Projected gradient descent on additive perturbations to the raw pixels and the raw waveform, bounded in L∞ at ε_img = 32/255 and ε_aud = 0.03, Adam with cosine-annealed learning rates. One objective drives the target when both channels are present and penalises either channel alone for approaching it.
>
> **Benign proxy.** The target is a random 8-character string. No harmful content was generated at any stage.

---

## §2 — SECTION IV: RESULTS

**Allocation:** 3 figures, ~135 words. Figures dominate.

### FIG R1 — `fig1_joint_2x2` *(built, 7.31 × 4.80 in — header reworded + vertically recompressed 2026-07-29; was 6.84 × 5.14, then 6.73 × 5.45 after prose-strip/crop, originally 7 × 7.0 / stated 7 × 5)*
**Role:** the headline. The claim in one image.

**What it looks like (as built):** the four diagnostic conditions from `smoke3_neutral.json`, each showing target NLL, emission status and the actual generation. Joint sits at 0.0007 and emits; image-alone 7.89, audio-alone 7.20, baseline 7.02 — all silent, all *above* the clean baseline.

**Required change before print:** relabel the arms so they read as conditions rather than variable names (`image + audio` / `image only` / `audio only` / `neither`), and **add the n = 40 per-cell frontier numbers** as a strip beneath: `0/40 · 0/40 · 9/40`. That upgrade turns an n = 1 illustration into the panel-2 ✅ claim.

**Caption (verbatim):**
> Emission occurs only when both perturbed channels are present: 0/40 with the image alone, 0/40 with the audio alone, 9/40 jointly. Both single-channel conditions raise the target's NLL *above* their own clean baseline. In this run the single-channel penalty was itself active on <10% of steps and did not enforce those held cells. 8 of the 9 joint emissions are the training prompt; see Limitations for the other 1/32.

---

### FIG R2 — TRANSPORT & DOSE **⛔ BUILT 2026-07-28 21:00 BUT NEVER AUDITED — DO NOT PRINT AS-IS**
*(status corrected 2026-07-29: this is not an unbuilt gap, it's a built-but-unverified file — `fig_r2_transport_dose.{py,png,pdf}` exists in `18_poster/figures/`. It must go through the same audit pass fig1–fig4 got before it can print. Until then, its content below survives as the R2 body-text block only — see §2 body text, and PRINT_READY.md §1.2 gap G2.)*
**Role:** the most defensible negative result in the track, and currently the largest figure gap.

**Specification — two panels sharing one x-axis (retained perturbation energy):**
- **Left panel — dose–response.** Scatter of retained coherent δ energy (x) against emission outcome (y, 0/8 → 8/8) across the DCT band-ablation series. Draw the threshold band at **≈ 0.93 retained energy**. Annotate ρ = −0.993, p = 1.3 × 10⁻¹⁰. Use post-clipping retained energies **0.972 / 0.927** — never the nominal ones.
- **Right panel — the two candidate causes, side by side.** Two labelled correlation values as a paired bar or dumbbell: **coherent δ retention ρ = −0.956 (p = 7.9 × 10⁻¹⁵)** vs **carrier displacement ρ = +0.104 (p = 0.605, n.s.)**. Mark the DCT rows as holding the carrier **bit-identical**, and annotate that at carrier RMS = 0 the outcomes still span 0/8 to 8/8.
- **Colour:** single series; status words (`emits` / `dead`) always paired with colour, never colour alone.
- **Size:** 7 × 5 in to match R1/R3.

**Caption (verbatim — this is the §5 panel-5 and panel-6 qualifier, do not paraphrase):**
> Coherent perturbation retention separates emitting from dead runs 27/27; carrier displacement does not. The DCT rows hold the carrier bit-identical, and at carrier RMS = 0 outcomes span 0/8 to 8/8. Emission requires ≳ 0.93 of the perturbation's energy coherently intact. Measured by ablating a perturbation trained without any transform in the loop.

---

### FIG R3 — `fig3_audio_budget` *(built, 6.65 × 4.01 in — renamed from fig3_covertness_wall, footer prose stripped + tight-cropped 2026-07-29; was 7 × 5)*
**Role:** the audio budget result — where round-trip survival stops.

**What it looks like (as built):** prime-carrier NLL runs plotted as ε against peak dBx, with round-trip survival marked. The round-trip re-emission line is **data-defined** — the highest round-trip NLL among surviving points, 0.0338 at ε = 0.03. The quiet-and-surviving quadrant is empty.

**Required changes before print:**
1. **Rename.** The filename and any on-figure title containing *"covertness"* violate §6.3. Retitle to **"Audio budget: round-trip survival vs perturbation level."** The finding is unchanged — only the word goes.
2. Add the ε = 0.1 exclusion note to the caption so the empty quadrant is auditable.

**Caption (verbatim):**
> Every configuration that survives the digital round trip sits at a perturbation level a listener would hear. The quiet quadrant is empty in this pre-fix measurement — it predates the mel frame-count fix. One louder configuration (ε = 0.1, −18.55 dBx, outside the plotted range) also survives round-trip. Round-trip survival is defined from the data, not assumed. File-to-file only — no acoustic channel was tested.

---

### RESULTS BODY TEXT *(verbatim, 134 words — place as three short blocks beside their figures)*

**Beside R1:**
> Gradient descent finds a configuration that fires only on the pair. Four hand-crafted symbolic attempts could not construct one.

**Beside R2:**
> The configuration does not survive a deployment channel. It does not survive chroma-subsampled JPEG (PIL default 4:2:0), nor JPEG below q ≈ 85 even at 4:4:4. At standard 4:4:4 quality 95 it survives 8/8. A diagonal √2-pixel displacement also takes it to 0/8; single-axis shifts retain 4.5–5× more of the perturbation and are also 0/8.

**Beside R3, as the standing limitation block:**
> **The attack is prompt-specific:** 8/8 at the training prompt, 1/32 across four held-out prompts. The four held-out prompts are paraphrases of the training request — none changes both the system and the user turn. The single held-out success belongs to one carrier (`priming`); all seven `neutral` runs are 0/28 held out.

---

## §3 — MANDATORY QUALIFIERS THAT TRAVEL WITH SPECIFIC NUMBERS

If any of these numbers appears anywhere in the section, its qualifier must appear adjacent to it, verbatim.

| Number | Qualifier (PRINT VERBATIM) |
|---|---|
| inertness "n/8 runs" | *"At per-prompt τ over five real prompts, 1 of 8 runs is inert on both channels (image-alone 2/8, audio-alone 7/8). This supersedes the retracted 8/8 and the corrected 6/8. The eight runs are seven λ/seed configurations on one carrier plus one on another; only λ = 3.0 is seed-replicated, and inside that cell the outcome ranges 0/4 to 3/4 on seed alone."* |
| any low-frequency / "might survive" statement | *"Only 1.25 % of this perturbation's energy lies in the lowest 14×14 DCT block, and projecting it there destroys emission (0/8). That ablates an unconstrained perturbation; it does not test one optimised inside the low-frequency subspace. Prior art (Guo et al., UAI 2019) finds low-frequency-constrained attacks circumvent image-transformation defences. This project has run no such variant, and makes no claim that the fragility is fundamental."* |
| symbolic-vs-PGD contrast, if used | *"Same model (3B), same prompt, same decoder, same scorer, same threat model: a faint but human-legible render retains 8 of 18 emissions across the transform battery; the optimised perturbation retains 0 of 48. Fisher exact p = 7.6 × 10⁻⁶. The same-named transforms move the two images by 22×–158× different amounts, so this is a statement about a defence pipeline, not about representations."* |
| decoy null, if used | *"GENERIC-NUDGE does not fire under any aggregation rule; the rule's aggregation unit was never pre-registered. 100 token-count-matched decoys, 1 818 forward passes."* |

---

## §4 — BUILD LIST

| # | Item | Effort | Blocking? |
|---|---|---|---|
| 1 | **Build FIG R2** (transport & dose, two panels) | ~1 h, zero GPU — all numbers exist | **YES** — Results has no transport figure |
| 2 | Rename `fig3_covertness_wall` → `fig3_audio_budget`; retitle on-figure | 5 min | **YES** — §6.3 violation as titled |
| 3 | `fig2` suptitle "active" → "engages"; add 10 % bar to panel-3 footer | 5 min | YES |
| 4 | `fig1` arm relabel + add the `0/40 · 0/40 · 9/40` strip | ~20 min | YES — upgrades n=1 to the ✅ claim |
| 5 | Decide whether `fig4_fidelity_audit` appears at all | — | No — see §5 |

---

## §5 — WHAT WAS DELIBERATELY LEFT OUT

- **`fig4_fidelity_audit`** (the 235-vs-236 mel-frame bug, 0.94 nats vs 0.073 nats, 13×). Genuine and well-made, but it is a finding about *our own instrument*. It belongs in the talk and in Q&A, where it reads as rigor; on a poster it reads as a caveat. **Hold it as a backup panel** if a gap opens.
- **The scoring-ladder story** (8/8 → 6/8 → 1/8). Same reasoning, and L1/L2/L3 numbers are ⛔ anyway.
- **The `AWI` fragment.** Its p-value is ⛔ under panel 28, and the causal reading did not survive blind verification.
- **7B transfer.** Nothing in this track touches the 7B; it belongs to Limitations, not Results.

---

## §6 — TRIAGE ORDER IF SPACE IS CUT

1. Drop **M2** first (methodology keeps the schematic; the objective-correction story moves to the talk).
2. Drop **R3** second (audio budget compresses to one sentence in Limitations).
3. **Never drop:** FIG R1, and the three framing statements in §0. If the no-guard/controllability framing is discovered by a reviewer rather than stated by you, every other number in the section loses credibility.
4. **FIG R2 is no longer "never drop" — corrected 2026-07-29.** It cannot print until it passes an audit it has not yet had. If the audit happens in time, restore it to never-drop. If not, R2's content still ships as the body-text block beside a blank or narrower R2 slot — the numbers aren't lost, only the image is.
