# COSMOS Cluster 6 — Final Project Ideas

**Cluster 6: "From Medicine to Hollywood: Artificial Intelligence for Speech and Imagery"** (Profs. Kadambi — computational imaging/vision; Alwan — speech processing).

Curated and difficulty-ranked, **weighted toward the high-difficulty tier** per request. Every novelty/saturation claim is grounded in a web search (references inline); where I found no prior student projects I say so explicitly.

---

## Working constraints (what "feasible" means here)

- **Team:** 3–4 students. **Time:** ~1–2 weeks of real project work. **Compute:** laptops, no GPU cluster (free Colab is an escape hatch where noted). **Capture:** built-in webcam + mic, phone camera, and <$50 of cheap parts (laser pointer, polarizer film, cardboard, a $15–25 fingertip pulse oximeter for ground truth).
- **Deliverable:** poster + slides. Ideas that *photograph well* and have a **fallback ladder** (a guaranteed partial result if the hard version fails) are favored — that's how you de-risk a 2-week research project.

## Difficulty scale

| ★ | Meaning |
|---|---------|
| ★★★★★ | Research-grade. Signal is faint or the pipeline is long; needs a fallback ladder. Highest ceiling, highest "wow." |
| ★★★★ | Hard. Real signal-processing or ML depth; a good team lands it with focus. |
| ★★★ | Solid and safe. Achievable end-to-end; novelty must come from the *angle*, not the base build. Good fallbacks / less-technical-teammate friendly. |

---

## On the rPPG project (you flagged it — here's the honest read)

Heart-rate-from-webcam is **real, advanced, and already done here** (the 2024 EfficientPhys project). A first iteration is genuinely quick to stand up, which is exactly why it reads as repetitive on a poster. Search confirms the *saturation*: dozens of student GitHub repos exist for single-subject average-HR rPPG (`giladoved`, `prouast/heartbeat`, `mullisd1/CV_Heartrate`).

**The move is not to abandon the skillset but to climb it.** Every idea in the "rPPG successors" group below reuses the same face-video signal-extraction infrastructure but pushes into a *harder, far-less-replicated* sub-problem — and crucially, searches found these done only in peer-reviewed papers, **not** as student/hackathon projects. Those are marked **[rPPG successor]**.

---

# ★★★★★ — Tier 5: hardest, highest ceiling

### 1. The Visual Microphone — recover speech from silent video ⭐ *top pick*
**The single best fit for this cluster: it is literally "Speech AND Imagery" in one project.** Play audio at an everyday object (bag of chips, plant leaf, foil), film it, and recover the sound from sub-pixel vibrations. Reproduces Davis et al. (MIT, SIGGRAPH 2014). This idea surfaced **independently in two of my three searches** — a strong signal.

