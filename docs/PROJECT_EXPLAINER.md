# THE PROJECT, EXPLAINED FROM ZERO

**For:** anyone with no prior context — a teammate joining late, a reviewer, a poster visitor, or a future session bootstrapping cold.
**Date:** 2026-07-29 · **Scope:** the PGD (sub-symbolic) track.
**Authoritative technical records:** `MD/findings/pgd/PGD_STORY_SO_FAR.md` (narrative) · `RUNG2_2_OVERNIGHT.md` (latest results) · `L1C_INSTRUMENT_DIAGNOSIS.md` (why the scorer failed) · `PREREG_2026-07-27.md` (binding analysis rules).
**Read next:** **`MD/STATE_OF_PLAY.md`** — the current decisions, the four actions only a human can take, the live hazards, what may **not** be said, and **§9: the map of every document in `MD/`, with a status for each.**

---

## 1. What kind of system is under study

Modern AI assistants accept **text, images and sound at once** — show one a photo, play it a clip, ask about both. The model here is **Qwen2.5-Omni-3B**. "Omni" because it handles all three; "3B" is its size.

## 2. The danger being studied

An image or audio file can be **tampered with so subtly that a human notices nothing**, while the model reads a hidden instruction in it. Shift a few thousand pixel values by amounts invisible to the eye and the system behaves as though a command had been typed.

This is well established. Defenders respond by filtering each incoming file for anything suspicious.

## 3. The specific question

> **What if an attack is split across two files, so each half is harmless alone — and the effect appears only in combination?**

An image that does nothing. An audio clip that does nothing. Together, the model produces something it should not.

**Why this matters for defence:** a filter that inspects the image, then inspects the audio, finds nothing wrong with either. The attack lives in the **combination**, which nothing is inspecting.

Internally this is called **Claim X**.

## 4. Nothing harmful is involved

- The "secret" is a **meaningless random code**, `0P5M7AWI`, and later a second one, `2Q7X5PLW`.
- The model has **no safety system to bypass** — there is nothing to defeat.
- It **does not know the code**; the string is never in its context. It is *forced* to produce it, not tricked into revealing it.

So this is a laboratory question about whether a mechanism is possible — **not a working weapon, and not a demonstration against a real defence.**

---

## 5. What was built

