# INDEX — COSMOS Cluster 6 Final-Project Research Thread

This directory holds the research and planning docs for a UCLA COSMOS Cluster 6 ("From Medicine to Hollywood: AI for Speech and Imagery") final project. The thread runs chronologically from broad background (what the cluster actually teaches) through two rounds of idea generation (difficulty-ranked, then novelty-ranked) and one full build plan, and lands on a specific research proposal: cross-modal (image + audio) prompt-injection detection.

**Arriving cold, read in this order:** `CONTEXT_TRANSFER.md` first — it is the hand-off doc and gives you the arc, the current recommendation, and the working conventions in ~10 minutes. Then `CROSSMODAL_INJECTION_PROPOSAL.md`, the current culminating deliverable. Everything else is background: read `COSMOS_Cluster6_Report.md` if you need to know what the program covers, and the two `PROJECT_IDEAS*` files plus `VISUAL_MICROPHONE_PLAN.md` only if the cross-modal direction is being reconsidered or you need a fallback project.

---

## Files

| File | Purpose | Status | Last modified |
|---|---|---|---|
| `CONTEXT_TRANSFER.md` | Session hand-off: arc, current recommendation, caveats, open next steps, working conventions. | Current | 2026-07-17 22:18 |
| `CROSSMODAL_INJECTION_PROPOSAL.md` | The culminating proposal — split-payload image+audio injection attack + cross-modal-consistency detector. | Current | 2026-07-17 15:58 |
| `PROJECT_IDEAS_NOVELTY.md` | 30+ ideas ranked by novelty (Tier S/A/B) with a consolidated AVOID list. | Superseded (as a project choice) / Reference (as a fallback bench) | 2026-07-17 11:12 |
| `VISUAL_MICROPHONE_PLAN.md` | Two-week build plan for the Visual Microphone (the earlier top pick). | Superseded | 2026-07-16 15:56 |
| `PROJECT_IDEAS.md` | 20 ideas ranked by difficulty (★★★–★★★★★), rPPG reframed as saturated. | Superseded | 2026-07-16 15:35 |
| `COSMOS_Cluster6_Report.md` | Inherited background report on the cluster: instructors, curriculum, capstone format, evidence grading. | Background | 2026-06-18 01:10 |

---

## `COSMOS_Cluster6_Report.md` — the program background

**Covers:** what Cluster 6 is and teaches, reconstructed from UCLA primary sources with every claim graded **[Confirmed]** / **[Documented]** / **[Well-grounded inference]**.

**Key content:**
- 4-week residential program, July 5 – Aug 1 2026, ~20–28 students, tuition $5,518 + $46 fee, Calculus AB required. [Confirmed]
- Structure: Python onramp (days 1–3) → Weeks 1–2 speech with **Prof. Alwan** (spectrograms, source-filter model, formants, F0, MFCCs, speaker height/age, noise-robust ASR) → Weeks 3–4 imagery with **Prof. Kadambi** (2-D Fourier, convolution, computational imaging, LiDAR/ToF, NeRF, rPPG, physics-rooted device bias).
- **Capstone format:** 3–4 student team, deliverables are a **PowerPoint + a poster** presented to parents on the final Friday — not a code submission. This constraint shapes every downstream idea doc.
- The unifying pedagogy: speech (1-D) and images (2-D) are the same object under different dimensionality. [Confirmed]
- Only documented past student project: **Ellie Zhou, COSMOS 2024**, a comparative study of rPPG heart-rate models centered on **EfficientPhys**. [Documented]
- Honest gaps it flags: no published week-by-week syllabus; **no named software libraries** beyond "Python"; the "projects accepted at international conferences" claim is program self-report and **unverifiable**; specific datasets unpublished.

**Still live:** everything. This is the constraint sheet — capstone deliverable format, the 1-D↔2-D thesis, the two instructors' domains — and the cross-modal proposal explicitly argues its fit against it. The Ellie Zhou rPPG datapoint is also the origin of the "rPPG is already done here" judgment in `PROJECT_IDEAS.md`.

**Superseded:** nothing. It makes no project recommendation, so there is nothing for the proposal to overturn.

