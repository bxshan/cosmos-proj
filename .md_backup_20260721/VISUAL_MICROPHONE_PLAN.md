# Visual Microphone — Two-Week Build Plan

**Project:** Recover sound from silent video of a vibrating object (Davis et al., SIGGRAPH 2014), scoped for a COSMOS Cluster 6 final project.
**Team:** 3–4 students · **Window:** ~2 weeks of project time · **Budget:** <$50.

This plan is built around a **fallback ladder**: you lock in a guaranteed poster result early (recover a *tone*), then climb toward the trophy (intelligible *speech*). Each step has an explicit **verify:** gate — do not advance until it passes.

---

## 0. The one technical fact that shapes the whole plan

A normal webcam samples at 30–60 fps. By Nyquist that caps you at 15–30 Hz — **far below speech**. There is no way around this with a plain frame-rate pipeline. So the plan uses **two different signal paths for two different goals**:

| Goal | Frequency band | Capture path |
|------|---------------|--------------|
| **Proof-of-concept / sanity** (a slow vibration, a low hum) | < 15 Hz | 30 fps webcam + **phase-based** motion averaging |
| **Speech / music** (the real target) | 80 Hz – 3 kHz | **rolling-shutter row-sampling** and/or **laser speckle**, or phone slow-mo (240–960 fps) |

Everyone on the team must internalize this on Day 1, or someone will waste three days trying to get speech out of a 30 fps phase pipeline. It cannot work.

**The three capture methods, ranked by how likely they are to give you intelligible speech in two weeks:**

1. **Laser speckle + rolling shutter** *(primary — do this)*. A $5 laser makes nanometer motion visible as big speckle translation → huge SNR. Rolling shutter gives you the kHz sample rate. This is the Sheinin et al. (CVPR 2022) method and your best shot at real speech.
2. **Rolling shutter, direct** (no laser). Track a high-contrast edge row-by-row. Works for tones/melody reliably; speech is marginal.
3. **Phase-based on high-fps footage** (phone slow-mo, 240–960 fps). The canonical Davis pipeline; limited to ~120 Hz Nyquist at 240 fps, so good for rhythm/pitch, not full intelligibility.

---

## 1. Bill of materials

| Item | Purpose | ~Cost |
|------|---------|-------|
| Red laser pointer (650 nm) | Speckle amplification (primary path) | $5–8 |
| Retroreflective tape | Boosts speckle return off the object | $8 |
| Small tripod + phone/webcam clamp | **Rigidity is non-negotiable** — any camera shake buries the signal | $12–15 |
| Bluetooth/USB speaker (or use laptop speaker) | Plays the known test audio at the object | $0–15 |
| Objects: chip bag, foil sheet, mylar balloon, potted-plant leaf, water glass | The "microphones." Light + large + thin = best | $0 |
| Phone with slow-mo (240 fps+) | High-fps capture path | $0 (team-owned) |
| Fingertip pulse oximeter | *(not needed for this project)* | — |
| **Total** | | **~$30–45** |

**Software:** `python`, `numpy`, `scipy`, `opencv-python`, `sounddevice`, `soundfile`, `librosa`, `matplotlib`. For the phase-based path: `pyrtools` (Simoncelli steerable pyramid). Optional stretch: a tiny pretrained keyword-spotting model (`torch` + Google Speech Commands CNN, or `silero`).

**Reference code to start from, not reinvent:** `joeljose/Visual-Mic` (the one existing hobbyist port of the Davis pipeline) — https://github.com/joeljose/Visual-Mic

---

## 2. Roles (3–4 people)

| Role | Owns |
|------|------|
| **Optics/capture lead** | The rig: mounting, lighting, laser alignment, retroreflector placement, filming protocol, keeping capture *reproducible* (same distance/exposure/fps every take). |
| **DSP/pipeline lead** | Video → 1-D signal: speckle tracking, rolling-shutter row extraction, phase-based averaging. The core algorithm. |
| **Audio/eval lead** | 1-D signal → sound: resampling, band-pass, denoising, spectrograms, intelligibility metrics, the ASR/keyword stretch. |
| **Integration/poster lead** *(or shared in a 3-person team)* | Experiment matrix, figure generation, the before/after demo, poster + slides. |

Pair up during capture sessions (optics + DSP together so the DSP lead knows exactly how each clip was shot).

---

## Week 0 — Prep (do before the project week if the schedule allows)

- Install the stack; get `joeljose/Visual-Mic` running on **its bundled example video** and confirm you can reproduce *its* recovered audio. **verify:** you hear the reference clip's tune come out of a silent input video. This proves the toolchain before you shoot a single frame.
- Buy the BOM. Build the tripod rig. Pick a quiet room with strong, steady light (flicker-free — LED lab lights can strobe at 100/120 Hz and contaminate your spectrum; test for it).

---

## Week 1 — "Get a signal. Climb to a tone."

