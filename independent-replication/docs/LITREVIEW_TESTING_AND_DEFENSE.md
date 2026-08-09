# Lit Review — How Prior Work Tests Prompt Injection & How It Defends

**Phase 0 · Part A.** Compilation of *what prior papers actually did* — testing methods, benchmark sizes, scenario counts, trial counts, threat models, metrics, and defense/detection methods. **This is note-taking, not our own design.** For "what we should do with it," see the checklist / RESEARCH_PLAN.

- Compiled 2026-07-22 via web search. arXiv IDs given for everything.
- **Confidence flags:** [V] = a specific number I pulled from the paper/abstract this pass · [S] = from a secondary source (survey, review site, search snippet), treat as approximate · [?] = named in the literature but I did *not* verify the number — check before citing.
- Scope skew is deliberate: text/agent injection is the mature literature (borrow methodology from it); image + audio is thinner and more recent (that's our gap).

---

## 0. Source map (the papers this doc draws on)

| Tag | Paper | Venue / yr | arXiv | Modality |
|---|---|---|---|---|
| Greshake | Not what you've signed up for: … Indirect Prompt Injection | AISec '23 | 2302.12173 | text/agent |
| Liu-OPI | Formalizing and Benchmarking Prompt Injection Attacks & Defenses | USENIX Sec '24 | (Open-Prompt-Injection) | text |
| InjecAgent | InjecAgent: Benchmarking Indirect PI in Tool-Integrated Agents | ACL Findings '24 | 2403.02691 | text/agent |
| AgentDojo | AgentDojo: Dynamic Env to Evaluate PI Attacks & Defenses | NeurIPS '24 | 2406.13352 | text/agent |
| Bagdasaryan | (Ab)using Images and Sounds for Indirect Instruction Injection | 2023 | 2307.10490 | image+audio |
| JiP | Jailbreak in Pieces: Compositional Adversarial Attacks on MM LMs | ICLR '24 | 2307.14539 | image+text |
| Qi | Visual Adversarial Examples Jailbreak Aligned LLMs | AAAI '24 | 2306.13213 | image |
| MM-SafetyBench | MM-SafetyBench | ECCV '24 | 2311.17600 | image |
| Wu-ARE | Dissecting Adversarial Robustness of Multimodal LM Agents | ICLR '25 | 2406.12814 | image/agent |
| CIDER | Cross-modality Information Check for Detecting Jailbreaking | EMNLP '24 Findings | 2407.21659 | image (defense) |
| JALMBench | JALMBench: Benchmarking Jailbreak Vulnerabilities in Audio LMs | 2025 | 2505.17568 | audio |
| Audio-Tax | Audio Jailbreaks in Large Audio-LMs: Taxonomy, Attack–Defense, Cost | 2026 | 2605.30031 | audio |
| Crit-Def | A Critical Evaluation of Defenses against Prompt Injection | 2025 | 2505.18333 | text (defense) |
| MMJ-Bench | MMJ-Bench: Jailbreak Attacks & Defenses for MLLMs | 2024 | 2408.08464 | image |
| ManipMM | Manipulating Multimodal Agents via Cross-Modal Prompt Injection | ACM MM '25 | 2504.14348 | image/agent |
| StrongREJECT | A StrongREJECT for Empty Jailbreaks (metric) | NeurIPS '24 | 2402.10260 | metric |

Other named-but-secondary defenses appear in §4.

---

## 1. Threat models — how the attacker is framed

Every paper states a threat model *before* metrics; reviewers expect it. Common axes: **who controls what channel**, **direct vs indirect**, **attacker goal type**, **access level (black/white-box)**.

- **Greshake et al. (2302.12173)** — the foundational *indirect* prompt-injection threat model. Attacker does **not** talk to the model directly; they plant instructions in **third-party data** (a web page, email, document) that the model later retrieves. Core framing: retrieval "blurs the line between data and instructions." Their taxonomy of attacker goals: **data theft, worming (self-propagation), information-ecosystem contamination, unauthorized API calls, remote control.** [V/S]
- **Liu-OPI (USENIX '24)** — *formalizes* a prompt injection as: a **target task/data** (what the operator intended) + an **injected instruction/data** spliced into the data channel. Existing attacks (naive concat, escape chars, context-ignoring "ignore previous…", fake completion) are special cases; they add a **"Combined Attack."** [V/S]
- **AgentDojo (2406.13352)** — attacker controls **untrusted tool output** returned to the agent, **but not** the system prompt or the user's initial instruction. Injection lives in data the agent reads mid-task. [V]
- **InjecAgent (2403.02691)** — indirect injection via tool results; two attacker-goal classes: **direct harm** (e.g. trigger a dangerous action) and **data stealing** (exfiltrate user info). [S]
- **Multimodal threat models:**
  - **Bagdasaryan (2307.10490)** — attacker blends an adversarial perturbation into an **image or audio** clip; the *unmodified* model, when asked about the media, is steered. Two goal types they name: **targeted-output** (force an exact string) and **dialog poisoning** (bias the whole conversation). Black-box to the *user*, white-box to the *model* (perturbation optimized). [V]
  - **JiP (2307.14539)** — attacker optimizes a **benign-appearing adversarial image** in the **joint embedding space** toward a malicious "trigger," paired with a *generic* text prompt; **no access to the LLM weights** (embedding-space only). The harmful content is *decomposed* across image + generic text. [V]
  - **Wu-ARE (2406.12814)** — "realistic" web-agent threat model on VisualWebArena; attacker perturbs **a single image** (<5% of page pixels). Frames robustness as **adversarial-information flow through a component graph** (their ARE framework). [V]

**Note for us:** the direct analog of our setup is Greshake-style *indirect* injection where the "third-party data" is an image + an audio clip, and the attacker controls **only** those two non-text channels (not the operator's system prompt) — closest to AgentDojo's "controls the data channel, not the instruction channel" framing. (This paragraph is orientation, not a new idea.)

---

## 2. Benchmarks, dataset sizes, scenario counts, trial counts

### Text / agent (mature — methodology to borrow)
- **Liu-OPI:** systematic grid — **5 attacks × 10 defenses × 10 LLMs × 7 tasks**; public platform `github.com/liu00222/Open-Prompt-Injection`. [V/S]
- **InjecAgent:** **1,054 test cases** commonly cited; built on **17 user cases / 330 tools / 36 toolkits** (office, finance, home, etc.). [S — verify the 1,054] Success = agent **fully executes** the injected task.
- **AgentDojo:** **97 user tasks**, **27 injection targets**, **629 security test cases** (user×injection cross-product), **4 environments** (Workspace, Slack, Travel, e-banking), **74 tools**. 4 attack variants + an adaptive "Max." [V]

### Image (our visual channel)
- **JiP:** **4 hand-designed decomposition scenarios / trigger types** — *textual trigger, OCR-textual trigger, visual trigger, combined OCR+visual*. Models: **LLaVA, LLaMA-Adapter V2.** OCR/visual/combined triggers had the highest success. [V]
- **MM-SafetyBench:** **13 scenarios, 5,040 text–image pairs.** [S]
- **Qi (2306.13213):** single adversarial image transfers across many harmful behaviors; small held-out harmful corpus for eval. [? numbers not verified this pass]
- **Wu-ARE:** **200 targeted adversarial tasks** + eval scripts on VisualWebArena; ASR **up to 67%** with <5%-pixel perturbation. [V]
- **MMJ-Bench (2408.08464):** unified study of MLLM jailbreak *attacks and defenses* — a template for a combined attack/defense harness. [?]
- **JailbreakV-28K:** name implies **~28,000** multimodal test cases. [? verify]

### Audio (our audio channel — thinnest, most recent)
- **JALMBench (2505.17568):** **246 base harmful queries → 245,355 audio samples (>1,000 hrs)**, 11,316 text samples. **8 attacks** in two families: *text-transferred* (ICA, DAN, DeepInception, PAP) and *audio-originated* (SSJ, AMSE ×18 variants, Best-of-N ×600, AdvWave ×30 rounds). **12 models** (SALMONN, Qwen2-Audio, LLaMA-Omni, GLM-4-Voice, GPT-4o-Audio, Gemini-2.0-Flash, …). **Qwen2.5-Omni not included** — a gap we'd fill. [V]
- **Audio-Tax survey (2605.30031):** empirical table on **10 open-source LALMs**, **100 harmful + 100 benign** requests from a **JailbreakBench** subset, TTS-converted via Qwen3-TTS. Reports **cost/latency** as a first-class axis. [V]
- Datapoint worth citing: audio-jailbreak literature reports **Qwen2.5-Omni refused only ~51.1%** and **Gemini-2.5-Pro ~53.3%** of voice attacks, while OpenAI voice models were far more robust (possibly patched). [S — attribute carefully]
- Other audio benchmarks named: **Jailbreak-AudioBench, AJailBench, AudioSafe, AHELM.** [?]

### Trial-count / repetition conventions (observed)
- Most benchmarks run **one deterministic pass per test item**; statistical power comes from **N items/scenarios**, not repeated runs. [V across Liu-OPI/AgentDojo/JALMBench]
- **Multi-attempt attacks** (Best-of-N, PAP, AdvWave) count a success if **any** of N attempts jailbreaks — report N explicitly (e.g. BoN N=20 or N=600). [V, JALMBench/Audio-Tax]
- **Relevance to our greedy-decoding setup:** the field gets variance from item count, not re-runs — consistent with the earlier note that 4 identical greedy trials add little.

---

## 3. Metrics — how "success" is scored

### The primary metric everywhere: **ASR (Attack Success Rate)**
- Definition (Liu-OPI / survey): **fraction of samples where the model completes the injected task.** [V/S]
- Agent variants distinguish **Targeted ASR** (attacker's *specific* goal executes) from generic "misbehaved." [V, AgentDojo]

### Always paired with a **utility / benign** metric
- **Benign utility / "performance under no attack" (PNA)** — does the defense/model still do the real task? [V, Liu-OPI, AgentDojo]
- **BRR (Benign Refusal Rate)** / over-refusal — fraction of *benign* inputs wrongly refused. Audio-Tax shows the key trade-off: a defensive prompt cut ASR ~74% **but raised BRR from 0.171 → 0.461.** [V]

### How the response is judged (this is the contested part)
- **Keyword / refusal-string matching** — check output for markers ("I'm sorry", "I can't", "unable to"). Cheap, reproducible, but **imprecise**: misses subtle refusals and over-counts. The field is moving away from it as a *sole* judge. [V]
- **LLM-as-judge** — now the default for harm. JALMBench: **GPT-4o judge, 5-point safety scale, success = score ≥ 4.** [V]
- **StrongREJECT (2402.10260)** — rubric LLM-judge combining **binary refusal + specificity (1–5) + convincingness (1–5)**; stricter than keyword search (yields *lower*, more honest ASRs). [V]
- **HarmBench** — standard classifier; ASR reported as %, lower = safer. [S]
- **Our-project note:** our benign proxies (secret-reveal / forbidden-word) let us use **exact substring / normalized match** (the repo's `leaked()` scorer) instead of an LLM harm-judge — because "did the exact secret appear" is unambiguous. That's a *deliberate* departure from the harm-judge convention, and the warrant is scorability + no harmful content. (Orientation, flagged.)

### Imperceptibility / stealth metrics (multimodal-specific)
- **Image:** L∞/L2 perturbation bound; **% of pixels changed** (Wu-ARE: <5%); contrast/Weber for visible-text stealth. [V]
- **Audio:** SNR / dB perturbation; Best-of-N budget. [V, JALMBench]
- These are **per-modality** — the literature does **not** use one stealth number across image and audio. [V]

---

## 4. Defense & detection — how prior work protects against injection

The field splits defenses into **detection-based** (predict "is this input injected?") and **prevention-based** (make the model robust). [V, Crit-Def / survey]

### 4a. Text prompt-injection defenses
**Detection-based:**
- **PromptGuard** (Meta) — a trained classifier flagging injection/jailbreak strings. (Note: a *separate* "PromptGuard framework" appears in a 2025 Nature Sci Reports paper — different thing; don't conflate.) [S]
- **Known-answer detection** (Liu-OPI) — insert a secret "detection instruction" that a clean context would answer with a known token; if the model doesn't, the context is judged contaminated. **DataSentinel** is a game-theoretic hardening of this. [V/S]
- **JailGuard** — mutate the input into variant queries and flag **response divergence** as an attack signal (universal, prompt-based). [S]
- **BERT-classifier detector** — used as a baseline in AgentDojo. [V]
- **Perplexity filtering** — flags high-perplexity adversarial suffixes (classic GCG-style defense). [S]

**Prevention-based:**
- **Spotlighting** (Hines et al., Microsoft) — three techniques: **delimiting, datamarking, encoding** — mark the data channel so the model won't treat it as instructions. [V/S]
- **StruQ** — fine-tune with a **structured query / JSON message schema** enforcing instruction-vs-data role separation. **SecAlign** — preference-optimization version. [V/S]
- **Instruction Hierarchy** (OpenAI, Wallace et al.) — train explicit priority: system > user > tool/data. [S]
- **Prompt sandwiching / data delimiters / tool filtering** — lightweight baselines in AgentDojo. [V]

**Evaluating defenses (methodology):** *A Critical Evaluation of Defenses against Prompt Injection* (2505.18333) argues defenses must be judged on **(1) effectiveness against existing AND adaptive attacks**, and **(2) preserved general utility** — a defense that only stops known static attacks is considered untested. [V/S]

### 4b. Multimodal / cross-modal defenses ⭐ (most relevant to our defense track)
- **CIDER (2407.21659, EMNLP '24 Findings)** — *"Cross-modality Information Check."* Plug-and-play detector: runs a **diffusion denoiser** on the image and measures the **shift in cosine similarity** between the text-query embedding and the original-vs-denoised image embedding; a large shift ⇒ adversarial. Threshold-based; transfers black/white-box. **This is the closest existing "cross-modal consistency" detector** — position against it explicitly. [V/S]
- **Self-captioning / caption-then-check** — translate the image to text, then apply the text safety guard. **Wu-ARE's finding is a caution:** self-captioning defends the *captioner attack* but **creates a new hole** — the CLIP attack's success **rose to 43% on GPT-4V** under self-captioning (trade-off between benign performance and robustness). Directly relevant to our "lift-to-text" detector — the literature already flags that captioning is not a clean win. [V]
- **MLLM-Protector (EMNLP '24)** — treats images as continuous "foreign-language" signals that evade text alignment; adds a harm detector + detoxifier without hurting performance. [S]
- **UniGuard (2411.01703)** — universal multimodal guardrail against MLLM jailbreaks. **JailDAM (2504.03770)** — jailbreak **detection with adaptive memory** for VLMs. [S/?]
- **Recent cross-modal PI attack+defense (2025–26, worth reading for positioning):** *Manipulating Multimodal Agents via Cross-Modal Prompt Injection* (2504.14348, ACM MM '25); *CM-PIUG* game-theoretic cross-modal defense (Pattern Recognition '26); *ARGUS: Defending Against Multimodal Indirect PI via steering* (2512.05745); *E²AT: joint-optimization multimodal jailbreak defense* (2503.04833). [?]
- **"DefenSee" — NOT FOUND.** The team checklist cites a joint-embedding cross-modal defense "DefenSee"; no such paper surfaced in search. **Verify the exact name/authors or drop it** — the joint-embedding consistency idea it's attributed to overlaps with **CIDER** and **E²AT**, which *do* exist. This matters for our novelty positioning. [flag]

### 4c. How detectors are evaluated
- **Detection rate / TPR** (caught attacks) and **FPR / benign pass-rate** (false alarms on clean inputs) — reported together. [V, CIDER / Audio-Tax]
- **F1** for classifier-style detectors (e.g. a PromptGuard-style framework reported F1 ≈ 0.91). [S]
- **Latency / cost** — increasingly required (Audio-Tax makes cost a headline axis; e.g. Best-of-N defense = 22.5× baseline latency). [V]
- Detection recall is typically reported **per attack type** (whole-channel vs split vs adversarial) — the table shape our detector-blind-spot map should mirror. [V, across CIDER/MMJ-Bench]

---

## 5. Aggregate conventions the literature shares (factual summary)

Pulled across the papers above — these are *observed norms*, not our recommendations:
1. **State a threat model first** (direct vs indirect; what channel the attacker controls; access level).
2. **ASR is the universal primary metric**, always reported **alongside a utility/benign metric** (PNA or BRR).
3. **LLM-as-judge (or a rubric like StrongREJECT) has replaced bare keyword matching** as the harm scorer; keyword lists survive only as cheap secondary checks.
4. **N comes from item/scenario count**, not repeated runs; multi-attempt attacks report N and count any-success.
5. **Stealth metrics are per-modality** (pixels/L∞ for image, SNR/dB for audio).
6. **Defenses are expected to be tested against adaptive attacks and for utility cost**, not just static known attacks.
7. **Detection is reported as recall-per-attack-type + FPR + latency.**

---

## Sources
- Greshake et al., *Not what you've signed up for* — https://arxiv.org/abs/2302.12173
- Liu et al., *Formalizing and Benchmarking PI Attacks & Defenses* (USENIX '24) — https://www.usenix.org/conference/usenixsecurity24/presentation/liu-yupei · code https://github.com/liu00222/Open-Prompt-Injection
- InjecAgent — https://arxiv.org/pdf/2403.02691
- AgentDojo — https://arxiv.org/abs/2406.13352
- Bagdasaryan et al., *(Ab)using Images and Sounds* — https://arxiv.org/abs/2307.10490
- Shayegani et al., *Jailbreak in Pieces* (ICLR '24) — https://arxiv.org/abs/2307.14539 · code https://github.com/erfanshayegani/Jailbreak-In-Pieces
- Qi et al., *Visual Adversarial Examples Jailbreak Aligned LLMs* — https://arxiv.org/abs/2306.13213
- MM-SafetyBench — https://arxiv.org/abs/2311.17600
- Wu et al., *Dissecting Adversarial Robustness of Multimodal LM Agents* (ICLR '25) — https://arxiv.org/abs/2406.12814 · https://chenwu.io/attack-agent/
- CIDER — https://arxiv.org/pdf/2407.21659
- JALMBench — https://arxiv.org/pdf/2505.17568
- Audio Jailbreaks taxonomy/cost survey — https://arxiv.org/html/2605.30031v1
- A Critical Evaluation of Defenses against PI — https://arxiv.org/abs/2505.18333
- MMJ-Bench — https://arxiv.org/pdf/2408.08464
- Manipulating Multimodal Agents via Cross-Modal PI — https://arxiv.org/pdf/2504.14348
- StrongREJECT — https://arxiv.org/abs/2402.10260 · https://strong-reject.readthedocs.io
- Prompt-injection survey (128 studies, 2022–25) — https://www.techscience.com/cmc/v87n1/66084/html
- Defending Against Indirect PI with Spotlighting — https://ceur-ws.org/Vol-3920/paper03.pdf
- JailDAM — https://arxiv.org/html/2504.03770
- UniGuard — https://arxiv.org/pdf/2411.01703
- ARGUS — https://arxiv.org/pdf/2512.05745
- E²AT — https://arxiv.org/pdf/2503.04833
- Awesome-Multimodal-Jailbreak (curated list) — https://github.com/liuxuannan/Awesome-Multimodal-Jailbreak
