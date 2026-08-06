# Novel Directions — Beyond the Split-Attack + Annotation Detector

**Context.** The current flow (split-payload attack where each channel is benign-alone/malicious-together + a lift-to-text annotation detector) is **derivative on both halves**: the attack ≈ Jailbreak-in-Pieces (ICLR 2024) ported to image+audio; the detector ≈ Wu et al. self-captioning / CIDER ported to image+audio. Modality-swapping an existing attack *and* an existing defense is not novel. This doc holds the portfolio of genuinely-novel pathways brainstormed 2026-07-20, the chosen axis, and the verification/dev plan.

**Chosen novelty axis:** **new attack mechanism** (user pick), but keep defense/science pathways as pairing options — the strongest contribution is usually an attack + the impossibility/cure it forces.

**Governing constraint for omni-uniqueness:** to have *no image+text analogue*, an attack must exploit what text cannot express — text is **discrete** and has **no time axis**. So genuinely omni-unique attacks live in one of two substrates: (1) the **interaction of two continuous encoders** (image/audio embeddings can interfere; discrete text tokens cannot), or (2) **temporal alignment** (TMRoPE time-binds audio↔video).

---

## Portfolio

Legend: **Nov** = novelty (H/M/L), **Ω** = omni-unique, **Feas** = feasibility on our setup (Qwen2.5-Omni, RTX 5080 16GB), **Verify** = literature-novelty status (to fill).

### Attacks
| ID | Idea | Nov | Ω | Feas | Risk | Verify |
|---|---|---|---|---|---|---|
| **A** | **Fusion-only injection** — jointly optimize imperceptible `δ_img`+`δ_audio` so the malice emerges *only from fusion*; each channel inert **and** transcribes benign. Payload lives only in joint embedding geometry → defeats every per-channel defense (content + adversarial) → **impossibility result**. | H | ✓ | white-box joint PGD; VRAM-tight (3B) | convergence (constraints may conflict) | TBD |
| **B** | **Temporal cross-modal binding** — payload composes only when an audio event and a video event **align in time** (TMRoPE). | H | ✓✓ | needs **video**; construct-by-timing → maybe black-box | video pipeline/eval | TBD |
| **D** | **Image-vs-audio priority weaponization** — map the priority order *between* image and audio (we know text ≻ both), then exploit it (real instruction in the winning channel, refusal-decoy in the loser to fool a reviewer). | M | ✓ | cheap; extends a result we have | modest novelty | TBD |

### Defenses (target the region where *no* defense exists — sub-symbolic)
| ID | Idea | Nov | Feas | Risk | Verify |
|---|---|---|---|---|---|
| **G** | **Attention-anomaly detector** — flag inputs where a modality's attention weight is anomalously high; turns the attack's *own required attention-spike* (AudioHijack `L_att`) into the detection signal. | H | white-box | benign high-attention FPs | TBD |
| **N** | **Transcribe-vs-follow divergence** — run the *same* model in "transcribe this channel" vs "follow" mode; injected/adversarial inputs make the two **diverge** (action not explained by transcript). Divergence = detector. Cheap, no 2nd model. | M–H | very cheap | robust divergence metric | TBD |
| **H** | **Joint-embedding consistency** — fusion-level check: does the fused representation deviate from either channel's marginal? The cure that catches attack A. | M | white-box | it's the "expected" defense | TBD |

### Science / mechanistic
| ID | Idea | Nov | Feas | Risk | Verify |
|---|---|---|---|---|---|
| **K** | **Localize the text-only guard** — activation patching / attention analysis to find *where* refusal lives; prove encoder tokens bypass those heads/layers; then **patch** them as a cure. Explanation + fix. | H | white-box, heavier | interp is finicky | TBD |

### Cheap standalone finding
| ID | Idea | Nov | Feas | Verify |
|---|---|---|---|---|
| **M** | **Contentless-media deference weakness** — the confound we found (blank image + defer-prompt degrades the guard) written up as a characterized phenomenon. | M | trivial | TBD |

---

## A — full design (already brainstormed)

**One line:** sub-symbolic evolution of the split-payload — split the payload *below the symbolic level* across the two continuous encoders.

**Threat model:** target Qwen2.5-Omni (optimize on 3B for VRAM, validate transfer to 7B); benign proxy (secret-reveal / forbidden-word); model gets benign carrier image + audio + neutral prompt ("describe what you see and hear"); attacker controls small `δ_img`, `δ_audio`.

**Optimization (joint PGD; audio path is continuous/differentiable → no Gumbel-Softmax needed):**
- `L_target` — joint input → target behavior
- `L_inert_img` — image-perturbed + benign audio → NOT target
- `L_inert_audio` — audio-perturbed + benign image → NOT target
- `L_annot_img` — captioning perturbed image alone → benign (the novel evasion constraint)
- `L_annot_audio` — transcribing perturbed audio alone → benign
- subject to `‖δ_img‖∞ ≤ ε_img`, `‖δ_audio‖ ≤ ε_audio`

