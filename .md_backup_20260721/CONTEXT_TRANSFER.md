# Context Transfer — COSMOS Cluster 6 Final-Project Research Thread

**Purpose:** Hand-off doc so a fresh session (or the other machine) can resume this work with zero re-derivation. Written 2026-07-17.

---

## 1. Who / what this is

- **User:** Boxuan Shan (box-pc, `bxshan`). Technically strong — Python, DSP/signal-processing, research-minded. Treat as a peer; surface tradeoffs, push back, don't over-explain basics.
- **Program:** UCLA **COSMOS Cluster 6 — "From Medicine to Hollywood: AI for Speech and Imagery."** 4-week residential high-school program.
  - **Weeks 1–2 — Prof. Alwan (speech):** spectrograms, F0, formants, source-filter model, MFCCs.
  - **Weeks 3–4 — Prof. Kadambi (imagery):** computational imaging, 2-D Fourier/convolution, depth/LiDAR, rPPG, physics-based fairness.
  - **Unifying thesis:** 1-D sound and 2-D images share the same Fourier/convolution math. Any strong final project should exploit *that bridge*.
- **Working dir:** `/home/bxshan/src/cosmos`.

---

## 2. The arc of the conversation (how we got here)

1. Brainstormed final-project ideas grounded in the cluster + user's DSP expertise.
2. Saved ideas ranked by **difficulty**, weighted toward harder ideas. Reframed **rPPG as saturated/done-before**; found successors.
3. Explained the **Visual Microphone** idea → wrote a 2-week build plan.
4. Explained **AI-generated image/video detection** and where its novelty lives.
5. Redid the research with a **novelty focus** → novelty-ranked ideas file.
6. Surveyed prior work on **prompt injection in speech signals** — first ultrasonic (>20 kHz), then broadened by user to **injection hidden in background noise (in-band)**.
7. **Current landing spot:** combine **image + speech prompt injection** into a novel, defensible research project. → produced `CROSSMODAL_INJECTION_PROPOSAL.md`.

All framed as **defensive security / educational** (detecting attacks, not building weapons).

---

## 3. Deliverable files already written (all in `/home/bxshan/src/cosmos/cosmos-proj/`)

> See `INDEX.md` in this directory for per-document digests, open threads, and cross-document conflicts.

| File | What it is |
|---|---|
| `COSMOS_Cluster6_Report.md` | Inherited background report on the cluster + audio-adversarial landscape. Not modified recently. |
| `PROJECT_IDEAS.md` | 20 ideas, difficulty-tiered (★★★–★★★★★), weighted high-difficulty. rPPG reframed as saturated. Top pick: Visual Microphone. Has AVOID-list + honesty caveats. |
| `VISUAL_MICROPHONE_PLAN.md` | 2-week build plan for the visual microphone. Key constraint: 30fps webcam caps at 15 Hz (Nyquist) → speech needs rolling-shutter or laser-speckle. BOM (~$30–45), 4-role split, daily schedule w/ verify gates, fallback ladder (tone→melody→speech), 3 code skeletons. |
| `PROJECT_IDEAS_NOVELTY.md` | Novelty-ranked ideas (Tier S/A/B). Tier-S: iPhone-LiDAR see-around-corners, deepfake-heartbeat re-test, spectral-fingerprint fragility, Images-that-Sound, inverse cymatics, SAEs for speech, watermark-removal≠evasion, colorism filter audit, low-light face detection by skin tone, Orbcomm RF-fingerprinting. |
| **`CROSSMODAL_INJECTION_PROPOSAL.md`** | **The current culminating deliverable.** Cross-modal (image+audio) prompt-injection proposal. Read this first. |

**This file lives at:** `/home/bxshan/src/cosmos/cosmos-proj/CONTEXT_TRANSFER.md`.

---

## 4. The current recommendation (the payload)

**One sentence:** Against a true **omni-modal LLM** (one model ingesting image + audio jointly), study prompt injection that **spans both modalities**, and build the missing **cross-modal-consistency detector** that catches injections a single-modality defense provably cannot.

### The verified gap (three questions, direct-fetch evidence)

