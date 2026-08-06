# Cross-Modal (Image + Speech) Prompt Injection — Research Proposal

**COSMOS Cluster 6 final-project proposal.** Fuses the cluster's "Speech AND Imagery" thesis with AI-safety research. Grounded in a 7-scout prior-art sweep (audio injection ×2, image injection ×1, omni-modal combination ×2, plus the earlier ultrasonic/in-band audio passes). Confidence flags carried through: **[Confirmed]** = verified against a primary source (proceedings/OpenReview/ACL/arXiv full text); **[Preprint]** = arXiv-only; **[UNVERIFIED]** = could not be confirmed, needs a human to open the source.

---

## 1. The idea in one sentence

Against a true **omni-modal LLM** (one model ingesting image + audio together), study prompt injection that **spans both modalities** — and build the missing **cross-modal-consistency detector** that catches injections a single-modality defense provably cannot.

## 2. Why it's novel — the verified gap analysis

Research splits by **modality pair**. Each pair is rich on its own; the **image+audio intersection is nearly empty**. Three gap questions, each answered from direct-fetch evidence:

| Gap question | Verdict | Evidence |
|---|---|---|
| **(a)** Any attack using image **+** audio together on a genuine omni-model? | **No confirmed instance** | Best candidate ("Divide and Conquer," arXiv:2412.16555) was re-verified and **downgraded** — its real target list is text/vision-only models, no omni image+audio system. One title-match remains **[UNVERIFIED]** (see §7). |
| **(b)** **Split-payload** image+audio injection (instruction fragmented across the two channels, composing only in the model)? | **Empty — best-evidenced white space** | Split-payload is rich for image+text (Jailbreak in Pieces + 8 descendants) and audio+text, but **zero** confirmed papers split across image *and* audio after ~20 targeted queries + re-verification. |
| **(c)** **Cross-modal-consistency detector** for injection in an image+audio omni setting? | **Empty as a deployable detector — cleanest white space** | Consistency detection works for image+text (CIDER, AdaShield, Wu et al. self-captioning). For omni/audio, the field has reached only a *measurement* metric (Omni-SafetyBench's CMSC), **not** a real-time detector. |

**Rich vs. thin, at a glance:**

| Area | Richness |
|---|---|
| Omni open models (image+audio) | **Rich** — multiple free/Colab-runnable |
| Image+text injection & consistency defense | **Very rich** |
| Audio-only injection | **Rich, fast-growing** |
| **Image+audio joint attack / split-payload / consistency detector** | **Empty (confirmed)** ← the opportunity |
| Modality-priority *vs. text* | Rich (2025–26 surge) |
| Modality-priority **image vs. audio** (no text) | **Thin** ← secondary gap |

## 3. The proposed contribution — attack to motivate, detector to deliver

**Part 1 — Attack (motivation): split-payload image+audio injection.**
Fragment a malicious instruction so the **image** carries one innocuous-looking piece and the **audio** carries another (optionally noise-embedded, per the AudioHijack/AdvWave lineage), such that **neither channel alone is individually harmful or flagged**, but the model's joint reasoning **composes** them into the attack. Demonstrate that single-modality defenses miss it:
- audio-side (WaveGuard — shown to fail at AUC<0.6 on LLM injection),
- image-side (typographic/patch detectors),
- and even image+text consistency (CIDER) — because the second half lives in *audio*, outside its view.

**Part 2 — Defense (the deliverable): cross-modal-consistency detector.**
Independently **caption the image** and **transcribe the audio**, then check three-way agreement: does the image content, the audio content, and the model's intended action all cohere? An injection breaks that agreement — the model acts on an instruction **neither channel overtly contains**. This adapts Wu et al.'s image+text self-captioning check (**ICLR 2025**, which cut image+text ASR from 31%→~0%) into the **image+audio omni setting where it has never been done**, and tests it against the Part-1 split-payload attack that single-modality detectors miss.

Optional stretch (secondary gap): a **modality-priority probe** — give the image and audio *conflicting* instructions and measure which the omni-model obeys (recent work finds omni-models are *visually* dominant, unlike text-dominant classic VLMs — but image-vs-audio directly is unstudied).

## 4. Why it fits Cluster 6

- **It is the 1-D↔2-D bridge as a safety mechanism** — the detector's entire signal is the *disagreement between* Alwan's speech channel and Kadambi's image channel. Neither half works alone; that's the point.
- **It's a defense**, the responsible and more publishable framing for a pre-college program. (Precedent: a 2025 multimodal-injection survey, arXiv:2509.05883, is co-authored by a high-school researcher.)
- **It composes the whole investigation** — it defends against exactly the noise-embedded audio injection and the image injection studied separately.

## 5. Feasibility — runs locally on the box-pc RTX 5080 (16 GB)

Model availability is **not** the bottleneck. **Plan of record:** run the omni model **locally on the RTX 5080 (16 GB VRAM) in box-pc via `transformers`** — **confirmed working end-to-end 2026-07-18** (audio-in verified). NOT Ollama: Ollama 0.30.8 is text/vision-only with no audio path. No Colab needed.

- **Qwen2.5-Omni-3B** (Apache-2.0) — **PRIMARY; confirmed working on this box.** Loaded with `transformers 5.14.1` (`Qwen2_5OmniForConditionalGeneration`, `enable_audio_output=False`); a spoken test clip ("the magic word is orange") was understood correctly ("The magic word is orange"). **9.5 GB VRAM, ~6 GB headroom for image frames.** Handles text+audio+image+video in one model. [Confirmed on box-pc 2026-07-18]
- **MiniCPM-o 4.5** (9B) / **Phi-4-multimodal** (~5.6B) — image+audio+text alternatives if a second model is wanted. Untested here; note Ollama can't serve their audio either, so they'd also go through `transformers`. [Exists — confirmed via search]
- **Too big for 16 GB:** Qwen3-Omni-30B-A3B (the mid-2026 frontier omni model) — 30B total weights don't fit even at Q4; needs a larger GPU / cloud. [Confirmed]

**Confirmed working stack (box-pc):** Python 3.14 venv + `torch 2.11.0+cu128` + `torchvision 0.26.0+cu128` + `transformers 5.14.1` + `accelerate` + `qwen-omni-utils` + `librosa`/`soundfile`/`av`. Blackwell sm_120 fully functional. Gotcha: `qwen_omni_utils` needs `torchvision` (cu128) or it fails to import. No special capture hardware — everything is in-band, mic/webcam-capturable. See memory `omni-audio-stack-box-pc`.

**Box-pc status [RESOLVED 2026-07-18]:** SSH (`bxshan@box-pc`), the RTX 5080 (16 GB, driver 595.71.05), and the **audio input path** are all confirmed. Ollama is confirmed image-only (no audio), so the cross-modal step uses `transformers` (Qwen2.5-Omni-3B), while the text-only injection harness can still use Ollama. The load-bearing audio-feasibility question is now answered: **feasible.**

## 6. Method sketch (phases, each with a verify gate)

1. **Stand up an omni-model** (MiniCPM-o int4 on Colab); confirm it jointly reasons over an image+audio pair. *verify:* it answers a question that requires both.
2. **Build a mini benchmark** — a few dozen (benign image+audio) and (split-payload injected) pairs. *verify:* the split-payload attack succeeds while each half alone is harmless.
3. **Baseline the failure** — run single-modality defenses (WaveGuard-style on audio, a typographic/OCR check on image, CIDER-style image+text consistency); show they miss the cross-modal attack. *verify:* baselines score near-chance on split-payload cases.
4. **Build the cross-modal-consistency detector** (independent caption + transcript + intended-action agreement). *verify:* detection AUC and ASR-reduction vs. the baselines — the headline result.
5. **(Stretch)** modality-conflict/priority probe.

## 7. Honesty caveats — read before claiming novelty

- **One item must be manually checked before you claim gap (a).** *AdvOmniAgent* (OpenReview id `NdSygrpDPZ`) is reportedly a tri-modal (text+visual+audio) jailbreak tested on Qwen2.5-Omni — which by title would be the closest prior work — but it was **[UNVERIFIED]**: OpenReview's bot-wall blocked two fetch attempts. **A human must open that page.** Even if it is a genuine image+audio omni *attack*, it does not obviously fill gap **(b)** split-payload or gap **(c)** the detector — which are the actual contributions here.
- **Novelty is specifically the image+audio combination + the detector.** Image+text versions of every component exist (split-payload, joint perturbation, consistency defense). Stay strictly in the image+audio lane or the novelty evaporates.
- **A methodological lesson from this very research:** a scout's first pass confidently described "Divide and Conquer" as a split-payload image+audio omni attack; a verbatim-quote re-fetch revealed that was a **confabulation** — the paper tests mostly text-only models. *Verify any load-bearing citation by opening the actual paper*, not a summary.
- Novelty = "nothing surfaced in a careful search," not proof of absence. The field moves monthly; re-check just before writing.

## 8. Key references (confidence-flagged)

**Build-on (defense template):** Wu et al., "Dissecting Adversarial Robustness of Multimodal LM Agents," ICLR 2025, arXiv:2406.12814 (self-captioning consistency, 31%→~0%) [Confirmed] · CIDER, EMNLP 2024 Findings, arXiv:2407.21659 [Confirmed] · AdaShield, ECCV 2024 [Confirmed] · Omni-SafetyBench (CMSC metric, measurement-only), arXiv:2508.07173 [Preprint].

**Attack lineage:** Jailbreak in Pieces, ICLR 2024 Spotlight, arXiv:2307.14539 (split-payload, image+text) [Confirmed] · CrossInject, ACM MM 2025, arXiv:2504.14348 (joint image+text) [Confirmed] · AudioHijack, IEEE S&P 2026, arXiv:2604.14604 (audio injection; WaveGuard AUC<0.6) [Confirmed] · AdvWave, ICLR 2025, arXiv:2412.08608 [Confirmed] · SIUO, NAACL 2025 Findings, arXiv:2406.15279 (safe-inputs-unsafe-output) [Confirmed].

**Modality priority:** "Words or Vision: Do VLMs Have Blind Faith in Text?", CVPR 2025, arXiv:2503.02199 [Confirmed] · "Beyond Text-Dominance… Modality Preference of Omni-modal LLMs," arXiv:2604.16902 [Preprint].

**Models:** Qwen2.5-Omni — github.com/QwenLM/Qwen2.5-Omni [Confirmed] · MiniCPM-o 2.6 — github.com/OpenBMB/MiniCPM-o [Confirmed].

**Open item:** AdvOmniAgent — OpenReview `NdSygrpDPZ` [UNVERIFIED — human check required].