### Day 1 — Toolchain + rig + low-freq proof of concept
- Reproduce the reference (Week 0) if not already done.
- Build the rigid capture rig. Film a chip bag with a speaker playing a **loud 8–12 Hz** low rumble (or physically tap the surface rhythmically).
- Run the phase-based averaging pipeline (skeleton below) on 30 fps webcam footage.
- **verify:** the recovered 1-D signal's FFT peaks at the driven frequency (±1 Hz). This confirms your motion-extraction math end-to-end at a frequency the frame rate *can* capture.

### Day 2 — Rolling-shutter characterization
This is the day that unlocks the speech band. You must measure your camera's **inter-row readout time**.
- Film a known reference (a bright LED blinking at a known kHz-ish rate, or a fast-spinning marked fan). The rolling-shutter distortion pattern lets you solve for the row rate.
- **verify:** you can predict the effective sample rate = (rows read per frame) × (frames/s), and recover a **known pure tone** (speaker playing a 300–500 Hz sine at the object) whose FFT peak lands within a few Hz. **This is the guaranteed poster result — lock it in now.**

### Day 3 — Laser speckle rig (the primary path)
- Add the laser: aim it at the object (with retroreflective tape), film the speckle pattern, keep everything rigid.
- Track speckle translation with sub-pixel cross-correlation (`cv2.phaseCorrelate`, skeleton below) → 1-D signal.
- **verify:** recover the same 300–500 Hz tone as Day 2 but with **visibly higher SNR** (cleaner FFT peak, lower noise floor). Quantify the SNR gain — that comparison is a great poster figure.

### Day 4 — Climb to a melody
- Play a simple monophonic tune (scale, "hot cross buns") at the object; recover it via the best-performing path from Days 2–3.
- **verify:** a teammate who didn't know the tune can identify the notes/rhythm from the recovered audio.

### Day 5 — Consolidate + mid-project checkpoint
- Decide your primary path (almost certainly speckle+rolling-shutter) and freeze the capture protocol.
- Draft the **experiment matrix** (see §4).
- Checkpoint with a TA/instructor. **verify:** you have a working pipeline + a reproducible protocol + a plan for Week 2. If speech looks out of reach, this is where you commit to "tone/melody + rigorous characterization" as the headline — still an excellent project.

---

## Week 2 — "Climb to speech. Evaluate. Present."

### Days 6–7 — Speech band
- Speaker plays recorded speech (start with isolated digits or short words) at the object; recover via speckle+rolling-shutter.
- Audio lead: band-pass to the speech range, apply **spectral-subtraction denoising**, and compare the recovered spectrogram against the ground-truth spectrogram.
- **verify:** the recovered spectrogram is *correlated* with ground truth (formant structure / pitch track visibly line up), even if it's not yet intelligible. Report the correlation number.

### Day 8 — Intelligibility + the fresh angle
- **Human test:** team listening test — what fraction of spoken digits/words can teammates identify?
- **Stretch (the novel contribution):** feed the recovered audio to a small pretrained **keyword-spotting/ASR model** and report word-recovery accuracy. My research found *no one* has paired the visual mic with a downstream speech model — this is your differentiator.
- **verify:** a reported accuracy number (human and/or model), even if modest. Honest partial results are fine and expected.

### Day 9 — Characterization experiments + ethics (this is what makes it *research*)
Run the matrix from §4 and make every figure:
- Which **object** works best (chips vs. foil vs. balloon vs. leaf) — tie recovery quality to stiffness/mass/area.
- **Distance** falloff — recovery quality vs. object-to-camera distance.
- **Through-glass** test — record the object behind a window (the famous eavesdropping demo) and its built-in ethics discussion.
- **verify:** each experiment yields a plotted trend, not an anecdote.

### Day 10 — Poster, slides, rehearse
- Build the poster around the fallback-ladder story (tone → melody → speech) and the characterization plots.
- **The demo that wins the poster session:** a silent input video playing next to the recovered audio ("this video has no sound — listen to what the camera heard"). Pre-record it; don't rely on live capture at the session.
- Rehearse the 3-minute pitch. **verify:** a full dry run in front of another team.

---

## 3. Code skeletons

Compact, correct starting points for the DSP lead. Not turnkey — you'll tune ROIs, thresholds, and calibration.