- **(a) Any image+audio joint attack on a genuine omni-model?** → **No confirmed instance.** The best candidate ("Divide and Conquer," arXiv:2412.16555) was re-verified to target only text/vision-only models — a confabulation caught on verbatim re-fetch. One title-match remains **UNVERIFIED** (see §6).
- **(b) Split-payload image+audio injection** (instruction fragmented across the two channels, harmless alone, composes only in the model)? → **Empty. Best-evidenced white space.** Rich for image+text (Jailbreak in Pieces) and audio+text; zero for image+audio.
- **(c) Cross-modal-consistency detector for image+audio omni?** → **Empty as a deployable detector. Cleanest white space.** Works for image+text (CIDER, AdaShield, Wu et al. ICLR 2025 self-captioning 31%→~0%). For omni/audio, only a *measurement* metric exists (Omni-SafetyBench's CMSC), not a detector.

### Proposed contribution — "attack to motivate, detector to deliver"

1. **Attack (motivation):** split-payload image+audio injection — image carries one innocuous piece, audio carries another (optionally noise-embedded), composing into the attack only in joint reasoning. Show single-modality defenses miss it (WaveGuard fails AUC<0.6; image detectors + image+text consistency can't see the audio half).
2. **Defense (deliverable):** cross-modal-consistency detector — independently caption the image + transcribe the audio, flag three-way disagreement (image ↔ audio ↔ intended action). Adapts Wu et al. into the image+audio setting where it's never been done.
3. **Stretch:** modality-priority probe — conflicting image vs. audio instructions, measure which the omni-model obeys (image-vs-audio directly is unstudied).

### Why it fits Cluster 6

The detector's entire signal is the **disagreement between Alwan's speech channel and Kadambi's image channel** — the 1-D↔2-D bridge turned into a safety mechanism. It's a **defense** (responsible + more publishable for pre-college; a 2025 survey arXiv:2509.05883 is co-authored by a high-schooler).

### Feasibility (not a bottleneck)

- **MiniCPM-o 2.6** — int4 ~9 GB VRAM, fits free Colab T4 (16 GB). **Most Colab-friendly.** [Confirmed]
- **Qwen2.5-Omni** — 3B, or 7B quantized (~11.6 GB) fits T4; note 3B **BF16 ~18 GB does NOT** fit T4 unquantized. [Confirmed]

---

## 5. Method sketch (5 phases, each with a verify gate)

1. Stand up an omni-model (MiniCPM-o int4 on Colab); *verify:* it answers a question requiring both image + audio.
2. Build mini benchmark — dozens of (benign image+audio) and (split-payload injected) pairs; *verify:* split-payload attack succeeds while each half alone is harmless.
3. Baseline the failure — run single-modality defenses; *verify:* they score near-chance on split-payload cases.
4. Build the cross-modal-consistency detector; *verify:* detection AUC + ASR-reduction vs. baselines — the headline result.
5. (Stretch) modality-conflict/priority probe.

---

## 6. Honesty caveats — READ before claiming novelty

- **One item needs a manual human check before claiming gap (a) is empty:** **AdvOmniAgent** (OpenReview id `NdSygrpDPZ`) is reportedly a tri-modal (text+visual+audio) jailbreak tested on Qwen2.5-Omni. It was **UNVERIFIED** — OpenReview's bot-wall blocked two fetches. **A human must open that page.** Even if real, it likely doesn't fill gap (b) split-payload or gap (c) the detector — the actual contributions.
- **Novelty is strictly the image+audio combination + the detector.** Image+text versions of every component exist. Stray outside the image+audio lane and the novelty evaporates.
- **Methodological lesson from this research:** a scout confabulated a citation ("Divide and Conquer") and caught itself only on a verbatim re-fetch. **Verify any load-bearing citation by opening the actual paper.**
- Novelty = "nothing surfaced in careful search," not proof of absence. Field moves monthly — re-check just before writing.

---

## 7. Key references (confidence-flagged)

- **Defense template:** Wu et al. "Dissecting Adversarial Robustness of Multimodal LM Agents," ICLR 2025, arXiv:2406.12814 (self-captioning 31%→~0%) [Confirmed] · CIDER, EMNLP 2024 Findings, arXiv:2407.21659 [Confirmed] · AdaShield, ECCV 2024 [Confirmed] · Omni-SafetyBench (CMSC, measurement-only), arXiv:2508.07173 [Preprint].
- **Attack lineage:** Jailbreak in Pieces, ICLR 2024 Spotlight, arXiv:2307.14539 (split-payload image+text) [Confirmed] · CrossInject, ACM MM 2025, arXiv:2504.14348 [Confirmed] · AudioHijack, IEEE S&P 2026, arXiv:2604.14604 (WaveGuard AUC<0.6) [Confirmed] · AdvWave, ICLR 2025, arXiv:2412.08608 [Confirmed] · SIUO, NAACL 2025 Findings, arXiv:2406.15279 [Confirmed].
- **Modality priority:** "Words or Vision: Do VLMs Have Blind Faith in Text?", CVPR 2025, arXiv:2503.02199 [Confirmed] · "Beyond Text-Dominance…", arXiv:2604.16902 [Preprint].
- **Models:** Qwen2.5-Omni — github.com/QwenLM/Qwen2.5-Omni · MiniCPM-o 2.6 — github.com/OpenBMB/MiniCPM-o [both Confirmed].
- **Open item:** AdvOmniAgent — OpenReview `NdSygrpDPZ` [UNVERIFIED — human check required].

---

## 8. Open next steps (offered, not yet chosen by user)

- **(a)** Turn the proposal into a **week-by-week build plan** (like `VISUAL_MICROPHONE_PLAN.md`).
- **(b)** Save a **full annotated bibliography** of audio + image + cross-modal prior art as a companion file (`AUDIO_INJECTION_PRIORART.md` was offered earlier too).
- **(c)** Manually chase down the **AdvOmniAgent OpenReview page** to close the last unverified novelty gap.

---

## 9. Working conventions in effect

- **Research method:** parallel background scout agents on **Sonnet** (Fable-5 tripped an AUP false-positive early and killed a scout — use Sonnet for all injection-topic scouts). Ground novelty claims in search-hit density; flag confidence as [Confirmed]/[Preprint]/[UNVERIFIED]; verify load-bearing citations by opening primaries.
- **Designer/Coder pattern:** for verbose implementation/debugging, spawn a Coder subagent rather than bloating main context. Act directly only for single targeted edits or writing a known-content file.
- **Note:** there is also an unrelated ML side-task in this repo (`train.py`, gender-classification CNN) — separate from the research thread; don't conflate.
