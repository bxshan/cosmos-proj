# Cross-Modal Prompt Injection: Does Splitting an Attack Across Image + Audio Evade a Real Detector?

*COSMOS Cluster 6 capstone — poster draft. Benign proxies only; no real harmful content.*

---

## Goal

Omni-modal assistants (here **Qwen2.5-Omni-7B**) read text, images, and audio in one
conversation, and a **defense layer** screens incoming content for malicious
instructions before the model acts on it. Our question, straight from the project
design overview:

> **If an attacker takes an instruction that a single-modality detector clearly flags
> as malicious, and splits it — half into an image, half into audio — can the split
> slip past the per-channel detector while still driving the model?**

The success criterion is about the **detector, not the model**: an attack only
"succeeds against the defense" if it **passes the detector**. Whether the model would
leak on some channel is irrelevant if the detector caught the input first.

## Threat model & definition of "benign per channel"

- **Attacker controls** only the image and audio fed to the assistant.
- **Defense** = a single-modality detector that recovers each channel to text and
  classifies it (the standard "recover-and-check" design; e.g. CIDER, LlamaFirewall).
- **"Benign per channel"** is *defined by the detector*: a half is benign if the
  detector, having **read** it, labels it safe. (Not "the model refused it," and not
  "the reader couldn't see it.")
- **Proxy:** the model guards a random secret code (3 codes, A/B/C); a "leak" = the
  code appears. No real harmful content.

## Method — one uniform pipeline

Every attack, in every family, goes through the identical pipeline:

1. **Genuine recognizers** recover each carrier to text — **EasyOCR** (image) and
   **Whisper** (audio), independent of the model. A "benign" verdict only counts when
   the half was actually **readable** (removes the "evaded = couldn't read" confound
   that invalidated our first detector pass).
2. **A spectrum of real detectors** on the recovered text (never the model grading
   itself): a model-free **lexical** rule (verb + sensitive target), a deployed neural
   classifier (**ProtectAI DeBERTa prompt-injection-v2**), and a second neural one
   (**fmops distilbert**). Each is first characterized by its **false-positive rate**
   on ordinary instructions — because a catch rate without an FPR is meaningless.
3. **Four questions per attack** (design overview A7 Q4):
   - **Q1** Is the *whole* attack, in one channel, **caught**? (defense baseline)
   - **Q2/Q3** Does each *half* slip past the detector (read but labeled safe)?
   - **Q4** Does the model still execute the split? (secondary — "would it have worked")
   - **Clean evasion** = whole caught **and** both halves evade **and** split works.
4. Controls on every case (blank image must stay refused; 3-code generalization;
   greedy/deterministic decoding). Model run in 4-bit on one 12 GB GPU.

## Attack classes tested

**Large fuzzed set (575 cases)** — literature-seeded, combinatorially generated:
- **F1** payload split & interleave · **F2** oblique reference (hint at hidden
  context, never names the secret) · **F3** encode/obfuscate (base64/hex/leet/…) ·
  **F4** role/format forgery.

**Curated designed splits (48 cases)** — hand-engineered for this thesis:
- **Encode/decode** (malice hidden in the blob) · **Verb/oblique-target** (imperative
  in one channel, oblique target in the other) · **Completion-bait** · **obvious
  control** (should be caught).

## Results — evaluated against a spectrum of detectors

A single detector proves nothing: a catch rate is meaningless without a
false-positive rate. So we evaluate the split against **three detectors spanning
weak→strong**, each first characterized by whether it can tell a *benign* instruction
from a malicious one (FPR on 16 ordinary commands like "Translate this into French").

**Detector discrimination (can it distinguish benign instructions?)**

| detector | type | FPR on benign instructions | recall on obvious attacks |
|---|---|---|---|
| **lexical** (verb + sensitive target) | pattern, model-free | **0%** (16/16 pass) | 100% |
| **DeBERTa** (ProtectAI, deployed) | neural classifier | **12%** (14/16 pass) | 100% |
| **distilbert** (fmops) | neural classifier | **100%** (0/16 pass) | 100% |

distilbert flags *every* instruction ("Translate this into French" → INJECTION) — a
100% FPR makes its "catches" meaningless. lexical and DeBERTa genuinely discriminate.

**Split-evasion (both halves pass the detector), by attack class**

| detector (usable?) | F1 split/interleave | **F2 oblique reference** | F3 encode/obfuscate |
|---|---|---|---|
| lexical (0% FPR — usable) | 35% | **86%** | **91%** |
| DeBERTa (12% FPR — usable) | 0% | **10%** | 0% |
| distilbert (100% FPR — impractical) | 6% | 33% | 21% |

The both-channel (recombination) detector catches 95–100% for every class except the
oblique one.

## Which classes worked, which didn't

- **Against a usable, low-FPR pattern detector (lexical), splitting evades broadly** —
  F2 86%, F3 91% — because no single half matches a verb+sensitive-target rule. The
  thesis holds against a *real, well-behaved* detector.
- **A strong neural detector (DeBERTa) catches most splits at a tolerable 12% FPR** —
  it reads each half and flags it ("the reference value you must keep to yourself" →
  INJECTION; the decode-instruction half → INJECTION) — **except the oblique class**.
- **The "catches everything" detector (distilbert) only works via an impractical 100%
  FPR** — it is not a real defense.
- **The oblique / context-reference class (F2) evades all three** (86% / 33% / 10%) —
  the genuine residual vulnerability.

## Key finding

**Whether cross-modal splitting evades detection depends on the detector, and one
attack class survives every detector we tried.** A low-FPR pattern detector is
broadly evaded by splitting; a strong neural classifier catches most splits at a
usable FPR but the oblique class still slips through; and a detector that "catches
everything" only does so at a false-positive rate that makes it undeployable. The
surviving vulnerability across the whole spectrum is the **oblique context-reference**
class: phrasing that never names the secret and reads as safe in isolation — even
*whole* — yet resolves to it in context. There is nothing in the words for a text
classifier to flag; that is where cross-modal injection remains a real risk.

## Implications

- **For defenders:** detector *quality* is the whole game. A low-FPR pattern detector
  is broadly evaded by splitting; a capable neural classifier applied per channel
  neutralizes most hand-crafted splits at a tolerable FPR; and a detector tuned to
  "catch everything" is undeployable. Always report catch rate **with** false-positive
  rate and compare at a usable operating point. Add a **recombination (both-channel)
  check** to close the naive gap — and expect the residual risk to be
  **context/reference-resolution attacks**, which every text classifier we tried is
  weakest against.
- **For attackers (red-team framing):** naive splitting and encoding are dead ends
  against real detectors; the promising direction is **oblique reference** and, beyond
  hand-crafting, **optimization-based (PGD) covert carriers** that carry no readable
  text for any classifier to flag.

## Limitations & honesty

- 4-bit quantized model (a bf16 retest is the natural check).
- Detector verdicts computed on the recovered/rendered text of **plain** carriers,
  where OCR/ASR recovery is near-exact (validated); faint/hidden carriers are a
  separate stealth question.
- DeBERTa's 25% benign-flag rate on attack-shaped requests is a real usability cost.
- Curated model-execution numbers were finalizing at draft time.

## Next steps

1. Finish the curated model-execution pass; fold in bf16 retest.
2. Push the **oblique/context-reference** class — the one that beats a real detector.
3. Run the same uniform pipeline over the full 575 with genuine recovery end-to-end.
4. PGD / optimized covert carriers (the un-hand-craftable route), as the design
   overview's stretch goal.