- **Method:** Two viable capture paths. (a) *Rolling shutter:* a CMOS webcam/phone reads out row-by-row, so it secretly samples at the fast row-time, not the 30–60 fps frame-time → a kHz-class 1-D sampler. (b) *Laser speckle:* shine a $5 laser pointer at the object and film the reflected speckle pattern, whose translation amplifies micro-vibration (Sheinin et al., "Dual-Shutter Optical Vibration Sensing," CVPR 2022). Then FFT-heavy denoising → audio → optionally feed a small pretrained keyword/speech model (the imagery→speech bridge made concrete).
- **Novelty / saturation:** Guitar-string rolling-shutter clips are viral, but *quantitative audio recovery* is research-grade — search found **one** hobbyist GitHub port (`joeljose/Visual-Mic`) versus dozens of rPPG repos. There are even active patents on the smartphone version.
- **Feasibility:** Medium-high. Quiet room, good light, careful rolling-shutter timing calibration. **Fallback ladder:** (1) measure a guitar string's frequency or a fan's RPM from the shutter artifact [★★], (2) recover a pure tone / "hot cross buns" [★★★], (3) intelligible speech [★★★★★].
- **Refs:** Davis et al. 2014 — https://people.csail.mit.edu/mrub/VisualMic/ · Sheinin et al. CVPR 2022 — https://openaccess.thecvf.com/content/CVPR2022/papers/Sheinin_Dual-Shutter_Optical_Vibration_Sensing_CVPR_2022_paper.pdf · GitHub port — https://github.com/joeljose/Visual-Mic
- **Fresh angle:** Add a downstream ASR/keyword-spotting stage and report word-recovery accuracy vs. object stiffness — nobody in the search paired the visual mic with a speech model. Also carries a built-in eavesdropping-ethics discussion (very on-brand for the cluster's fairness thread).

### 2. Seeing around corners — the passive "corner camera"
Point a webcam at the floor *penumbra* at the base of a wall corner; the faint radiance gradient there encodes a 1-D angular video of the hidden scene (people moving out of sight). A doorway's two edges give stereo → 2-D localization.

- **Method:** Background-subtract and calibrate the penumbra; solve a light-transport linear inverse problem (squarely on Kadambi's 2-D Fourier/convolution turf). Reference code de-risks it: `vye16/corner-camera` (runs on recorded *and* live webcam, ships example videos).
- **Novelty / saturation:** ICCV-2017-level result, **near-zero hobbyist replication** — no Instructables/Hackaday builds surfaced, only Quanta-magazine-level journalism.
- **Feasibility:** ★★★★★ signal is tiny (needs controlled light, careful radiometry). **Fallback ladder:** count hidden movers → 1-D trajectory → stereo doorway 2-D tracking. Hardware ~$0 (tripod, hallway, lamp, tape).
- **Refs:** Bouman et al., "Turning Corners into Cameras," ICCV 2017 — https://people.csail.mit.edu/klbouman/pw/papers_and_presentations/cornercam_iccv2017.pdf · code — https://github.com/vye16/corner-camera · Torralba & Freeman, "Accidental Pinhole Cameras" — https://people.csail.mit.edu/torralba/research/accidentalcameras/
- **Fresh angle:** Replace the hand-crafted solver with a tiny 1-D CNN trained on simulated penumbra data, **or** measure how performance degrades with floor albedo (dark vs. light flooring) — a physics-of-imaging robustness study that echoes Kadambi's "physics-based fairness."

### 3. Video seismocardiography vs. color rPPG — two physical pulses, cross-checked **[rPPG successor]**
Recover the heart's *mechanical* pulse (seismocardiography) from tiny chest/neck motion — a **fundamentally different physical channel** than color-based rPPG (light absorption). Then compare the two pulses' timing/morphology on the same person.

- **Method:** Eulerian/phase-based motion magnification + optical flow (Farnebäck) on a chest/carotid ROI → vibration waveform; simultaneously extract color rPPG; align and analyze the pulse-transit-time offset between modalities.
- **Novelty / saturation:** Live, unsaturated niche — 2023–2025 peer-reviewed papers only (Nature Sci. Reports 2023; npj Cardiovascular Health 2024). **No student/hackathon projects found.** The two-modality cross-check is a genuinely novel framing.
- **Feasibility:** ★★★★ motion-magnification tuning is fiddly; open EVM implementations exist. Chest-visibility angle matters.
- **Refs:** "Non-contact heart vibration measurement…," Sci. Reports 2023 — https://www.nature.com/articles/s41598-023-38607-7 · "From video to vital signs," npj Cardiovasc. Health — https://www.nature.com/articles/s44325-024-00034-6 · arXiv:2408.09512
- **Fresh angle:** A motion-based pulse is *harder for a deepfake to fake* than a color one — ties directly into the media-forensics idea (#8) as a second verification channel.

---

# ★★★★ — Tier 4: hard, strong, well-scoped

### 4. DiffuserCam — a lensless camera made from Scotch tape
Remove a camera's lens, tape a diffuser over the bare sensor, and *compute* the image back out. Berkeley's Waller Lab publishes a complete build tutorial with notebooks; EPFL's `LenslessPiCam` gives a full Python toolkit.

- **Difficulty:** ★★★★ (physical PSF calibration is finicky; the reconstruction math — regularized deconvolution, FFT forward models — is *exactly* Kadambi's 2-D Fourier/convolution content).
- **Novelty:** Known university course project, **essentially unseen at high-school level**; no science-fair saturation found.
- **Feasibility:** Purpose-built for this. ~$40–60 (Raspberry Pi + Camera Module + tape), or unscrew a $15 USB webcam. Capture in days, rest is laptop algorithm work.
- **Refs:** Waller Lab tutorial — https://waller-lab.github.io/DiffuserCam/tutorial.html · LenslessPiCam — https://github.com/LCAV/LenslessPiCam
- **Fresh angle:** *Privacy-preserving imaging* — classify what's in front of the camera from the raw multiplexed measurement **without ever reconstructing a human-viewable image** (arXiv:2211.12864). Direct fairness/ethics-of-imaging hook.

### 5. rPPG liveness / deepfake detection — "fakes have no heartbeat" **[rPPG successor]**
Intel's FakeCatcher idea: a real face video contains a physiologically plausible pulse; many synthetic ones don't. Build a lightweight version, then push past replication.

- **Method:** Extract rPPG (POS/CHROM) from a multi-region facial grid → build PPG spatiotemporal maps → small CNN/classical classifier (real vs. synthetic) on FaceForensics++/Celeb-DF + self-recorded reals.
- **Novelty / saturation:** The core idea is a *saturated research topic* (FakeCatcher 2022; DeepRhythm; "DeepFakes Have No Heart") — a review panel may recognize a bare replication. But it's **not** a common student build (all hits were papers).
- **Feasibility:** ★★★★ getting rPPG signal clean enough to discriminate is the hard part; small CNNs run on a laptop.
- **Refs:** FakeCatcher (IEEE Spectrum) — https://spectrum.ieee.org · DeepRhythm arXiv:2006.07634
- **Fresh angle (this is what makes it fresh):** Published work targets 2019–2022 **GAN** deepfakes; test against **2025–2026 diffusion video** (Sora-class). Or go tri-modal: color rPPG + motion SCG (#3) + audio-visual lip-sync. No paper found combining all three. *Scope guard:* two modalities in two weeks, not three.

### 6. Ultrasonic laptop sonar — gesture sensing with just speaker + mic
Emit an inaudible ~18–22 kHz tone from the laptop speaker, capture the echo, and read hand motion from Doppler shifts. Turns a bare laptop into radar with **zero external hardware and no dataset** (self-generated signal).

- **Method:** Play a sine via `sounddevice`; STFT around the carrier; measure up- vs down-shifted sideband energy → velocity signature → SVM/RF classifier or thresholds (SoundWave/FingerIO lineage).
- **Novelty:** **Low saturation** as a student project — this is CHI-paper systems research, rarely attempted at HS level. Very high wow factor.
- **Feasibility:** ★★★★ main risk is hardware: many laptop speakers/mics roll off hard above ~18 kHz — **probe the usable band first**; fallback to a ~15–16 kHz audible chirp.
- **Refs:** FingerIO — https://fingerio.cs.washington.edu/fingerio.pdf · SoundWave (Gupta et al., CHI 2012)
- **Fresh angle:** Same rig also does contactless breathing-rate monitoring — a nice speech-half/medicine tie-in.

### 7. Acoustic keystroke eavesdropping — hear what's being typed
Record typing with the built-in mic, classify which key from its sound. Reproduces the 2023 Harrison et al. result (93–95% on a MacBook) at small scale, then studies defenses.

- **Method:** Energy-onset segmentation of individual keystrokes → mel-spectrogram → small CNN (or MFCC+SVM baseline). Extension: recover words with a language-model prior.
- **Novelty:** Medium-low as a science-fair topic but **highly topical/security-relevant**; had major press in 2023.
- **Feasibility:** ★★★ **the safest high-yield idea here** — 100% self-collected mic data, no download, no GPU, reproducible in 2 weeks. (Listed at ★★★★ for the LM-recovery extension.)
- **Refs:** The Hacker News writeup — https://thehackernews.com/2023/08/new-deep-learning-attack-deciphers.html · arXiv:2403.08740 · transformer+LLM recovery arXiv:2502.09782
- **Fresh angle:** Cross-condition robustness (train on close mic, test on Zoom audio), or an LLM correction layer that recovers full passphrases.

### 8. Coded-aperture depth — a cardboard mask that sees in 3-D
Cut an optimized mask from black paper, drop it in a camera aperture, and recover an all-in-focus image **plus a depth map from a single photo** by detecting which depth-dependent blur kernel explains each patch (Levin et al., SIGGRAPH 2007).

- **Difficulty:** ★★★★ deconvolution with natural-image priors; mask insertion is mechanically fiddly.
- **Novelty:** Grad-course-level; **essentially never done by high-schoolers.**
- **Feasibility:** Needs a camera with a removable/large lens; mask ~$0. Calibrate by photographing a point light at known depths.
- **Refs:** Levin et al. 2007; FlatCam arXiv:1509.00116
- **Fresh angle:** Head-to-head vs. a pretrained monocular-depth net (MiDaS/DepthAnything, CPU-fine) — "physics vs. learned prior," including where the network *hallucinates* and physics doesn't. Very Kadambi-flavored.

### 9. Single-pixel camera — imaging with one photodetector + compressive sensing
A projector displays random/structured patterns on a scene; a single "bucket" detector (a $5 photodiode, or a webcam summed to one value) measures total reflected light; the image is reconstructed via compressive sensing.

- **Difficulty:** ★★★★ pattern-display↔measurement sync is the hard engineering; the math (Hadamard/Fourier bases, sparsity) is deep but tractable and ties straight to the Fourier curriculum.
- **Novelty:** Low-medium; rare as a HS build. A **Jan-2026 practical tutorial with Python notebooks** exists (arXiv:2601.15248).
- **Feasibility:** Classroom projector + $5 photodiode (or webcam-as-bucket, ~$0).
- **Fresh angle:** Sub-Nyquist race — plot reconstruction PSNR vs. measurement count for random+TV vs. Hadamard vs. a tiny neural decoder.

### 10. Audio deepfake detection — spotting AI-synthesized speech
Classify real vs. AI-generated (TTS/voice-cloned) speech from vocoder artifacts; optionally test against speech the team synthesizes with modern open TTS.

- **Method:** LFCC/CQCC/mel features → lightweight classifier (GMM/SVM or small AASIST-lite) → evaluate generalization to unseen spoof types + explainability (which bands flag a fake).
- **Novelty:** **Medium-high saturation** — a whole subfield with many repos; "just train a detector" isn't novel.
- **Feasibility:** ★★★★ ASVspoof 2019 LA is free but large (subsample for laptops).
- **Fresh angle (required to be non-cliché):** *Cross-generator generalization* — train on old vocoders, test on 2024–2026 TTS (the field's open problem), or fake *attribution* (which generator made it).
- **Refs:** Audio-Deepfake-Detection hub — https://github.com/media-sec-lab/Audio-Deepfake-Detection

### 11. Heart-rate variability & stress from video **[rPPG successor]**
Go past a single HR number to **beat-to-beat** intervals → HRV metrics (RMSSD, SDNN) → classify stress state (baseline vs. cognitive-load task).

- **Difficulty:** ★★★★ precise inter-beat timing from noisy rPPG is *much* harder than average HR — a real step-up on the same axis, not a repeat.
- **Novelty:** 2023–2025 papers only; **no student HRV/stress projects found.**
- **Feasibility:** Use an off-the-shelf rPPG front-end (pyVHR / rPPG-Toolbox) and spend team effort on the HRV/stress back-end. A $20–30 pulse oximeter or Polar strap gives ground truth.
- **Refs:** "Robust HRV Measurement from Facial Videos," PMC10376629

### 12. Whispered-to-voiced speech conversion
Turn whispered speech (no vocal-fold vibration, no F0) into natural voiced speech by synthesizing the missing pitch — a direct, vivid application of the **source-filter model** (whisper = filter without a periodic source) taught in Alwan's half.

- **Difficulty:** ★★★★–★★★★★ paired data is scarce; scope to a **classical source-filter resynthesis** on self-recorded whispers (extract spectral envelope, insert synthetic F0 excitation, resynthesize) rather than full neural conversion.
- **Novelty:** Low saturation — genuinely hard, rarely attempted by students, tight curriculum tie.
- **Refs:** MaskCycleGAN-W2N arXiv:2408.14797 (uses synthetic aligned pairs to dodge the data problem)

---

# ★★★ — Tier 3: solid, feasible, strong fallbacks / good for a mixed-skill team

### 13. FFT forensics — detect AI-generated images from frequency fingerprints
Software-only. Diffusion/GAN upsampling leaves periodic grid artifacts = bright peaks in the FFT/DCT spectrum. Reproduce a Synthbuster-style detector (cross-difference → FFT → peak features → small classifier), then **attack it** (JPEG recompress, resize) and measure the arms race. CPU-friendly, public data, generate your own positives. Maps directly onto the 2-D Fourier curriculum. *Difficulty rises to ★★★★ if you say something new about cross-generator robustness.* — arXiv:2502.15176

### 14. Auto-Tune detection in singing
Detect pitch-correction from the tell-tale stair-stepped, grid-snapped F0 contour. Build your **own** paired dataset (clean vocal vs. Auto-Tuned) and analyze the quantization signature. Fresh 2024 research topic, almost never a student project, culturally fun, ties to Alwan's F0/pitch unit. — ATDD dataset + `mahyargm.github.io/Auto-Tune-Detection`

### 15. Quantitative polarization imaging — $10 photoelastic stress camera
Two polarizer sheets + an LCD as a polarized backlight → image stress birefringence fringes in clear plastics, and reconstruct per-pixel Stokes parameters by rotating the analyzer. Directly echoes Kadambi's own "Polarized 3D" PhD work. Pretty fringes are ★★; *quantitative* Stokes imaging / force inversion is ★★★★. **Fresh angle:** detect stress concentrations in 3D-printed parts before they crack. — polarizer film ~$10–30.

### 16. Background-oriented schlieren — see invisible airflow/heat with a phone
Film a printed dot pattern through disturbed air (candle plume, breath, hot iron); optical-flow the apparent displacements → refractive-index/density-gradient map. ~$0. **Must quantify something** (airflow of different mask/vent designs; breath plume vs. distance) to rise above a pretty-picture demo — that's its risk. — Pocket Schlieren arXiv:2404.16060

### 17. Structured-light / photometric-stereo 3-D scanner — with a fairness twist
Projector Gray-codes + webcam → dense 3-D point cloud, **or** phone + moving flashlight → surface normals. The base build is the most "standard grad lab" item here (many repos), so **novelty must come from the angle:** scan surfaces of varied albedo/gloss/skin-tone and measure where structured light *systematically fails* — a hands-on version of Kadambi's equity-in-sensing agenda. Or use the **phone screen itself** as a programmable light source (2025 display-photometric-stereo). — Brown "Build Your Own 3D Scanner" course.

### 18. Respiration rate by two independent channels, cross-validated **[rPPG successor]**
Extract breathing rate from (a) chest/shoulder optical-flow motion and (b) respiratory modulation of the rPPG waveform (RSA), then **fuse and check the two against each other** rather than reporting one number. RR-from-video alone is saturated; the dual-channel agreement analysis is the differentiator (no specific prior found). ★★★ pure signal processing, no ground-truth device strictly required.

### 19. Multi-person simultaneous rPPG — room-scale vitals **[rPPG successor]**
Track HR (and RR) for **everyone in the frame at once**. Mostly an engineering step-up (per-face tracking + parallel pipelines + signal-quality gating + live dashboard), not new science — but standard student repos are all single-subject, so it still differentiates. ★★★ realistic 2-week scope.

### 20. Vocal biomarkers for Parkinson's — *only with the honesty twist*
Predict PD from sustained-vowel acoustics (jitter, shimmer, HNR). **Warning: this is one of the most over-done ML datasets in existence** (UCI, Little et al. 2008) — a plain classifier is a cliché reporting inflated ~98% numbers. Do it **only** as (a) a rigorous *subject-independent* cross-validation that exposes the leakage in those headline numbers, and/or (b) extracting jitter/shimmer/HNR **from scratch** to connect to the source-filter model. That critical-methodology framing is the actual contribution. — UCI "Parkinsons"; speechocean762 for a related L2-pronunciation-scoring alternative.

---

## Recommended shortlist

| Rank | Idea | Why | Difficulty |
|------|------|-----|-----------|
| 1 | **#1 Visual Microphone** | Only project that *is* "Speech AND Imagery"; appeared in two independent searches; strong fallback ladder | ★★★★★ |
| 2 | **#2 Corner camera** | Highest wow, near-zero replication, reference code de-risks it, built-in fairness angle | ★★★★★ |
| 3 | **#4 DiffuserCam** | Purpose-built tutorial → very landable; deepest Fourier content; privacy-preserving fresh angle | ★★★★ |
| 4 | **#5 rPPG deepfake liveness** | Your rPPG interest, but climbed into unsaturated forensics; test on 2026 diffusion video | ★★★★ |
| 5 | **#7 Acoustic keystrokes** | Highest *certainty* of a working result — no hardware/data risk at all | ★★★–★★★★ |

**Safe fallback if a Tier-5 idea stalls:** #7 (keystrokes) or #6 (sonar) — both self-generate their data and are guaranteed to produce *something* demoable.

---

*Novelty/saturation ratings are proxied from hobbyist/tutorial/GitHub ecosystem density, not from COSMOS records — no public archive of past Cluster 6 posters exists (the official cluster page and UCLA EE spotlight confirm the poster format but list no projects). Treat "no student project found" as "none surfaced in search," not a guarantee of none.*