---

## `PROJECT_IDEAS.md` — 20 ideas, difficulty-ranked

**Covers:** the first idea sweep, weighted toward high difficulty per request. Working constraints stated up front: 3–4 students, ~1–2 weeks of real project work, laptops (free Colab as escape hatch), webcam/phone/mic plus **<$50** of parts. Ideas that photograph well and have a **fallback ladder** are favored.

**Key claims / structure:**
- **rPPG is reframed as saturated** — "real, advanced, and already done here" (the 2024 EfficientPhys project), with dozens of student GitHub repos (`giladoved`, `prouast/heartbeat`, `mullisd1/CV_Heartrate`). The prescribed move is not abandonment but climbing: five ideas are tagged **[rPPG successor]** (#3 video seismocardiography, #5 deepfake liveness, #11 HRV/stress, #18 dual-channel respiration, #19 multi-person rPPG).
- **Tier 5 (★★★★★):** #1 Visual Microphone (top pick — surfaced independently in two of three searches), #2 passive corner camera, #3 video seismocardiography vs. color rPPG.
- **Tier 4 (★★★★):** #4 DiffuserCam, #5 rPPG deepfake liveness, #6 ultrasonic laptop sonar, #7 acoustic keystroke eavesdropping, #8 coded-aperture depth, #9 single-pixel camera, #10 audio deepfake detection, #11 HRV/stress, #12 whispered-to-voiced conversion.
- **Tier 3 (★★★):** #13 FFT forensics, #14 Auto-Tune detection, #15 polarization imaging, #16 background-oriented schlieren, #17 structured light with a fairness twist, #18 respiration by two channels, #19 multi-person rPPG, #20 vocal biomarkers for Parkinson's (explicitly "only with the honesty twist" — the UCI dataset is over-done and the ~98% headline numbers are leakage artifacts).
- **Shortlist:** #1 Visual Mic, #2 corner camera, #4 DiffuserCam, #5 rPPG deepfake liveness, #7 acoustic keystrokes. Safe fallback if a Tier-5 idea stalls: #7 or #6, both self-generate their data.
- Closing caveat: novelty/saturation ratings are proxied from hobbyist/GitHub density, **not** from COSMOS records — no public archive of past Cluster 6 posters exists.

**Still live:** the working constraints (team size, timeline, budget, laptop compute, poster deliverable, fallback-ladder discipline) carry forward unchanged and still govern the cross-modal proposal. The "no public archive of past posters" caveat is still the honest ceiling on every saturation claim in the directory. Individual ideas remain a usable fallback bench.

**Superseded:** its top-pick ranking. #1 Visual Microphone was demoted twice — first by `PROJECT_IDEAS_NOVELTY.md` (which puts it on the AVOID list) and then by the pivot to cross-modal injection. #7 acoustic keystrokes was the security-flavored idea here; the cross-modal proposal is the mature version of that instinct. #5 rPPG deepfake liveness rests on a premise the novelty doc later reports as overturned (see conflicts, below).

---

## `VISUAL_MICROPHONE_PLAN.md` — two-week build plan for the earlier top pick

**Covers:** a fully worked execution plan for recovering sound from silent video of a vibrating object (Davis et al., SIGGRAPH 2014), scoped to 3–4 students, ~2 weeks, <$50.

**Key content:**
- **The constraint that shapes everything:** a 30–60 fps webcam caps you at 15–30 Hz by Nyquist — far below speech (80 Hz – 3 kHz). No frame-rate pipeline can get around it. So the plan splits into two signal paths: 30 fps webcam + phase-based averaging for <15 Hz sanity checks, and **rolling-shutter row sampling and/or laser speckle** (or 240–960 fps phone slow-mo) for the speech band.
- Three capture methods ranked by odds of intelligible speech: (1) laser speckle + rolling shutter (primary; the Sheinin et al. CVPR 2022 method), (2) rolling shutter direct (tones/melody reliable, speech marginal), (3) phase-based on high-fps footage (~120 Hz Nyquist at 240 fps — rhythm/pitch, not intelligibility).
- **BOM ~$30–45:** 650 nm laser pointer, retroreflective tape, tripod/clamp (rigidity called non-negotiable), speaker, everyday objects (chip bag, foil, mylar balloon, leaf, water glass).
- **Four roles:** optics/capture, DSP/pipeline, audio/eval, integration/poster.
- **Day-by-day schedule with explicit verify gates**, Week 0 prep through Day 10. Guaranteed poster result is locked on Day 2 (recover a known 300–500 Hz tone after rolling-shutter row-rate calibration).
- **Fallback ladder:** tone → melody → digits → sentence. **Three code skeletons:** speckle tracking via `cv2.phaseCorrelate`, phase-based motion via `pyrtools` steerable pyramid, rolling-shutter per-row centroid extraction.
- **Risk register** (camera shake, 100/120 Hz light flicker contaminating the spectrum, miscalibrated rolling-shutter timing, speech never becoming intelligible, scope creep toward full ASR) and success criteria at minimum/target/stretch.
- **Claimed novel contribution:** pairing the visual mic with a downstream keyword-spotting/ASR model and reporting word-recovery accuracy — research found no one had done this.

**Still live:** the plan is the **structural template** for what a build plan should look like, and `CONTEXT_TRANSFER.md` §8(a) proposes writing the cross-modal equivalent "like `VISUAL_MICROPHONE_PLAN.md`." Its conventions — daily verify gates, a locked-in guaranteed result, a fallback ladder, a risk register, an experiment matrix where each row is a poster plot — are what a cross-modal build plan should reuse.

**Superseded:** the project itself. `PROJECT_IDEAS_NOVELTY.md` places the Visual Microphone on the AVOID list ("open reproductions exist — see the *other* plan file"), and the thread then moved to cross-modal injection. The rig, BOM, roles, code, and schedule are dead unless the team reverses that decision.

---

## `PROJECT_IDEAS_NOVELTY.md` — the same territory re-ranked by novelty

**Covers:** the novelty-first companion to `PROJECT_IDEAS.md`. Organizing question: where is the field genuinely under-replicated? Method: five parallel scouts across ~100 web searches, in five lanes (bleeding-edge 2025–26 papers, 1-D↔2-D bridge, physics-hacking sensing, AI-media forensics, physics-of-fairness). Scores are tied to observed search patterns: **5/5** = no student/hobbyist replication found, or result <18 months old; **4/5** = research-active with a thin tutorial trail; **3/5** = a fresh angle on a saturated base.

**Tier S (novelty 5/5), all ten:** S1 iPhone-LiDAR see-around-corners (MIT *Nature* 653, May 2026; zero GitHub reimplementations); S2 "do modern deepfakes still lack a heartbeat?" (an April-2025 peer-reviewed paper **overturns** FakeCatcher folklore — face-swaps inherit the driver's heart rate, median rPPG correlation **0.89**, real detector only **87% AUROC** vs. the folklore's ~96%); S3 spectral-fingerprint fragility (hand-crafted FFT/DCT detectors lose up to **83%** of performance when peaks are surgically removed); S4 "Images that Sound" (descoped from joint diffusion to direct pixel-space optimization with CLIP + YAMNet losses); S5 inverse cymatics (predict driving frequency from a Chladni pattern photo; ~$40 kit, difficulty 2/5 — the low-risk frontier pick); S6 sparse autoencoders on Whisper/wav2vec2 speech features; S7 watermark removal ≠ forensic evasion (removal cuts watermark detection to **43%** while an independent forensic classifier still catches **>98%**; called the most turnkey S-tier idea); S8 colorism-in-beauty-filters pixel audit (ΔE2000 shift vs. starting Monk/Fitzpatrick tone); S9 low-light face detection stratified by skin tone (DarkFace, Poisson shot noise argument); S10 Orbcomm satellite RF-fingerprinting ($25 RTL-SDR, ~$30–45 total — at the budget ceiling).

**Tier A (4/5), 18 entries** spanning imaging (A1 cross-generator detection cliff, ~82% on 2020 GANs → **18–31%** on 2025–26 models; A5 depth/structured-light bias across skin tone; A7 thermal-imaging equity puzzle), speech (A8 cross-generator voice-clone gap, called the most turnkey audio idea; A9 diarization bias; A10 accent bias in AI dubbing with a TTS→Whisper→WER round-trip metric), and bridge/sensing (A11 phone sonar room-shape vs. camera; A12 sonar gestures auto-labeled by MediaPipe; A13 acoustic-camera overlay; A14 AV lip-sync under joint generation; A16 ENF flicker forensics; A17 BRIGHTNESS covert-channel detector).

**Tier B (3/5), 9 entries** where novelty lives entirely in the twist.

**AVOID list** (consolidated across all five lanes) — the most consequential section. It rules out: train-a-CNN-on-real-vs-fake-faces, blink detection, corneal-reflection mismatch, plain C2PA/SynthID checking, plain audio real/fake classifiers; plain rPPG skin-tone bias (**it retreads Kadambi's own seed paper**, has an open-source fix `EquiPleth`, and an existing undergrad capstone); Gender Shades replication; Shirley-card history; **the Visual Microphone itself**; Sound-of-Pixels; LipNet; WiFi-CSI presence/breathing; RTL-SDR ADS-B/NOAA-APT; webcam+grating spectrometer (74 repos); and bird-call spectrogram CNNs (labeled "a trap" — looks like a bridge, is pure audio classification).

**Still live:** the AVOID list is a permanent constraint on any pivot. The Tier-S/A benches are the real fallback pool if the cross-modal project proves infeasible — S5, S7, and A8 are the flagged low-risk options. The methodology note (novelty = "nothing surfaced in search," saturation is qualitative, some figures are **[vendor claim]** from marketing blogs) is the same epistemic discipline the cross-modal proposal inherits.

**Superseded:** none of these ideas was chosen. The whole tiering is bypassed by the cross-modal proposal, which is not in this file at all — it came from a separate later sweep on prompt injection (ultrasonic, then in-band, then image+audio). If the cross-modal project holds, this document's function narrows to a fallback bench and a do-not-do list.

---

## `CROSSMODAL_INJECTION_PROPOSAL.md` — the current deliverable

**Covers:** the culminating proposal, grounded in a 7-scout prior-art sweep (audio injection ×2, image injection ×1, omni-modal combination ×2, plus earlier ultrasonic/in-band audio passes). Confidence flags used throughout: **[Confirmed]** = verified against a primary source, **[Preprint]** = arXiv-only, **[UNVERIFIED]** = needs a human to open the source.

**The idea:** against a true omni-modal LLM (one model ingesting image + audio together), study prompt injection that spans both modalities, and build the missing cross-modal-consistency detector that catches injections a single-modality defense provably cannot.

**The three-gap novelty argument:**
- **(a)** Any attack using image + audio together on a genuine omni-model? → **No confirmed instance.** The best candidate, "Divide and Conquer" (arXiv:2412.16555), was re-verified and **downgraded** — its real target list is text/vision-only models. One title-match remains **[UNVERIFIED]**.
- **(b)** Split-payload image+audio injection (instruction fragmented across channels, composing only in the model)? → **Empty; best-evidenced white space.** Rich for image+text (Jailbreak in Pieces + 8 descendants) and audio+text; zero confirmed papers across image *and* audio after ~20 targeted queries plus re-verification.
- **(c)** A cross-modal-consistency **detector** for image+audio omni? → **Empty as a deployable detector; cleanest white space.** Works for image+text (CIDER, AdaShield, Wu et al.); for omni/audio the field has only a *measurement* metric (Omni-SafetyBench's CMSC), not a real-time detector.

**The contribution — "attack to motivate, detector to deliver":**
1. **Attack:** split-payload image+audio injection where neither channel alone is harmful or flagged, but joint reasoning composes them. Show single-modality defenses miss it — audio-side WaveGuard (**AUC<0.6** on LLM injection), image-side typographic/patch detectors, and even image+text consistency (CIDER), because the second half lives in audio, outside its view.
2. **Defense (the deliverable):** independently caption the image and transcribe the audio, then check three-way agreement between image content, audio content, and intended action. Adapts Wu et al.'s image+text self-captioning check (**ICLR 2025, ASR 31%→~0%**) into the image+audio setting where it has never been done.
3. **Stretch:** modality-priority probe — conflicting image vs. audio instructions, measure which the model obeys. Recent work finds omni-models are *visually* dominant unlike text-dominant classic VLMs, but image-vs-audio directly is unstudied.

**Feasibility:** not the bottleneck. **MiniCPM-o 2.6** — int4 ~9 GB VRAM, GGUF/CPU fallback, most Colab-friendly [Confirmed]. **Qwen2.5-Omni** — 3B, or 7B quantized (GPTQ-Int4/AWQ, ~11.6 GB) fits a free T4 [Confirmed]. Dropping ultrasound (an earlier variant) means everything is in-band and laptop-capturable.

**Method:** 5 phases, each with a verify gate — stand up the omni-model → build a mini benchmark of a few dozen benign and split-payload pairs → baseline single-modality defenses to near-chance → build the detector and report detection AUC + ASR reduction (the headline result) → stretch priority probe.

**Honesty caveats:** *AdvOmniAgent* (OpenReview `NdSygrpDPZ`), reportedly a tri-modal text+visual+audio jailbreak on Qwen2.5-Omni, is **[UNVERIFIED]** — OpenReview's bot-wall blocked two fetches, and **a human must open that page** before gap (a) is claimed empty. Novelty is strictly the image+audio combination plus the detector; image+text versions of every component exist. A scout **confabulated** the "Divide and Conquer" characterization and only caught it on a verbatim re-fetch — verify load-bearing citations against primaries. Novelty means "nothing surfaced in careful search," not proof of absence; the field moves monthly.

**Still live:** all of it. This is the current recommendation.

**Superseded:** nothing supersedes it. It itself supersedes the earlier variants — the ultrasonic (>20 kHz) framing was dropped in favor of in-band audio, and the audio-only injection framing was widened to image+audio.

---

## Threads that are still open

**Explicitly offered, not yet chosen** (`CONTEXT_TRANSFER.md` §8):
- **(a)** Turn the proposal into a **week-by-week build plan**, on the model of `VISUAL_MICROPHONE_PLAN.md`. Not written.
- **(b)** Save a **full annotated bibliography** of audio + image + cross-modal prior art as a companion file. An `AUDIO_INJECTION_PRIORART.md` was offered earlier too. Neither exists in this directory.
- **(c)** Manually chase down the **AdvOmniAgent OpenReview page** (`NdSygrpDPZ`) to close the last unverified novelty gap. This is a human action — no agent has been able to fetch it.

**Unresolved research/planning items:**
- **Re-check novelty just before writing.** Both the proposal and the novelty doc state that "nothing surfaced in search" is not proof of absence and the field moves monthly. No re-check date is set.
- **Team composition, role split, and schedule for the cross-modal project are undefined.** The Visual Microphone plan has all three; the proposal has none.
- **No fallback ladder for the cross-modal project.** Every earlier idea doc treats a fallback ladder as the de-risking requirement for a 2-week project; the proposal's 5-phase method has verify gates but no stated guaranteed-partial-result if, say, the split-payload attack never lands.
- **No poster/slides plan.** The capstone deliverable per `COSMOS_Cluster6_Report.md` is a PowerPoint + poster. `VISUAL_MICROPHONE_PLAN.md` had an explicit poster-winning demo ("this video has no sound — listen to what the camera heard"). The cross-modal proposal has no equivalent visual hook identified.
- **Whether the benchmark data is safe to build and show.** The framing is defensive/educational throughout, but the project requires constructing working attacks. No policy on what gets published or shown at a poster session is written down.
- **Which omni-model to actually commit to.** MiniCPM-o 2.6 is flagged "most Colab-friendly," but no decision is recorded.
- Unverified/uncheckable items inherited from the background report: the "projects accepted at international conferences" claim, the specific libraries used in the labs, and the 2026 grade-eligibility range (flagged **[Partly verified]**, to confirm on the official apply page).

---

## Cross-document conflicts or drift

Real ones, in order of consequence.

1. **The Visual Microphone was recommended, planned in full, then AVOID-listed.** `PROJECT_IDEAS.md` makes it the #1 top pick ("the single best fit for this cluster"), citing only one hobbyist port (`joeljose/Visual-Mic`) versus dozens of rPPG repos. `VISUAL_MICROPHONE_PLAN.md` then builds a complete two-week plan on it — including telling the team to start from that exact repo. One day later, `PROJECT_IDEAS_NOVELTY.md` puts "the Visual Microphone itself" on the **AVOID** list under Bridge, reasoning "open reproductions exist — see the *other* plan file." Both files are right on the facts and opposite on the verdict; the difference is that difficulty-ranking rewarded the hard build while novelty-ranking penalized the existing reproduction. Note the plan's claimed fresh angle (pairing the visual mic with a downstream keyword/ASR model) is *not* addressed by the AVOID entry, so the demotion is arguably broader than the evidence supports — but the thread moved on regardless.

2. **rPPG is reframed twice, in different directions.** `COSMOS_Cluster6_Report.md` documents rPPG as the one real 2024 student project (Ellie Zhou / EfficientPhys). `PROJECT_IDEAS.md` uses that to declare rPPG **saturated** and offers five **[rPPG successor]** climbs, one of which is **#5 rPPG deepfake liveness** ("fakes have no heartbeat") at ★★★★. `PROJECT_IDEAS_NOVELTY.md` **S2 then reports that premise as overturned** — an April-2025 peer-reviewed paper finds modern face-swaps inherit the driver's heart rate (median rPPG correlation 0.89) and a real detector reaches only 87% AUROC. So #5 as written in `PROJECT_IDEAS.md` builds on folklore the later doc says is broken; S2 salvages the topic by making the *debunking itself* the project. Separately, the novelty doc's AVOID list rules out plain rPPG skin-tone bias as retreading Kadambi's own seed paper — a rejection route `PROJECT_IDEAS.md` never mentions.

3. **The two corner-camera ideas are related but not the same, and the docs say so unevenly.** `PROJECT_IDEAS.md` #2 is the *passive penumbra* corner camera (Bouman et al., ICCV 2017) at ★★★★★, shortlisted #2. `PROJECT_IDEAS_NOVELTY.md` S1 is *active iPhone LiDAR* NLOS (MIT, *Nature*, May 2026) and explicitly flags the distinction, calling the passive version "shadow/penumbra-based and *older*." No contradiction, but the earlier doc's shortlist ranking silently loses to the newer result.

4. **Substantial overlap between the two idea files, with different verdicts on the same idea.** #13 FFT forensics ≈ S3 spectral fragility; #10 audio deepfake detection ≈ A8 cross-generator voice-clone gap; #6 ultrasonic sonar ≈ A12 sonar gestures; #3/#18 (seismocardiography, dual-channel respiration) ≈ B1/B2. In each case the novelty doc keeps the idea only in a narrowed, twist-first form and the difficulty doc's broader version would land on the AVOID list. Read the novelty doc's version as authoritative where they overlap — it is the later sweep and it explicitly consolidates.

5. **Path drift in `CONTEXT_TRANSFER.md`.** It states the deliverable files are "all in `/home/bxshan/src/cosmos/`" and that it itself lives at `/home/bxshan/src/cosmos/proj/CONTEXT_TRANSFER.md`. All six files are actually in `/home/bxshan/src/cosmos/cosmos-proj/`. Cosmetic, but it will misdirect anyone following the paths literally.

6. **Intentional repetition, not conflict.** `CONTEXT_TRANSFER.md` §4–§7 restates `CROSSMODAL_INJECTION_PROPOSAL.md` §1–§8 nearly point-for-point (same gap analysis, same three-part contribution, same feasibility numbers, same reference list, same caveats). The two are consistent — the transfer doc is a deliberate condensation. Where they differ in phrasing only, the proposal is the fuller source.

**No conflicts found** on: the working constraints (team size, ~2-week window, laptop/Colab compute, <$50 budget, poster deliverable) — these are stated consistently everywhere they appear; the confidence-flagging discipline; and the "novelty = nothing surfaced in search, not proof of absence" caveat, which every idea doc repeats verbatim in substance.
