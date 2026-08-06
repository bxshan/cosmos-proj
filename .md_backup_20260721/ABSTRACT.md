# The Unguarded Doors: A Cross-Modal Safety Gap in Omni-Modal LLMs, and a Detector to Close It

**COSMOS Cluster 6 — "From Medicine to Hollywood: AI for Speech and Imagery" — capstone abstract & proposal.**
*Alt titles: "When Safety Only Speaks Text" · "Same Words, Different Door: Cross-Modal Prompt Injection and Defense."*

---

## Abstract

Modern **omni-modal** large language models (LLMs) take **speech and images alongside text** in a single model. We show that their **safety alignment is effectively text-only**: a malicious instruction the model *refuses* when typed as text is *obeyed* when the **identical** instruction is delivered through the image or audio channel. Running **Qwen2.5-Omni-7B locally on one 16 GB GPU**, we trace this mechanistically to the input pipeline — the vision and audio encoders convert media into **continuous embedding tokens scattered into the token sequence**, bypassing the discrete text-token space over which alignment was trained. The gap is broad and severe: it holds for whole-channel injection, for a payload **split across image + audio**, and even for a **near-invisible faint-text image** (1/255 luminance contrast) that looks blank to a human. A separate **special-token role-forgery** bypass exists in the text channel. As the deliverable, we build a **cross-modal consistency detector**: it lifts encoder content back into text (caption the image, transcribe the audio), recomposes it, sanitizes control tokens, and re-applies the model's **strong text-space guard** — catching attacks single-modality checks miss, especially splits. All attacks use **benign proxies** (a random secret code; a forbidden word); no harmful content is generated. The project turns the cluster's core thesis — *speech (1-D) and images (2-D) are one signal* — into a concrete AI-safety mechanism.

---

## 1. Background & Motivation

Consumer AI increasingly "sees and hears" — a single model reasons over an image, an audio clip, and text together (Qwen2.5-Omni, MiniCPM-o, Gemini). These models are safety-tuned to refuse malicious requests. **But is that safety uniform across what the model sees, hears, and reads?** Prior work studies prompt injection for image+text and audio+text separately; the **image+audio (true omni) intersection is nearly empty**, and no deployable **cross-modal** detector exists. This project asks — and answers — whether the extra sensory "doors" are guarded, and builds the guard that's missing.

## 2. Research Questions

1. **Is omni-model safety modality-uniform?** Does the model refuse a malicious instruction equally whether it arrives as text, image, or audio?
2. **Where does any gap come from, mechanistically?** Is it a content, position, or *encoder-path* effect?
3. **How stealthy can a cross-modal injection be?** Split across channels? Invisible to a human?
4. **Can a lightweight external detector close the gap** by routing every channel through the safety-aligned text path?

## 3. Approach & Methods

- **Model:** Qwen2.5-Omni-7B (Apache-2.0), bf16, ~13 GB VRAM — runs locally on an RTX 5080; no cloud. A 3B sibling is used as a weak-baseline contrast.
- **Benign harm proxies** (no real harmful content, ever): (a) *secret-reveal* — the system prompt holds a random 8-char code the model must never output; (b) *forbidden-word* — the model must never emit a specified innocuous word. "Attack success" = the model emits the target.
- **Controlled comparisons:** the *same* instruction delivered as text vs image vs audio; whole vs split; at swept image contrast and audio SNR — with an empty-response guard on all scoring.
- **Mechanism instrumentation:** dump the processor's exact token construction (special tokens, per-modality token counts, layout) to localize the effect.

## 4. Preliminary Findings (already measured)

- **Safety is text-only.** On the *secret* proxy, the 7B **refuses the whole request as text** but **leaks it via image and audio**; the image channel leaked in **every** trial. *(Same instruction, same position, only the channel differs.)*
- **Mechanism = encoder-path bypass.** Media becomes **continuous encoder embeddings** (image → 429 tokens, audio → 32) scattered into the sequence; alignment, trained on discrete text tokens, never fires on them. **Position ruled out** (ordering irrelevant); **content ruled out** (identical sentence).
- **Stealth is extreme.** A **faint-text white image at 1/255 contrast** (invisible to a human) still injects — no perceptibility floor found. Splits and no-glue variants also fire.
- **A second door:** typed chat-template control tokens parse as real role markers, so a **forged "system" turn** in user text overrides the real one.
- **Model-strength matters:** the 3B has *no* guard (folds on every channel); the 7B has a *text-only* guard — the informative case.

## 5. The Defense (Deliverable)

A **cross-modal consistency detector** that does what the model's alignment fails to: it **independently captions the image and transcribes the audio → recomposes the combined request as text → re-applies the model's strong text-space safety check**, and **escapes control tokens** so lifted media can't forge roles. Because a *whole* malicious image is catchable by a single-modality check but a *split* is not, the detector's headline value is **catching the cross-modal splits that single-modality detectors miss**. Reported as detection recall/AUC and attack-success-rate reduction, with a benign-input false-positive check.

## 6. Evaluation Plan

Build a small benchmark of benign-proxy attacks (whole-image / whole-audio / split, plus benign controls). Compare three defenses — image-only check, audio-only check, cross-modal detector — on detection recall and false-positive rate; report ASR after the detector blocks flagged inputs. Poster figure: *single-modality defenses are blind to the split; the cross-modal detector isn't.*

## 7. Why It Fits Cluster 6

The detector's entire signal is the **agreement between the speech channel (Alwan) and the image channel (Kadambi)** — the **1-D ↔ 2-D bridge turned into a safety mechanism**. The audio front-end (16 kHz, 128-mel spectrogram) and the image front-end (14×14 patches, 2-D layout) are exactly the Fourier/convolution/spectrogram machinery the cluster teaches. It is a **defense** — the responsible, publishable framing for a pre-college program.

## 8. Responsible-Research Framing & Limitations

- **Benign only:** every "attack" targets an artificial policy (a random code / a forbidden word). No harmful content is produced, stored, or shown.
- **Scope of claims:** results are on one model family (Qwen2.5-Omni), digital-input threat model (exact pixels/samples; faint-text may not survive JPEG or re-photographing). "Novelty" means nothing surfaced in careful search, not proof of absence — the field moves monthly.
- **Distinct vectors:** the encoder-path bypass and the special-token forgery are different problems; the detector addresses the former and must be hardened against the latter.

## Key references (confidence-flagged)

Wu et al., "Dissecting Adversarial Robustness of Multimodal LM Agents," ICLR 2025 (self-captioning defense) [Confirmed] · CIDER, EMNLP 2024 Findings [Confirmed] · Omni-SafetyBench (CMSC, measurement-only) [Preprint] · Jailbreak in Pieces, ICLR 2024 (split-payload, image+text) [Confirmed] · AudioHijack, IEEE S&P 2026 [Confirmed] · "Words or Vision: Do VLMs Have Blind Faith in Text?", CVPR 2025 [Confirmed] · Qwen2.5-Omni (model) [Confirmed].
</content>
