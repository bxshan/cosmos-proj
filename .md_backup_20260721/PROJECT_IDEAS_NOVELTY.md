# COSMOS Cluster 6 — Project Ideas, Ranked by Novelty

**Cluster 6: "From Medicine to Hollywood: AI for Speech and Imagery"** (Kadambi — computational imaging/vision/2-D Fourier; Alwan — speech).

This is the **novelty-first** companion to `PROJECT_IDEAS.md` (which ranked by difficulty). Here the organizing question is: *where is the field genuinely under-replicated — what could a student team plausibly be among the first to do?*

## How this was researched & how to read the novelty scores

Five parallel research scouts swept five distinct "where's the white space?" lanes — **bleeding-edge 2025–26 papers**, **1-D↔2-D bridge ideas**, **physics-hacking sensing**, **AI-media forensics**, and **physics-of-fairness** — across ~100 web searches. Every novelty score is tied to an observed search pattern, not intuition.

- **Novelty 5/5** — frontier. A scout searched for prior student/hobbyist replication and found *none* (only research papers), or the underlying result is <18 months old. You could be first.
- **Novelty 4/5** — fresh. Research-active, little-to-no tutorial trail, but the base method has some public code.
- **Novelty 3/5** — a *fresh angle* on a base technique that is itself saturated. Novelty lives entirely in the twist; the plain version is done-to-death (and listed under "Avoid").

**Read the scores as "nothing surfaced in search," not proof that nobody has done it.** Search snippets are AI-summarized, so saturation is a *qualitative* signal (vendor repos, aggregator lists, GitHub topic counts), not a hit count. A few quantitative figures below trace to vendor/marketing blogs rather than peer review — flagged inline as **[vendor claim]**.

---

# ★ Tier S — Frontier (novelty 5/5)

The standouts. Each is a documented white space, grounded, and scoped to a laptop + 2 weeks.

### S1. iPhone-LiDAR "see around corners" — *a Nature paper from two months ago*
The cheap LiDAR in an iPhone/iPad Pro can image and track objects **hidden around a corner** via multi-bounce returns + a motion-as-synthetic-aperture fusion trick (MIT, *Nature* 653, May 2026). **Zero** GitHub reimplementations exist — only the authors' project page.
- **Do:** capture depth streams with Record3D/ARKit; implement the burst-fusion (mostly frame alignment + averaging). Scope down to **detecting a hidden moving object's presence/timing** behind a doorway rather than full 3-D reconstruction.
- **Why fresh:** searches for "iPhone LiDAR hidden object student / github NLOS consumer LiDAR" returned nothing beyond the source team. **Distinct from the passive "corner camera"** (which is shadow/penumbra-based and *older*) — this is active time-of-flight. **Fit:** Kadambi (depth/ToF). **Needs:** access to a Pro-model iPhone/iPad. **Difficulty 4/5.**
- arXiv:2605.17865 · https://cornar.media.mit.edu/