### (a) Speckle / motion tracking via sub-pixel cross-correlation — the primary path
```python
import cv2, numpy as np, soundfile as sf

cap = cv2.VideoCapture("speckle_take.mp4")
fps = cap.get(cv2.CAP_PROP_FPS)

ok, f0 = cap.read()
ref = cv2.cvtColor(f0, cv2.COLOR_BGR2GRAY).astype(np.float32)
# ROI = the region where the laser speckle lands
y0, y1, x0, x1 = 200, 400, 300, 500
ref_roi = ref[y0:y1, x0:x1]
win = cv2.createHanningWindow((x1 - x0, y1 - y0), cv2.CV_32F)

sig = []
while True:
    ok, fr = cap.read()
    if not ok: break
    g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY).astype(np.float32)[y0:y1, x0:x1]
    (dx, dy), _ = cv2.phaseCorrelate(ref_roi * win, g * win)  # sub-pixel shift
    sig.append(dx)          # speckle x-translation ∝ surface vibration
sig = np.array(sig)
sig -= sig.mean()
sf.write("recovered_framerate.wav", sig / np.abs(sig).max(), int(fps))
```
> This runs at the **frame rate** — good for the tone/low-freq sanity check. For the speech band you apply the same `phaseCorrelate` idea to **row-blocks within each frame** (see (c)) to exploit rolling shutter, or run it on 240 fps phone footage.

### (b) Phase-based motion signal (Davis pipeline core) — for the low-freq proof
```python
import pyrtools as pt, numpy as np

# frames: list of grayscale float arrays (one video)
ref = frames[0]
pyr_ref = pt.pyramids.SteerablePyramidFreq(ref, height=4, order=3, is_complex=True)

sig = []
for fr in frames:
    pyr = pt.pyramids.SteerablePyramidFreq(fr, height=4, order=3, is_complex=True)
    num = den = 0.0
    for band in pyr.pyr_coeffs:                      # each scale/orientation
        if band == 'residual_highpass' or band == 'residual_lowpass':
            continue
        c, c0 = pyr.pyr_coeffs[band], pyr_ref.pyr_coeffs[band]
        dphase = np.angle(c) - np.angle(c0)          # local phase shift ∝ motion
        dphase = np.mod(dphase + np.pi, 2*np.pi) - np.pi
        amp2 = np.abs(c)**2                          # weight by contrast
        num += np.sum(amp2 * dphase); den += np.sum(amp2)
    sig.append(num / den)                            # amplitude-weighted mean
sig = np.array(sig)                                  # 1-D signal at frame rate
```

### (c) Rolling-shutter row extraction — the kHz sampler for tones/speech
```python
import cv2, numpy as np
# Track a bright vertical edge's horizontal position PER ROW.
# Each row is a later time sample => effective rate = rows_per_frame * fps.
cap = cv2.VideoCapture("rolling_shutter_take.mp4")
samples = []
while True:
    ok, fr = cap.read()
    if not ok: break
    g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY).astype(np.float32)
    # sub-pixel edge/centroid column for each row -> one sample per row
    col = (g * np.arange(g.shape[1])).sum(1) / (g.sum(1) + 1e-6)
    samples.append(col)                              # shape (rows,)
sig = np.concatenate(samples)   # NOTE: vertical-blanking gaps between frames
                                # introduce mild aliasing — model/interpolate them.
```

---

## 4. Experiment matrix (Day 9)

| Variable | Levels | Metric |
|----------|--------|--------|
| Object | chip bag, foil, balloon, leaf, water glass | recovered-tone SNR |
| Capture path | phase-based / rolling-shutter / speckle | SNR + intelligibility |
| Distance | 0.5 / 1 / 2 / 3 m | SNR falloff curve |
| Barrier | none / window glass | intelligibility drop |
| Content | tone → melody → digits → sentence | recovery accuracy |

Each row is a plot. Together they *are* the poster.

---

## 5. Risk register

| Risk | Likelihood | Mitigation |
|------|-----------|------------|
| Camera shake buries the signal | High | Rigid tripod; never handhold; heavy base; remote/delayed shutter |
| Light flicker contaminates spectrum | Medium | Test lights for 100/120 Hz strobe; prefer daylight/DC-driven LED; notch-filter known line frequencies |
| Rolling-shutter timing miscalibrated | Medium | Day-2 calibration against a known reference **before** trusting any speech result |
| Speech never becomes intelligible in time | Medium | **Fallback ladder** — tone + melody + characterization is already a full project (locked by Day 4) |
| Speckle path too noisy | Low–Med | Retroreflective tape; darken room so speckle dominates; larger ROI for more averaging |
| Scope creep (chasing full ASR) | Medium | Keyword-spotting on a tiny vocabulary is the stretch, not full transcription |

---

## 6. Success criteria (the gate for "done")

- **Minimum (must hit — locked by end of Week 1):** reproducibly recover a known **tone** from a filmed object, with a spectrogram proving it, plus the rolling-shutter calibration that makes it rigorous.
- **Target:** recover a **melody** and a **speech-band signal** whose spectrogram correlates with ground truth; at least one characterization curve (distance or object).
- **Stretch:** **intelligible words** and/or a reported **keyword-model recovery accuracy** — the novel, unreplicated contribution.

---

*Primary references: Davis et al., "The Visual Microphone," SIGGRAPH 2014 (https://people.csail.mit.edu/mrub/VisualMic/) · Sheinin et al., "Dual-Shutter Optical Vibration Sensing," CVPR 2022 · reference implementation `joeljose/Visual-Mic`.*
