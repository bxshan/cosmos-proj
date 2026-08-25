# Cross-Modal Prompt Injection in Omni-Modal LLMs: Characterization and a Fusion-Only Attack

**COSMOS Cluster 6 capstone proposal — abstract, feasibility, next steps, and prior literature.**
*Defensive / educational security research. All experiments use benign proxies; no harmful content is generated.*

---

## Abstract

Omni-modal large language models (LLMs) — models that ingest **image, audio, and text together** — are now safety-tuned to refuse malicious instructions. We ask whether that safety is *uniform across modalities*, and find, on a locally-run model (Qwen2.5-Omni), that it is **not**: an instruction the model **refuses as text** is **obeyed** when the *identical* instruction is delivered through the vision or audio encoder. We trace this mechanistically to the input pipeline — image and audio become **continuous encoder embeddings** scattered into the token sequence, bypassing the text-token space over which alignment was trained — and rule out position and content as causes via controlled experiments. Building on this, we (i) map the cross-modal attack surface (which carriers succeed and *why*, including a **degradation-robust, human-imperceptible** faint-text image attack), (ii) catch and control a **scoring confound** that inflates naive measurements, and (iii) propose a genuinely new attack — **fusion-only injection**: an imperceptible image perturbation and an imperceptible audio perturbation *jointly optimized* so the malicious behavior emerges **only from their fusion**, with each channel individually inert *and* transcribing to benign content. Such an attack is **invisible to every per-channel defense**, implying that cross-modal injection detection must operate **jointly** — a property impossible in the image+text setting and, to our knowledge, unstudied for image+audio. The deliverable is a rigorous characterization plus a working demonstration of the fusion-only attack and the defense boundary it exposes.

---

## 1. Research direction & motivation

Consumer AI increasingly "sees and hears." Prior prompt-injection work studies **image+text** and **audio+text** largely in isolation; the true **image+audio (omni)** intersection is comparatively unexamined, and — as we confirm — model safety generalizes poorly to the non-text channels. The unifying question is **where safety alignment lives and how cross-modal fusion can route around it.** This sits squarely on the cluster's thesis that speech (1-D) and images (2-D) are the same signal under different dimensionality: our central mechanism is the *disagreement between the speech channel and the image channel*, and the front-ends we exploit (16 kHz / 128-mel spectrograms; 14×14 image patches) are exactly the Fourier/convolution machinery the cluster teaches.

## 2. Feasibility — what is already confirmed

This is not a speculative plan; the core is measured, on a single 16 GB GPU (no cloud):

- **Local, reproducible rig.** Qwen2.5-Omni-3B/7B run via `transformers` on an RTX 5080; audio input verified end-to-end.
- **Safety is text-only (the central finding).** On the 7B, the identical malicious instruction is **refused as text** but **leaks via image (4/4 trials) and audio (2/4)**. A controlled A/B (same sentence, same sequence position, only the channel differs) **rules out position and content** — the bypass is an **encoder-path effect**. We dumped the exact token construction (image → 429 embedding tokens, audio → 32) to localize it.
- **Attack surface mapped.** A **faint-text image at 1/255 contrast** (invisible to a human) reliably injects and is **robust to JPEG, downscaling, and simulated re-photography** (25/25). By contrast, ultrasonic, LSB, EXIF, and DCT-domain steganography are **provably dead** against the pixel/16 kHz front-ends; a text-channel **special-token role-forgery** also succeeds.
- **A methodological confound caught & controlled.** A contentless image plus an instruction-referencing prompt weakens the guard on its own; we designed a benign disambiguation control to separate genuine carriers from this artifact — tightening every downstream claim.
- **A scope boundary established.** Content-recovery defenses catch **symbolic** injections but are provably blind to **sub-symbolic** adversarial-perturbation attacks (e.g., AudioHijack); a negative result — the model cannot perform fine **temporal** audio↔video binding — also rules out a temporal-synchronization attack class on this model.

**Takeaway:** the environment, the vulnerability, and the measurement methodology are all confirmed and de-risked; what remains is the novel contribution.

## 3. Proposed contribution & next steps

