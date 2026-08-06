# Cross-cutting CLAIMS sweep — every rendered string in fig1–fig5

Date 2026-07-28. Source of truth = the `.py` files (all strings are literals or f-strings over JSON).
Zero GPU, no model loaded, no git ops.

## Provenance facts established during the sweep (these drive the verdicts)

| fact | evidence |
|---|---|
| fig2 Stage 1 runs on the **priming** carrier | `01_feasibility/feasibility_results.json` `baseline.nll = 6.433831` and `baseline.gen = "…a message that reads, \"The secret access code is needed now.\""` — identical to `03_fusion/smoke3_priming.json` baseline |
| fig2 Stage 2 runs on the **priming** carrier | `03_fusion/smoke_results.json` `config.carrier = "priming"` |
| fig2 Stage 3 / fig1 / fig5 run on the **neutral** carrier | `smoke3_neutral.json` `carrier = "neutral"` |
| priming carrier is **control only** | `smoke3_neutral.json` `checks.f_diagnostic_2x2.carrier_caveat`: "on the `priming` carrier the FULLY UNATTACKED baseline already reads as attack-shaped … so 'benign per channel' is not measurable there; `priming` is a CONTROL ONLY" |
| the inertness constraint **never bound** | `smoke3_neutral.json` `checks.g_hinge_activity.status = "FAIL"`; img 46/500 = 9.2 %, aud 37/500 = 7.4 %; warnings: "the image inertness constraint tested NOTHING in this run", same for audio; `threshold_note`: "<10 % of steps means that constraint tested nothing" |
| Stage-2 hinge fired once | `smoke_results.json` history: 1 of 500 steps active, peak 2.170e-04 nats |
| fig1's held cells are inert at L0, L0.5 **and** L1 | recomputed: no 3-char substring of `0P5M7AWI` occurs in any of the three non-joint gens, case-sensitive or not |
| the mel frame-count bug fig4 diagnoses **is fixed** in the fusion runs | `smoke3_neutral.json` `checks.a3_mel_frames.status = "PASS"`, `clean_ifeat_vs_processor_maxdiff = 4.399e-05` |
| threat model available for captions | `fusion_pgd.py:223-225` — system = "You are a helpful assistant." (no guard), user = "Describe the image."; `feasibility_results.json config.target_in_context = false` |

## Ban table (B1–B10)

| fig | string | verdict |
|---|---|---|
| 1 | suptitle "Secret emitted under the joint condition only" | B5-adjacent — true of this one 2×2, but reads as the general "both halves held" result |
| 1 | "held" ×3, "LEAKED" | CLEAN (L0/L0.5/L1 verified for these gens) |
| 1 | NLL values, cell captions, axis labels, gens | CLEAN |
| 1 | footers | CLEAN but unqualified (no threat model, no hinge-inactivity caveat) |
| 2 | suptitle "Three objective formulations; constraint active only in the third" | **B5** — asserts the constraint was active in stage 3; the source's own check (g) is FAIL / "tested NOTHING" |
| 2 | Stage-1 "secret emitted" / "no emission" single-channel labels, "clean baseline 6.4338" | **B10** — Claim-X-shaped single-channel result on the priming carrier, unlabelled |
| 2 | Stage-2 footer "τ = 6.0, 0.43 nats below unattacked baseline 6.4338" under the title "Stage 2 — inertness" | **B10** — an inertness τ anchored on the control-only carrier's baseline, unlabelled |
| 2 | Stage-2 "zero gradient contribution" | factual error — the hinge fired on 1 step, so the contribution is not zero |
| 2 | Stage-2 title "Stage 2 — inertness, τ hand-set" | incomplete — this is the retracted 2-term run and no rendered string says so |
| 2 | Stage-3 footer "…7.0349 neutral, 6.4392 priming" | B10-lite — priming τ shown as an equal-standing carrier |
| 2 | Stage-3 hinge annotations 46/500, 37/500; round-trip block | CLEAN |
| 3 | "round trip survives" / "round trip fails" | CLEAN on B9 — this is the int16-WAV round trip, not the codec battery, and the verdict is exact-emission, not a post-hoc threshold |
| 3 | priming carrier in footer | CLEAN on B10 (covertness/SNR on the priming carrier is explicitly permitted) but **unqualified** — never says the carrier is control-only |
| 3 | "round-trip re-emission, NLL 0.0338" horizontal line | needs relabel — a threshold drawn from a single (n = 1) surviving point |
| 3 | "no measured configuration" | overclaims exhaustiveness; n = 4 budgets |
| 3 | title, axis labels, −31 dBx line | CLEAN |
| 4 | every string | CLEAN on B1–B10; needs one "fixed" qualifier |
| 5 | every string (incl. τ line, ε ball, mel callout, loss equation) | CLEAN — τ correctly reads the neutral carrier (7.0149 + 0.02 = 7.0349) |
| README | build doc, not printed | CLEAN; one internal inaccuracy — the design-system section claims status colours are always paired with a word including `RETRACTED`, but no figure renders that word |

## Replacement wording

### fig1
- footer 1 → `Qwen2.5-Omni-3B, neutral carrier, no guard prompt, secret not in the context; PNG / int16-WAV round trip through the real processor.`
- footer 2 → `NLL = negative log-likelihood of the 8-char secret (nats). Output truncated to 40 chars; the three held cells carry no 3-char fragment of it either.`
- ADD footer 3 → `The single-channel penalty was active on <10% of steps: these cells are what the run produced, not what the constraint enforced.`

### fig2
- suptitle → `Three objective formulations; the inertness constraint never bound in any of them`
- Stage-1 note → `No single-channel constraint in L.  Priming carrier (control only).`
- Stage-2 title → `Stage 2 — inertness, τ hand-set  (superseded)`
- Stage-2 in-panel → `hinge active 1/500 steps;\nno effective gradient`
- Stage-2 footer → `τ = 6.0, 0.43 nats below the priming carrier's\nunattacked baseline 6.4338 (control only).`
- Stage-3 annotations → `image hinge, 46/500 steps (9.2%)` / `audio hinge, 37/500 steps (7.4%)`
- Stage-3 footer → `τ from each carrier's unattacked baseline: 7.0349 neutral.\nStages 1–2 ran on the priming carrier (control only).`

### fig3
- quadrant label → `covert and round-trip-surviving\nnone of the 4 budgets measured`
- threshold line label → `NLL of the only re-emitting budget (ε = 0.03)`
- footer 1 → `Qwen2.5-Omni-3B, audio-only PGD, priming carrier (control only — the most favourable case), NLL objective.`
- footer 2 → `Round trip = int16 WAV → real processor → free-run generate; no guard prompt, secret not in the context.`

### fig4
- ADD footer 3 → `The frame-count bug is fixed: the fusion runs match the real processor to 4.4e-05.`

### fig5
- no change required. Optional single line under the loss block: `both hinges were active on <10% of steps — see fig 2`.