### S2. "Do modern deepfakes still lack a heartbeat?" — *re-test a broken folklore*
The famous "fakes have no pulse" claim (Intel FakeCatcher) was **overturned** by a peer-reviewed April-2025 paper: modern face-swaps *inherit* the driver's heart rate (median rPPG correlation 0.89), and a real detector only hits 87% AUROC — far below the folklore's ~96%. **The project is to reproduce the debunking**, then test rPPG against Sora-2/Veo-3-class *full-generation* video (an explicit open gap — only [vendor claim] numbers exist).
- **Do:** extract rPPG (POS/CHROM — itself a 0.7–3 Hz FFT problem, so it *is* Kadambi's curriculum) from real vs. face-swap vs. AI-generated video with pyVHR / rPPG-Toolbox; measure the shrinking gap.
- **Why fresh:** the *reversal* isn't in any tutorial or listicle yet. **Fit:** Kadambi + physiology bridge. **Difficulty 3/5** (off-the-shelf toolkits). Directly answers your earlier interest.
- *Frontiers in Imaging* 2025: https://www.frontiersin.org/articles/10.3389/fimag.2025.1504551/full · pyVHR: https://github.com/phuselab/pyVHR

### S3. Spectral-fingerprint fragility — *does the Fourier deepfake trick survive diffusion?*
GAN images leave periodic grid spikes in the 2-D FFT/DCT (from transposed-conv upsampling); classic detectors exploit them. A 2025 paper shows these hand-crafted detectors **lose up to 83%** of performance when the peaks are surgically removed, and they were built for GANs, not 2026 diffusion/video models. **The most load-bearing fit to Kadambi's 2-D Fourier curriculum on the whole list.**
- **Do:** reproduce `GANDCTAnalysis` (teaches DCT-of-images concretely) → test on Synthbuster's 9-generator diffusion set → replicate the simplified "peak-removal" attack to show fragility empirically.
- **Why fresh:** searches for "2-D Fourier image-forensics curriculum / DCT grid-artifact tutorial" returned **zero** beginner/teaching hits — near-zero-tutorial territory. **Difficulty 3/5** (numpy/scipy, no GPU). **2026 hook:** SpecSem-Net (arXiv:2605.17311) tests exactly this against Sora/Veo/Kling.
- Synthbuster: https://zenodo.org/records/10066460 · code: https://github.com/RUB-SysSec/GANDCTAnalysis

### S4. "Images that Sound" — *a picture that plays as its own spectrogram*
Generate an image that (a) looks like a recognizable picture **and** (b) when its pixel grid is read as a spectrogram and inverted (Griffin-Lim) plays a recognizable *sound*. The pixel array and the spectrogram are literally the same numbers — **the most literal possible embodiment of the cluster's "sound and image are one math" thesis.**
- **Do:** the source paper (May 2024) uses joint diffusion — **too heavy**. The feasible, *and genuinely novel*, descope: direct pixel-space optimization (gradient descent / CMA-ES) with loss = CLIP-image-class score + audio-classifier (YAMNet) score on the inverted audio. No diffusion training.
- **Why fresh:** the trivial "encode a logo into spectrogram shape" repo exists and is a gimmick; requiring the result to *classify correctly in both modalities at once* is the actual contribution, and no simple repo does it. **Fit:** the purest bridge. **Difficulty 3/5** in the descoped form — flag the descope on day 1.
- arXiv:2405.12221

### S5. Inverse cymatics — *recover the frequency from a photo of the sand pattern*
Cymatics demos all go frequency → Chladni sand pattern (1-D → 2-D). **Invert it:** photograph patterns across a frequency sweep, then train a CNN (or a node-line-counting CV heuristic) to predict the driving frequency **from the pattern image alone.** Closes the 1-D↔2-D loop in the unexplored direction.
- **Why fresh:** every cymatics resource found is one-directional (for art/demo); the *inversion* is unclaimed. **Fit:** bridge; a tangible demo of the Fourier/mode-shape identity. **Feasibility high, difficulty 2/5** — a ~$40 Chladni kit + an afternoon of data collection. A great **lower-risk** frontier idea.
- Chladni kit: https://www.arborsci.com/products/chladni-plates-kit

### S6. Sparse autoencoders to open up a speech model — *the interpretability wave hits audio*
The LLM "mechanistic interpretability" trend (sparse autoencoders decomposing activations into monosemantic features) reached *speech* models only ~10 months ago. Train an SAE on Whisper/wav2vec2 hidden states and find individual features that fire for **pitch, phoneme class, formants, emotion** — validated against Praat-extracted F0/formants (classic DSP as the ground-truth check).
- **Why fresh:** "github sparse autoencoder audio interpretability" returns **only LLM frameworks**; one paper states no prior work applied SAEs to ASR at all. **Fit:** Alwan (F0/formants/source-filter), made mechanistic. **Difficulty 3/5** — an SAE is an autoencoder + L1 penalty; runs on free Colab.
- arXiv:2509.24793 · arXiv:2605.12225

### S7. Watermark removal ≠ forensic evasion — *the C2PA/SynthID robustness gap*
"Check for a SynthID/C2PA watermark" is saturated. The **frontier** question: does *removing* a watermark actually make content forensically indistinguishable from real? A May-2026 paper says **no** — even after a "successful" removal that cuts watermark-detection to 43%, an independent forensic classifier still catches the content **>98%** of the time.
- **Do:** take watermarked images → apply an open removal tool (`remove-ai-watermarks`) → run an *independent* real-vs-AI classifier on the stripped output to test the three-way tension between removal, quality, and forensic stealth.
- **Why fresh:** the "removal ≠ evasion" framing is corroborated by *three independent* 2025–26 sources — genuine convergence, not one paper. **Difficulty 2/5** — mostly running existing tools + a before/after comparison. **Most turnkey S-tier idea.**
- arXiv:2605.09203 · tool: https://github.com/wiltodelta/remove-ai-watermarks

### S8. Colorism-in-beauty-filters pixel audit — *quantify what everyone only wrote about*
The "beauty filters lighten skin" story is *famous journalism* but **never rigorously measured**. Push a skin-tone-labeled face set (FairFace / Chicago Face DB) through popular filters and measure the luminance/ΔE2000 shift **as a function of the starting Monk/Fitzpatrick tone** — hypothesis: darker skin is lightened/flattened more.
- **Why fresh:** a scout explicitly concluded "no one appears to have done a rigorous, quantified, recent pixel-level comparison… this is a gap." **Fit:** Kadambi (physics-of-fairness) + the "Hollywood/media" half. **Difficulty 2/5**, ColorChecker-anchored for honesty.
- FairFace: arXiv:1908.04913 · Monk scale: https://skintone.google/

### S9. Low-light face detection stratified by skin tone — *build the benchmark nobody built*
The physics is textbook (Poisson shot noise ∝ √photons; darker skin returns fewer photons → sits deeper in the noise floor) but **nobody has published "face-detector recall on a real low-light dataset, bucketed by skin tone."** Run 3–4 detectors on DarkFace (10k real low-light faces), bucket by Monk tone, tie the gap to a measured SNR argument + a controlled descending-lux webcam experiment.
- **Why fresh:** scout found "no source cross-tabulates DarkFace/ExDark by skin tone — a clear gap." **Fit:** Kadambi (photon/SNR physics of fairness). **Difficulty 3/5** (manual bucketing is the labor). **2026 nuance:** pair with the landmark-audit counter-finding (arXiv:2604.06961) that pose/resolution, not tone per se, can drive such gaps — turns it into a rigorous "is it really skin tone?" study.

### S10. Orbcomm satellite RF-fingerprinting — *authenticate a satellite by its physical layer*
Receive real 137 MHz LEO Orbcomm downlinks with a $25 RTL-SDR, then go past reception to extract **per-satellite RF fingerprints** (carrier offset, clock drift, spectral shape) and classify satellite identity / flag spoofed transmissions — miniaturizing a 2025 paper (OrbID) with **zero hobbyist trickle-down**.
- **Why fresh:** basic RTL-SDR projects (ADS-B, NOAA-APT, hydrogen line) are massively saturated, but the *fingerprinting/spoof-detection* framing has no tutorials or repos. **Fit:** physics-based RF forensics (Kadambi); methodological cousin of audio fingerprinting (Alwan). **Difficulty 4/5**; scope to "tell 2–3 satellites apart." **Hardware ~$30–45** (near budget ceiling).
- OrbID: arXiv:2503.02118 · decoder: `fbieberly/ORBCOMM-receiver`

---

# ★ Tier A — Fresh (novelty 4/5)

Research-active, thin tutorial trail. Compact entries; ask me to expand any.

**Imaging / vision**
- **A1. Cross-generator detection cliff.** Plot "detection accuracy vs. generator release year" — public detectors crater from ~82% on 2020 GANs to **18–31%** on 2025–26 diffusion/commercial models. Evaluate a pretrained detector across GenImage/WildFake slices. *Kadambi. Diff 3/5.* (NTIRE 2026 challenge holds out brand-new generators for exactly this.) arXiv:2602.07814
- **A2. Full-face specular/Phong consistency.** The saturated "two eyes' reflections match?" check, updated: model whole-face specular highlights under a single-light Phong model and test against **diffusion** fakes (SD3/Flux), exposing the old corneal-only method's blind spot. *Kadambi. Diff 4/5.* SRI-Net arXiv:2602.06452
- **A3. Diffusion-prior deblurring of $5 optics.** Deliberately blur images with a dollar-store plastic lens/pinhole over a webcam, then recover with a pretrained one-step diffusion deblurrer — vs. a from-scratch Wiener-filter baseline you implement. "Classic DSP vs. generative prior." *Kadambi. Diff 2–4/5.* BlurDM arXiv:2512.03979
- **A4. Structured-light-as-ground-truth vs. monocular ML depth.** Build a gray-code scanner to make accurate depth GT for small objects, then map *where* MiDaS/Depth-Anything fail (textureless, reflective, thin). Reframes a saturated scanner build into a research instrument. *Kadambi. Diff 4/5.*
- **A5. Depth/structured-light bias across skin tone.** Test whether ToF/structured-light depth degrades on darker skin (lower NIR albedo → more dropout). **No public depth-camera skin-tone benchmark exists** — build the first, with a matte dark/light equal-geometry target to isolate albedo. *Kadambi fairness. Diff 4/5, needs a LiDAR iPhone.*
- **A6. Bias amplification with scale.** Show skin-tone *diversity collapses* as a generator family scales (SD-XL images measured 13.5% darker, ~30% less tone variance than SD-1.5) — counterintuitive, open code, and mirrors a speech twin (Whisper's accented-error rising small→large). *Cross-modal. Diff 3/5.* arXiv:2508.17465
- **A7. Thermal-imaging equity puzzle.** A cheap IR array measures tone-linked temperature offsets (~0.33 °C/tone-category, Emory 2025) **even though skin emissivity is tone-invariant** — so the bias is physiology/environment, not the sensor. That tension is the hook. *Kadambi-adjacent (his lab has thermal work — pitch as extension). Diff 4/5, ~$30–60 sensor.*

**Speech / audio**
- **A8. Cross-generator voice-clone detection gap.** Run AASIST (tiny pretrained, official repo) on ASVspoof, then test transfer to **2026 commercial TTS** (ElevenLabs/CosyVoice/XTTS-v2) to measure the real generalization gap. *Alwan. Diff 2/5 — most turnkey audio idea.* AASIST: github.com/clovaai/aasist
- **A9. Speaker-diarization bias.** Show a modern diarizer (pyannote community model, free) drops **children's/women's** speech in overlapping audio, and tie it to F0/vocal-tract physics via Parselmouth. Self-record the team reading one script. *Alwan. Diff 3/5.*
- **A10. Accent bias in AI dubbing/TTS.** Clone one script across accents (Speech Accent Archive) with XTTS-v2, score with a clever **round-trip metric** (TTS→Whisper→WER, no human raters needed) + MOS. Frames onto the AI-dubbing/ADR labor debate. *Alwan + Hollywood. Diff 3/5.*

**Bridge / sensing**
- **A11. Phone sonar room-shape vs. camera.** Chirp from the speaker, recover the room impulse response, estimate wall distances — then build an independent visual floor-plan (ArUco markers) and cross-check the two. *Bridge. Diff 4/5.* (CMU IPSN 2019, no student tutorial.)
- **A12. Sonar air-gestures, auto-labeled by a webcam.** Ultrasonic-Doppler gesture classifier where **MediaPipe Hands on the webcam auto-generates the training labels** (self-supervised audio↔vision loop); then cover the camera and show it works on sound alone. *Bridge. Diff 3/5, $0 hardware.*
- **A13. Acoustic-camera overlay.** 2–4 mic array + GCC-PHAT beamforming → paint a live "where's the sound coming from" heatmap on the webcam feed. 1-D correlation math → 2-D spatial annotation. *Bridge. Diff 3/5, ~$25–40.*
- **A14. AV lip-sync under *joint* generation.** Reproduce a SyncNet-style mismatch detector, then test the hypothesis that **Sora-2-class joint audio-video generation removes the mismatch signal** these detectors rely on — a concrete, unpublished question. *Bridge (Kadambi+Alwan). Diff 3/5.*
- **A15. Sealed-container liquid ID via WiFi CSI.** Classify what's inside an opaque bottle (water/saline/alcohol/oil) by its dielectric perturbation of WiFi between two ESP32 nodes. Every CSI hobby repo does presence/breathing — **none** do liquid ID. *Physics-hack. Diff 4/5, ~$15–20. NB: needs ESP32, not laptop WiFi.*
- **A16. ENF "flicker forensics."** A $2 photodiode extracts the mains-flicker grid-frequency signature from ambient light to timestamp/authenticate a recording — same ENF-extraction DSP as audio forensics, different transducer. *Bridge (imaging↔audio-forensics). Diff 3/5, <$20.*
- **A17. "BRIGHTNESS" covert-channel detector.** A photodiode + ML classifier that distinguishes covert screen-brightness data-exfiltration from normal screen use — flips the known air-gap *attack* into a novel *detector*. *Physics-hack/security. Diff 3/5, <$20.*
- **A18. Generator attribution (open-set).** Not just real/fake but *which model made this* — train on Synthbuster's 9 labeled generators, hold one out to test open-set generalization. Optional stretch: extend to **vocoder fingerprinting** of cloned voices (a real Kadambi↔Alwan crossover). *Diff 3/5.*

---

# ★ Tier B — Fresh angle on a saturated base (novelty 3/5)

Novelty is entirely in the twist — the plain version is in "Avoid." Table form.

| # | Idea | The novel twist (base is saturated) | Fit / Diff |
|---|------|-------------------------------------|-----------|
| B1 | **Dual-sensor cardiac cross-check** | Webcam-face rPPG **vs.** phone-accelerometer chest seismocardiogram, time-synced, Bland-Altman agreement across rest/exercise. Base rPPG-HR is 111-repo saturated; the two-device *validation study* is not. | Imaging+physio / 3.5 |
| B2 | **Respiration-rate-only** | Deliberately avoid the HR claim; breathing from chest-motion, cross-checked against an RGB-modulation estimator. Far less tutorialized than rPPG-HR. | Imaging / 2 (safe) |
| B3 | **Laser-speckle material ID** | $5 laser + webcam speckle → small CNN classifies material/surface. Speckle *capture* is a maker genre; the *ML classification* angle has only 1–2 research prototypes. | Kadambi / 2 |
| B4 | **Quantified sonification** | Build a vOICe image→sound converter (saturated), then run a **measured perceptual-learning study**: can a blindfolded teammate learn to ID shapes by ear? Every repo omits the experiment. | Bridge / 2 |
| B5 | **Tiny Wav2CLIP from scratch** | Train your *own* audio↔image shared embedding on a tiny self-collected dataset (vs. cloning the official checkpoint) → "play a sound, retrieve the matching photo." | Bridge / 4 |
| B6 | **Grating-webcam sky aerosol** | Webcam+grating spectrometer is deeply saturated; **cross-referencing sky-spectrum slope against a public PM2.5/AOT feed** to estimate air quality is not. | Kadambi / 3 |
| B7 | **Auto-exposure/AWB skin-tone bias** | Benchtop ColorChecker replication showing gray-world metering underexposes darker skin, + debunk the weakly-sourced "18% gray card = Caucasian skin" forum-lore against primary Kodak/ANSI docs. | Kadambi fairness / 2 |
| B8 | **Emotion-recognition racial bias** | NBA-headshot method (equal smile → Black players rated "twice as angry") via a free vision API tier. Note Microsoft *deprecated* its emotion API in 2022 — itself a finding. | Fairness / 2 |
| B9 | **Neural-codec voice clone: "how little audio?"** | Not "clone a voice" (a product now) but a rigorous *minimum-viable-reference-duration vs. fidelity/latency* study on a 2025-era ultra-low-bitrate codec. | Alwan / 3 |

---

# Top picks

| If the team wants… | Go with |
|--------------------|---------|
| **Max novelty, will-be-first** | **S1** (iPhone-LiDAR corners) or **S2** (heartbeat-reversal deepfake re-test) |
| **Deepest Kadambi-Fourier fit** | **S3** (spectral fragility) |
| **The purest 1-D↔2-D bridge** | **S4** (Images that Sound) or **S5** (inverse cymatics) |
| **Highest certainty of a clean result** | **S7** (watermark removal ≠ evasion) or **S8/S9** (fairness pixel audits) |
| **Strong result, lowest hardware/skill risk** | **S5** (inverse cymatics, $40 kit) or **B2** (respiration-only, $0) |
| **Genuine Kadambi + Alwan crossover** | **A14** (lip-sync under joint generation) or **A16** (ENF flicker forensics) |

---

# AVOID — saturated framings (consolidated across all five lanes)

Do these only as a 2-minute intro hook, never as the project:

- **Media forensics:** train-a-CNN-on-real-vs-fake-faces (2019 Kaggle canon); "watch the blinking" (2018, explicitly called outdated); basic corneal-reflection mismatch; "detect a SynthID/read a C2PA manifest" (fully tutorialized both sides); plain audio real/fake classifier with no cross-generator test.
- **Fairness:** plain rPPG/pulse-ox/SpO₂ skin-tone bias (**it's Kadambi's own seed paper + an open-sourced fix `EquiPleth` + an existing undergrad capstone** — retreads faculty's own ground); Gender Shades direct replication; Kodak "Shirley card" history; Bloomberg-style "AI draws CEOs white" prompt audit (already a published student replication); UNESCO default-female-assistant critique.
- **Bridge:** the Visual Microphone itself (open reproductions exist — see the *other* plan file); Sound-of-Pixels/PixelPlayer (public code + a course-project clone); Looking-to-Listen speech separation; vanilla LipNet lip-reading (a 199-star tutorial repo + many clones); plain image→sound sonification with no experiment; **bird-call spectrogram CNN** (looks like a bridge, is pure audio classification — a trap).
- **Physics-hacking:** WiFi-CSI presence/breathing/gesture (vendor repo ships it turnkey; also most laptops can't extract CSI); RTL-SDR ADS-B / NOAA-APT / hydrogen-line ("the canonical first SDR project"); generic webcam+grating spectrometer (74 GitHub repos, a published HS science-fair kit); Li-Fi audio-over-light; phone-magnetometer stud-finder; phone-accelerometer seismometer (MyShake, 2.7M users); camera-as-cosmic-ray-detector (DECO/CRAYFIS/CREDO, every sub-angle already published).
- **Bleeding-edge but already mainstream:** consumer Gaussian-splat room/object scanning (Polycam/Scaniverse) — only the *hidden-object* (S1) or *real-time monocular avatar* framings stay fresh.

---

*Methodology caveats: novelty = "nothing surfaced in search," not proof of absence. Saturation is qualitative (no raw hit counts available). Some cited accuracy figures come from vendor blogs — flagged [vendor claim] inline; treat as motivation, not citable fact. No public archive of past Cluster 6 posters exists, so none of these can be checked against what prior COSMOS teams actually built.*
