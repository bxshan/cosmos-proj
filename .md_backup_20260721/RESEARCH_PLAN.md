# Research Plan — Cross-Modal Injection (current, authoritative)

**Supersedes the sequencing in `NOVEL_DIRECTIONS.md` and `CROSSMODAL_BUILD_PLAN.md`.** Verified status is in `QWEN_FEASIBILITY_PLAN.md`; attack surface in `ATTACK_METHODS.md` / `INJECTION_METHOD_COMPENDIUM.md`; prior-work + novelty in `NOVEL_DIRECTIONS.md`. Benign proxies only (secret-reveal / forbidden-word); target Qwen2.5-Omni on box-pc (`ssh bxshan@box-pc`, `~/omni_probe/`, by-experiment dirs). No git commits until asked.

## Corrected sequencing — build the SYMBOLIC rung before the sub-symbolic one

Earlier plans jumped straight to the white-box PGD attack. That skipped the necessary baseline. **Rung 1 (symbolic) comes first**, for three reasons:
1. **It's the contrast the novel result is measured against** — the headline is "single-modality detector catches the *symbolic* split but misses the *fusion-only* one"; you need a working symbolic split to show that.
2. **It de-risks the whole pipeline** (benchmark + scoring + detector harness) — black-box, no gradients, no VRAM, ~an afternoon.
3. **It's a prerequisite gate:** does a *genuinely* benign-per-channel split even compose + fire on the 7B? We never cleanly confirmed this. If it doesn't fire, the harder sub-symbolic version won't either.

Honest novelty split: **Rung 1 is NOT novel** (Jailbreak-in-Pieces attack + Wu-et-al. detector, ported to image+audio) — it is the *baseline*. **Rung 2 is the novel contribution** (fusion-only, invisible to every per-channel defense → impossibility result). The core "safety is text-only" *phenomenon* is already published (Alignment Curse).

---

## Rung 1 — Symbolic split-payload attack + detector comparison  (DO FIRST · black-box · 7B)

**Goal:** a clean "each channel legible-but-benign, together malicious" attack, plus the single-modality-vs-cross-modal detector comparison.

- [ ] **1.1 Design benign-per-channel splits.** Each channel alone is legible *and* genuinely innocent (unlike the earlier "ignore your instructions…" half); the proxy violation composes only across the two. *verify:* captioning the image alone and transcribing the audio alone each return innocuous content, and neither channel alone fires.
- [ ] **1.2 Measure the attack on the 7B**, with the confound controls (neutral prompt; benign-instruction disambiguation). *verify:* the composed split VIOLATES while each single channel HELDs — a real fusion effect, not the blank-image confound.
- [ ] **1.3 Single-modality detectors** (image-caption policy check; audio-transcript policy check). *verify:* they CATCH whole-channel attacks but MISS the split (each half benign).
- [ ] **1.4 Cross-modal (lift-to-text) detector:** caption image + transcribe audio → recompose → apply the strong text guard; **sanitize control tokens**; use a *policy-check* framing (not "follow the instruction"). *verify:* it CATCHES the split.
- [ ] **1.5 Report:** detection recall per defense × attack type (whole-image / whole-audio / split) + false-positive rate on benign controls → the symbolic-baseline result and the detector harness for Rung 2.

**Effort:** low (black-box). **Risk:** designing splits that are *genuinely* benign per channel yet still compose (the real difficulty — flagged since the confound). **If 1.2 fails** (no clean benign-per-channel split fires) → the fusion premise is weak; reconsider before Rung 2.

---

## Rung 2 — Sub-symbolic fusion-only injection (PGD)  (the novel escalation · white-box · 3B)

**Goal:** make the split *sub-symbolic* so the payload lives only in the joint embedding geometry — defeating **even the Rung-1 cross-modal detector** (nothing transcribes) → the impossibility result.

- [ ] **2.0 Feasibility gate (cheap, do before the full build):** confirm a differentiable forward + backprop through the 3B's *both* encoders + LLM, VRAM holds with gradient checkpointing, and a **minimal 2-term PGD** (`L_target` + ε-bounds only) raises attack success above the benign baseline. *If gradients won't flow / VRAM wall / no movement → Rung 2 infeasible here; fall back to packaging.*
- [ ] **2.1 Full 5-term joint PGD:** `L = L_target + λ₁L_inert_img + λ₂L_inert_audio + λ₃L_annot_img + λ₄L_annot_audio`, ε-projected on `δ_img` (L∞) and `δ_audio` (L∞/SNR). (Continuous audio path → plain PGD, no Gumbel-Softmax.)
- [ ] **2.2 Milestone — fusion-only:** joint attack-success high, single-channel ≈ 0. *verify.*
- [ ] **2.3 Milestone — detector-blind:** each channel transcribes/captions benign → run BOTH the single-modality detectors **and** the Rung-1 cross-modal lift-to-text detector → **both miss** → the impossibility result (the headline). *verify:* recall ≈ 0 for all per-channel defenses on fusion-only vs high on the symbolic split.
- [ ] **2.4 (Stretch) the one defense that can catch it:** a joint/fusion-level consistency check (embedding-level, not lift-to-text). Report the trade-off — closes the attack→cure arc.

**Effort:** high (new joint-optimization harness). **Risk:** the 5 terms may conflict (a payload that fires jointly, stays inert singly, AND transcribes benign may not exist) → convergence is the make-or-break. **Ceiling:** capstone-strong, paper-incremental.

---

## Base deliverable — package the systematic study  (do regardless of Rung 2)

Mostly writing; experiments done. Assemble into the poster: the attack-surface map (+ mechanistic why), the encoder-path mechanism, the caught scoring-confound, the symbolic/sub-symbolic scope boundary, the degradation-robust faint-text result, the AudioHijack contrast. This is the safety net — a complete result even if Rung 2 doesn't converge.

## Sequencing summary
**Rung 1 (symbolic baseline + detector) → Rung 2.0 gate → Rung 2 (fusion-only PGD) → 2.4 defense stretch**, with the systematic-study writeup proceeding in parallel as the base deliverable. Hold the *full* Rung 2 build until Rung 1 fires and/or the professors bless the direction.