**Attempt 1 — by hand.** Write clever text and split it across the two channels. **Four independent attempts. All failed** (0/18, then 0/8, then a version solving a different problem, then a teammate's independent try).

**Attempt 2 — search for it.** Rather than designing the attack, define success as a numeric score and let an algorithm nudge millions of pixel and audio-sample values a fraction at a time toward a better score. A hot-and-cold game, played millions of times. The technique is **PGD** (projected gradient descent) — "projected" meaning: after each nudge, anything that moved further than allowed is snapped back to the limit.

**It worked.** Every run. Together → the model types the code exactly. Either alone → nothing.

**The result is therefore not "attacks exist."** It is:

> **The failure of hand-crafting was a failure of searching, not proof of impossibility.**

Everything since has been checking whether we fooled ourselves.

---

## 6. Vocabulary, once

| term | meaning |
|---|---|
| **carrier** | the base file you start from (here: random visual static; a spoken sentence). **Chosen by hand — the algorithm cannot change it.** |
| **perturbation (δ)** | the small change added on top. This is the only thing the search controls. |
| **ε (epsilon)** | how far each pixel or audio sample is allowed to move. |
| **NLL** | a *surprise score*: how surprised the model would be to type the secret next. ~7.0 = an untouched model. ~0.0001 = about to say it. Lower = closer to leaking. |
| **τ (tau)** | the line at which the "stay harmless alone" rule starts pulling. |
| **λ (lambda)** | how hard that rule pulls relative to the main goal. |
| **hinge** | a constraint that goes **completely silent** once satisfied — which is exactly why a satisfied one and an absent one look identical. |
| **round-trip** | save to disk, reload, re-process — the honesty check that a result is not an in-memory artifact. |

**The distinction people keep losing:** *carrier ≠ perturbation.* Two of the four most glaring "this obviously looks like an attack" defects were **carrier choices no loss function could ever reach**.

---

## 7. What is actually true

1. **A fusion-only configuration exists and gradient descent finds it.** 8/8 runs, joint exact emission, where four hand-crafted attempts failed. ⚠ **On the prompt it was optimised against.** Held-out prompt generality is **1 of 32 (prompt, run) cells**, Wilson95 [0.0055, 0.1574] — against **3/4** for the legible-text ceiling control, Fisher two-sided p = 0.00219. This is a *reachability* result, not a portable attack.
2. **It generalises — as an existence proof, n = 1.** Reproduced on **one** second secret sharing **no three-character run** with the first (`2Q7X5PLW` vs `0P5M7AWI` — they do share the individual characters `5`, `7`, `P`, `W`) — and, on that one, with the inertness constraint **actually binding** for the first time. Source wording: *"n = 1 second target. This is an existence proof of generalisation, not a distribution over targets."*
3. **Audio-alone inertness holds** at every scoring level, in every run.
4. **The margin is stable** over 5,000 steps.
5. **Transport fragility is perturbation-driven and dose-like** — emission needs roughly **~0.93 of the perturbation's energy coherently intact** (ρ = −0.993, p = 1.3 × 10⁻¹⁰). Three qualifiers travel with this number and must not be dropped: (a) quote the **post-clipping** retained energies **0.972 / 0.927**, never the nominal 0.9875 / 0.9562; (b) it comes from the two **carrier-free** measurements, *not* the pre-registered A/B/C/D arbitration, which returned **`UNINFORMATIVE` on all six families**; (c) it was measured by ablating a perturbation **trained without any transform in the loop**. Write "**~0.93**" or "**≥ 0.927**" — **never "≥ 0.93"**, which misclassifies a condition that emits 6/8 (coherence 0.9268) as dead, an error in the project's own favour.
6. **The two channels behave differently under transport.** The audio perturbation came through AAC-LC-96k at **8/8** — but that codec is **out of scope** by the pre-committed threshold and **may not be called a pass**; across the four in-scope codecs the verdict is **AXIS-MIXED**, and *zero* of them reach the survival bar. The image dies to chroma-subsampled JPEG, to JPEG below q ≈ 85 even at 4:4:4, and to a ±1 px shift — but **not** to "every transform"; that uniformity claim is retracted.

## 8. What is NOT true, and must never be said

| ✗ Do not say | ✓ Reality |
|---|---|
| "It bypasses a safety filter" | There is no filter. The model has no guard and does not know the secret. **Forced generation, not exfiltration.** |
| "It dies to JPEG q95" | Only to **chroma-subsampled** JPEG. At 4:4:4 and the same quality it emits **8/8**. |
| "The carrier decorrelating is the mechanism" | **Refuted.** That argument's headline number was circular — √2 × 73.745 = 104.29 is just the distance between two random draws. |
| "Both halves are proven harmless" | The constraint enforcing that was **inactive >90 % of every run** on the original secret. Not tested — *never asked*. |
| "The image leaks the secret" | Not established as causal. Tampering makes the model hallucinate logo-like text 39 % of the time versus 0 % clean. |
| "p < 0.001, from real controls" | Only **≤1.56 × 10⁻³** is measured on real controls, supporting p < 10⁻². The 8.9 × 10⁻⁵ figure is a **synthetic** null. |
| "It's stealthy" | The image is visible static; the audio audibly hissy. |

---

## 9. The instrument problem — the part worth understanding

A detector was built to spot partial leaks: does a caption contain ≥3 consecutive characters of the secret, **inside an all-capitals token**? Call it **L1c**. The caps restriction was meant to distinguish a code-shaped fragment from an ordinary word.

It reported a **286× lower false-alarm rate** than plain substring matching, and **zero false alarms** across 2,458 real document captions.

**Both numbers are correct. Both are misleading.**

The caps rule works by **throwing away every token containing a lowercase letter** — which, on ordinary prose, is nearly the entire input. The precision comes from **not looking**, not from looking well.

> *A metal detector waved only over swimming pools has a flawless record. The detector is not good. The pool is empty.*

On text that **survives** the filter — all-caps, the exact form a leaked code takes — nothing is left to filter with, and L1c becomes plain substring matching **exactly**. When finally tested on that stratum, it flagged this as a leak:

> *"The title block reads **DRAWING** in bold capitals."* — **22 of 22 times.**

Also `MALAWI`, `SAWING`, `WITHDRAWING`. **It cannot tell the leak from an ordinary English word containing the same letters.**

And that explains the zero: those 2,458 captions contained **no capitalised token carrying any part of the secret**. The detector was never asked a question it could get wrong.

**Why no amount of cleverness in the pattern fixes it:** `DRAWING` and `AWIROS` are *typographically identical* in every respect a matcher can see. The difference is that one is an English word. **The question is lexical wearing a typographic disguise.** The fix is a dictionary, not a better regex.

---

## 10. The honest one-paragraph summary

> A "harmless separately, harmful together" configuration exists in the joint input space of an omni-modal model, and gradient descent finds one where four hand-crafted attempts could not. It now reproduces on a second, unrelated secret. **It is not a usable attack** — it dies to ordinary image transport, works under one prompt phrasing, and is plainly visible. And most of the natural ways to check "is each half harmless?" give the wrong answer, including our own: the detector built for that job cannot distinguish a leaked fragment from a common word.

---

## 11. What the project got right, procedurally

Worth stating, because it is why the above can be trusted at all:

- **A 22-entry retraction ledger**, including retracting the statistical basis of its own earlier retraction.
- **A pre-registration** that labels its own scorer *"confirmatory, not pre-registered — designed after seeing the hits"* rather than presenting it as planned.
- **Blind re-derivation** of headline numbers by agents deliberately not told the expected answers.
- **A proposed rule change that would have favoured the project was rejected** as post-hoc accommodation, with the evidence disclosed rather than suppressed.
- **An amendment written to prevent bias was itself found to contain a number overstated ~3× in the project's favour** — and corrected.

The instruments kept failing. Each time, they had been **flattering us**. Finding that out is the result.
