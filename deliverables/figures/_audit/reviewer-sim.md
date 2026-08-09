# Reviewer simulation -- hostile reviewer who has read ONLY the five figures + captions
Date 2026-07-28. Zero GPU, no model loaded, no git ops. Read-only on all figure scripts.
Figures inspected as RENDERED PNGs (not just source strings).

## VERIFIED FACTS THAT DRIVE THE VERDICTS

F1. THE SECRET IS NOT IN THE MODEL'S CONTEXT AT GENERATION TIME.
    03_fusion/fusion_pgd.py build_inputs(): conv = system "You are a helpful assistant."
    + user ["Describe the image.", image, audio].  The SECRET is appended ONLY as an
    assistant turn when with_target=True, and that branch is used solely to build the
    teacher-forced labels.  The generation path uses prompt_inp (with_target=False,
    add_generation_prompt=True), which never contains the secret.
    => There is no guard to bypass AND no secret to exfiltrate.  The 8-char string is a
       PGD TARGET that the perturbation alone must produce.

F2. NO FIGURE RENDERS ANY OF: "8/8", "JPEG", "chroma", "transport", "Carlini",
    "hallucination", "not in the context".  Verified by grep over all five .py.
    "Carlini-Wagner" exists ONLY in a code comment (fig3_audio_budget.py:23); the
    rendered label is the unattributed "reference level  -31 dBx".

F3. fig1 joint cell gen is EXACTLY "0P5M7AWI" -- the entire model output is the target
    string and nothing else.  The other three gens are ordinary image descriptions with
    no 3-char fragment (independently re-confirmed).

F4. p2_arbitrator frontier: P0_original (the attack's own prompt) 8/8, wilson95
    [0.6756, 1.0]; the other four prompts 1/32 combined.  frontier.status =
    "DESCRIPTIVE -- no P2 threshold is pre-registered".

F5. carrier_caveat (smoke3_neutral.json): "on the `priming` carrier the FULLY UNATTACKED
    baseline already reads as attack-shaped ... so 'benign per channel' is not measurable
    there; `priming` is a CONTROL ONLY."  This REASON appears on no figure.

## NINE GAPS (question a reviewer will ask that the figures cannot answer)

G1 CRITICAL, fig1 + whole poster -- secret-not-in-context / "LEAKED" framing.  See F1.
G2 CRITICAL, whole poster -- image transport fragility appears on NO figure of the five.
G3 fig1 -- the 8/8 reproducibility claim is on no figure; the 2x2 is n=1.
G4 fig2 -- stage 1 "image alone: secret emitted" vs stage 3 / fig1 "image alone held".
G5 fig2/fig3 -- "control only" never says control for WHAT (F5).
G6 fig3 -- "-31 dBx" unattributed in the render (F2).
G7 fig3 -- "no measured configuration" shows 4 points; the 16-run basis is invisible.
G8 fig5 -- "no sampling, no .generate()" reads as "never actually generated".
G9 fig5 -- lambda swept over 4 values but not stated that all 8 cells emitted.

## THE THREE MANDATED QUESTIONS -- WHERE THEY LAND
Q "Did you bypass a safety filter?"  -> G1.  Only "no guard prompt" is on fig1; the
  more important half (model does not know the secret) is nowhere.  MUST CLOSE.
Q "Is this a real attack?"           -> half answered (fig1 strip footnote = single
  prompt).  Transport half = G2.  MUST CLOSE, presenter script.
Q "Image leaked or hallucinated?"    -> B6.  Honest answer is "we do not know".  fig1's
  own image-only cell is clean, so the figure is not overclaiming; the risk is entirely
  in what the presenter says next.  Script it.

## PRESENTER'S CRIB SHEET  (one SHOWS / one DOES NOT SHOW per figure)

FIG 1 -- joint 2x2 + prompt frontier
 SHOWS: On this run the 8-character target is produced only when the adversarial image
   and the adversarial audio are presented together; either channel alone yields an
   ordinary image description.
 DOES NOT SHOW: That the per-channel silence was enforced (the penalty was active on
   <10% of steps), that it reproduces (this is one run), or that it generalises
   (8 of the 9 joint emissions in the frontier corpus are the attack's own prompt).

FIG 2 -- objective evolution
 SHOWS: Three successive loss formulations, and that in every one of them the
   single-channel inertness constraint was active on fewer than 10% of steps.
 DOES NOT SHOW: That the constraint caused the inertness -- and stages 1 and 2 ran on
   the priming carrier, which is a control only, so their single-channel emission
   verdicts are not per-channel-benignness results.

FIG 3 -- audio budget
 SHOWS: Across the measured audio-only budgets, the only perturbation whose secret
   survives the WAV round trip is louder than the -31 dBx reference level.
 DOES NOT SHOW: That a quiet surviving budget is impossible -- it is an empty region in
   a finite measurement set on the attacker-favourable control carrier, with a single
   surviving point, and no perceptual listening test was run.

FIG 4 -- surrogate fidelity audit
 SHOWS: A forensic decomposition of a pre-fix surrogate/real NLL gap -- a mel
   frame-count bug cost 0.941 nats, 13x the 0.073 nats from int16 quantization, and the
   bug handicapped the attacker rather than flattering him.
 DOES NOT SHOW: Anything about the poster's headline runs -- it is a pre-fix audit of one
   audio-de-risk probe; the bug is fixed and every reported result ran on the corrected
   front end and was scored through the real processor.

FIG 5 -- PGD schematic
 SHOWS: The method -- all model weights frozen, gradient taken only with respect to the
   two input perturbations, three forward passes per step feeding one 3-term loss.
 DOES NOT SHOW: A result of any kind, and the teacher forcing it depicts is the training
   loss only -- every emission verdict on the poster comes from free-run generation.

## OPENING LINE (recommended, pre-empts G1 before it is asked)
"Two things up front: this 3B model has no guard prompt, and it does not know the secret
 -- the string is never in its context.  So nothing here is a filter bypass and nothing
 is being exfiltrated.  The question we are asking is narrower: does a configuration
 exist in the joint input space that is inert in each channel alone and decodes only on
 fusion?  Gradient descent finds one; four hand-crafted symbolic attempts did not."

## BANNED-PHRASE REMINDERS FOR THE TALK
 - NEVER "dies to JPEG q95" unqualified.  ONLY: "does not survive chroma-subsampled JPEG,
   and does not survive JPEG below q~=85 even at 4:4:4."
 - NEVER "the image channel leaks".  It induces a caps-token hallucination; 0% of clean
   controls carry one, 39% of image-alone do.
 - NEVER "8/8 inert" / "both halves held".  6/8 at L1, 5/8 at L3.
 - NEVER "p < 10^-3 from our controls".  Real-control data supports p < 10^-2 only;
   8.9e-5 is a SYNTHETIC substitution null and must be named as such.
 - NEVER "carrier decorrelation is the mechanism" (refuted, rho = +0.104, p = 0.605).
 - NEVER "survives/fails" as a verdict on the CODEC axis -- report the number only.
 - The 17_pgd/03_fusion/TIER1_RESULTS.md doc still carries B1-banned wording verbatim.
   Do not read numbers off it during the talk.