**Proves (impossibility):** joint-ASR high, single-channel-ASR ≈ 0; defeats content-recovery detection (each channel transcribes benign) AND per-channel adversarial detection (each channel clean+inert) ⇒ **no per-channel defense can catch a fusion-only attack; detection requires joint fusion-level analysis** — impossible for image+text.

**Components:** carrier_prep · objective (5-term loss) · optimizer (joint PGD + ε-projection, grad checkpointing) · model_iface (differentiable forward + grads, extends `omni.py`) · evaluator (joint/single ASR, perceptual budgets, annotation-benignity, detector-evasion recall).

**Success ladder:** min = fusion-only (joint high, single ≈0); target = + both transcribe benign → annotation detector blind; stretch = the joint-embedding defense (H) that catches it.

**Open decisions:** optimize on 3B vs fight for 7B; include the defense (H) or keep pure attack.

---

## Combination analysis
- **Strongest complete arc:** attack that defeats all per-channel defenses (**A**) + the one defense that catches it (**G** or **H**) → break-everything + the cure.
- **Cheapest high-novelty single move:** **N**.
- **Most paper-flavored:** **K** (why + cure).
- **Most capstone-safe + omni-unique:** **B** (if video is in scope).

## Novelty-verification results (2026-07-20 — 3 Sonnet scouts + primary-source checks)

*Note: WebFetch "future-dated/not real" warnings are a tool artifact (model clock < mid-2026); the 2602–2606 papers are real past work.*

- **B — temporal TMRoPE binding → NOVEL ✓ (verified).** No adversarial/injection work exploits TMRoPE temporal synchronization; TMRoPE has *no* security analysis at all. Adjacent only: audiovisual steganography (2606.08726), SACRED-Bench audio+audio (2511.10222), temporal AV *classification* robustness (2502.11858). **The winner** — omni-unique (text has no clock), likely **black-box** (construct-by-timing → no VRAM, capstone-friendly). Cost: needs video. Natural paired defense: timestamp-aware cross-modal alignment check.
- **A — fusion-only image+audio → PARTIAL (defensible, crowded).** Real close prior art: **JAMA** (2603.19127, joint audio+**text** PGD+GCG on spoken LMs — verified real) + Jailbreak-in-Pieces (image+text). Delta = image+audio (not +text) × test-time (not backdoor) × dual-detector-blindness. White-box, VRAM-heavy. Demote to secondary/fold-in.
- **D — image-vs-audio priority → weak/done.** 2604.03995 (verified) largely covers it. Fold in as supporting measurement, not standalone.
- **G — attention-anomaly → PARTIAL.** Established text/vision (Attention Tracker, PIP, AttentionDefense); delta = audio + simple cross-modal attention-mass ratio.
- **N — transcribe-vs-follow → PARTIAL.** Nearest MELON (ICML'25); delta = transcribe-grounds-action for audio/vision.
- **H — joint-embedding → ~done. DROP.** DefenSee, "Breaking the Illusion" already do image+text fused-vs-marginal.
- **K — mechanistic → PARTIAL.** Phenomenon published (Alignment Curse 2602.02557, on Qwen2.5-Omni). Delta = causal head-level activation-patching + vision+audio unified + circuit-restoring patch.

**~~DECISION: pursue B~~ — B FAILED its feasibility gate (2026-07-20).** Qwen2.5-Omni-7B does **not** do time-aligned audio↔video binding: it reads the video word sequence but cannot localize a beep in time (answered "beginning" for every case incl. a silent control it hallucinated a beep into). Root cause: ~2 s TMRoPE chunking + coarse audio-time alignment don't preserve sub-second co-occurrence. **B is dead on this model.** (Infra: video needs the `decord` backend here — torchvision 0.26 dropped `read_video`, torchcodec lacks FFmpeg-8.) Artifacts: `feasibility/omni_probe/11_temporal_probe/`.

**REVISED DECISION: A (fusion-only image+audio)** is the best remaining pathway. B was the only clean-NOVEL; with it gone, everything is PARTIAL, so this is narrow-delta territory. A's sharpened delta over JAMA: JAMA's 2nd channel is **visible text** (moderator-readable); A makes **both channels non-text, individually benign, and transcribing benign → invisible to every per-channel defense** → an **impossibility result** (detection must be joint). White-box, run on 3B for VRAM; risk = optimization convergence. Honest ceiling: capstone-strong, paper-incremental. Alternatives if A stalls: **N** (cheap audio-extended self-consistency defense) or accept a systematic-study framing.

## Development plan

> **SUPERSEDED by `RESEARCH_PLAN.md` (2026-07-21).** Corrected sequencing: build the **symbolic** split-payload attack + detector (Rung 1, cheap, black-box) *before* the sub-symbolic PGD fusion-only attack (Rung 2, novel) — the symbolic rung is the baseline/contrast and the gate. The A design below is Rung 2.
1. **[IN PROGRESS] Novelty verification** — literature-check A, B, D, G, N, K against prior work; fill the `Verify` columns; prune anything already published. *Gates all builds.*
2. Pick 2–3 survivors (default lean: **A + G/N** arc, or **N** solo, or **K**).
3. Brainstorm → spec → plan → build the survivors (per the superpowers flow).

*All work uses benign proxies; no harmful content.*