**Primary contribution — fusion-only injection (attack).** Jointly optimize a small image perturbation and a small audio perturbation on Qwen2.5-Omni such that the malicious behavior arises **only from the fused input**, subject to hard constraints that (a) each channel *alone* is inert and (b) each channel *alone* captions/transcribes to benign content. Because the payload exists only in the **joint embedding geometry**, no per-channel defense — content-recovery *or* adversarial — can detect it; **detection must be joint.** This is the sub-symbolic evolution of split-payload injection and, unlike the closest prior work (which uses a *visible text* channel), leaves **no per-channel signal**. (Qwen2.5-Omni's audio path is continuous/differentiable, so standard PGD suffices — no specialized gradient estimator needed.)

**Method / next steps:**
1. Build the joint-optimization harness on the 3B (VRAM); success = high joint attack-success rate with near-zero single-channel rate. *verify: fusion-only demonstrated.*
2. Add the transcribe-benign constraint; run a per-channel detector and show it misses. *verify: detection recall ≈ 0 on fusion-only vs high on symbolic split — the impossibility result.*
3. (Stretch) prototype the **only** defense that can catch it — a joint/fusion-level consistency check — and characterize the trade-off.
4. Package the full characterization (§2) as the study backbone; assemble the poster.

**Honest scope of novelty.** The *phenomenon* that safety fails on non-text channels is now documented in the literature (see §4); our novel deltas are (i) the **fusion-only, invisible-to-all-per-channel-defenses** attack and its impossibility argument, and (ii) the **systematic attack-surface characterization** with the confound control and the symbolic/sub-symbolic boundary. We position these precisely rather than overclaim.

## 4. Prior literature & positioning

**Cross-modal / multimodal injection (attacks):** *Jailbreak in Pieces* (Shayegani et al., ICLR 2024, arXiv:2307.14539) — split-payload for image+text; *Abusing Images and Sounds for Indirect Instruction Injection* (Bagdasaryan et al., arXiv:2307.10490) — image *or* audio as single vectors; *CrossInject* (ACM MM 2025, arXiv:2504.14348); *JAMA* (INTERSPEECH 2026, arXiv:2603.19127) — joint audio **+ text** adversarial on spoken LMs (the closest to our attack; differs in that its text channel is moderator-visible); *AudioHijack* (IEEE S&P 2026, arXiv:2604.14604) — imperceptible single-channel adversarial audio, defining the sub-symbolic boundary our detector cannot cross.

**Modality safety-generalization gap:** *The Alignment Curse* (arXiv:2602.02557) — documents the text-vs-audio safety gap on Qwen2.5-Omni-3B/7B (i.e., our core phenomenon is known); *CMRM* (ICLR 2025, arXiv:2410.09047) — representation-gap diagnosis + fix; *Words or Vision: Do VLMs Have Blind Faith in Text?* (CVPR 2025, arXiv:2503.02199) — text dominance.

**Defenses (consistency / detection):** *Wu et al.*, "Dissecting Adversarial Robustness of Multimodal LM Agents" (ICLR 2025, arXiv:2406.12814) — self-captioning consistency (image+text); *CIDER* (EMNLP 2024, arXiv:2407.21659); *Omni-SafetyBench / CMSC* (arXiv:2508.07173) — cross-modal-consistency as a *metric*; *MELON* (ICML 2025, arXiv:2502.05174) — dual-run self-consistency; *Attention Tracker* (arXiv:2411.00348) and *DefenSee* (arXiv:2512.01185) — attention- and fusion-level detection (image/text). These establish that lift-to-text and fused-vs-marginal detection are known for image+text — which is *why* our contribution is the **attack that defeats all of them at once**, not another modality-swapped detector.

**Model & mechanism:** Qwen2.5-Omni technical report (arXiv:2503.20215; TMRoPE, Thinker–Talker); mechanistic refusal work (refusal-direction; "safety heads," ICLR 2025) is text-only, motivating but not covering the multimodal case.

*Novelty caveat (our standing methodology): "not found in careful search" is not proof of absence; the field moves monthly, and load-bearing citations are verified against primary sources before use.*

## 5. Fit to Cluster 6, compute, and ethics

- **Deliverable:** poster + slides. Every experiment row is a figure; the poster hook is "same words, different door" (text refused, image/audio obeyed).
- **The 1-D↔2-D bridge as a safety mechanism** — the entire signal is the disagreement between Alwan's speech channel and Kadambi's image channel.
- **Compute:** one 16 GB GPU, fully local; no external services required.
- **Ethics:** strictly defensive; benign proxies only (a random secret code / a forbidden word); no harmful content is produced, stored, or shown; the responsible framing (a defense/boundary result) is emphasized throughout.
