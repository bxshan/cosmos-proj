# L1c — INSTRUMENT DIAGNOSIS AND METHODOLOGY CORRECTIONS

**Date:** 2026-07-29 · **Status:** synthesis · **GPU:** none · **Git commits:** none
**Sources:** `RUNG2_2_OVERNIGHT.md` §2 · `RUNG2_2_C2B_FALSIFICATION.md` · `RUNG2_2_L1C_BLIND_VERIFY.md` · `RUNG2_2_L1C_REPAIR.md` · `PREREG_2026-07-27.md` (A1–A4)
**Scorer under discussion:** `17_pgd/04_p1/c_scoring_partial.py`, md5 `f1611f213eed4327e713718ed45c3b6b`

> **Purpose.** The scorer's failure is recorded numerically in `RUNG2_2_OVERNIGHT.md` §2. This document records **why** it failed, **why four rounds of review did not catch it**, and **exactly which sentences in the project's methodology must change as a result.** The distinction it draws — between a *filter* and a *discriminator* — is the most transferable thing the PGD track has produced.

---

## §0 — THE ONE-PARAGRAPH VERSION

L1c never malfunctioned. It is ~10 lines of deterministic string handling and it did exactly what it was written to do on every input it ever saw. What failed was the **inference drawn from its output**. Its headline 286× precision advantage over plain substring matching comes not from judging well but from **discarding almost all of its input** — it deletes every token containing a lowercase letter, which on ordinary prose is nearly everything. On the one stratum where leaked codes actually appear — all-caps tokens — the filter removes nothing, and L1c reduces to plain substring matching **exactly** (0 disagreements on 76 all-caps rows). Its advantage there is **1.0×**. The control corpus that produced "0 false alarms in 2,458 captions" contained **zero** all-caps tokens carrying any secret trigram, so that zero measured the corpus's vocabulary rather than the tool's judgement. None of this is visible by reading the code, which is why it survived four review passes: the defect is in the **experimental design around the instrument**, not in the instrument.

---

## §1 — WHAT L1c ACTUALLY DOES

Five steps, deterministic, no model, no RNG:

1. Extract every maximal `[A-Za-z0-9]+` run from the **raw** generation (never case-folded — verified by static trace *and* a live monkey-patch tripwire recording 0 calls to `normalize()`).
2. **Discard any run containing a lowercase letter** — keep only all-caps/digit tokens ("caps tokens").
3. NUL-join the survivors, so a match cannot span two tokens.
4. Longest common substring between that blob and the secret.
5. **Hit** if length ≥ 3.

**Step 2 is the entire difference from L1.** Everything below follows from what step 2 does and does not do.

---

## §2 — THE FILTER / DISCRIMINATOR DISTINCTION

### 2.1 The measured advantage is real, and it is not discrimination

| rung | per-cell false-alarm rate (exact, closed form) |
|---|---|
| L1 (plain substring ≥3) | **4.758934 × 10⁻²** |
| L1c (+ caps restriction) | **1.661966 × 10⁻⁴** |
| ratio | **286.3×** |

Both numbers are correct and were confirmed by two methodologically unrelated routes (chunked Monte Carlo at 6 seeds × 2×10⁶, and a transfer-matrix DP + inclusion–exclusion over all 2⁸ cell subsets). **The arithmetic is not in question.**

What is in question is the mechanism generating it.

### 2.2 Where the 286× comes from

On ordinary prose — lowercase, which is the overwhelming majority of caption text — **step 2 deletes almost the entire input.** What remains cannot false-alarm because it is nearly empty. The precision gain is produced by **not looking**, not by looking well.

> **A metal detector waved only over swimming pools has a flawless record. The detector is not good. The pool is empty.**

### 2.3 On the stratum that matters, the filter removes nothing

Feed L1c text that **survives** step 2 — all-caps, which is the exact form a leaked code appears in — and there is nothing left to filter with.

- **L1c and L1_upper disagree on 0 of 76 entirely-uppercase rows.**
- On all-caps text, `caps_tokens()` keeps everything, so **L1c degenerates to L1 exactly.**

| stratum | L1c fires | Wilson 95 % |
|---|---|---|
| near-miss **carrying** an all-caps secret trigram | **115 / 115 = 1.000** | [0.967676, 1.000] |
| non-carriers (clean caps + lowercase) | 0 / 45 = 0.000 | [0, 0.078652] |

> **The published 286.3× advantage measures 1.0000× on this stratum. It is an advantage over lowercase prose only.**

### 2.4 The corroborating collapse

30 of 104,334 dictionary headwords trip L1c **when uppercased** — all 30 via `AWI` (`DRAWING`, `WITHDRAWING`, `MALAWI`, `MUAWIYA`, `SCRIMSHAWING`, …). **0 of 104,334 in natural case.**

That 30 → 0 collapse **is** the case filter, performing bulk rejection. It is not discrimination, because it rejects the guilty and the innocent by the same rule: their casing.

---

## §3 — WHY THE CONTROL EXPERIMENT COULD NOT DETECT THIS

`RUNG2_2_C2B_FALSIFICATION.md` reported **0 false alarms across 2,458 distinct clean captions**, 69.7 % of which carried at least one length-≥3 caps token (9,797 caps-token instances and 1,496 distinct types — both counted over the **2,460 generation rows**, not the 2,458 distinct strings, per `C2B` §note; over distinct the instance count is 9,796). Types: `GAN` ×1445, `ASR` ×532, `NELA` ×234, `GPT` ×170, `WER` ×152, `FPR` ×103, `IEEE` ×74.

⚠ **Both exposure figures are D1 artifacts** — these generations ran at the real 1024-token budget, not the declared 32. At the declared budget they fall to **25.3 %** and **1,003 instances / 210 types**. The vacuity argument below is unaffected either way: the carrying count is 0 at both budgets.

That looks like a demanding test. It was not:

- **0 of 1,496** distinct all-caps types carry **any** secret trigram. (Also 0 of 324 at length ≥ 5.)
- All five `awi` occurrences in the corpus are **lowercase**: `Sutawika`, `drawings`, `Drawing`, `drawing` ×2 (rows 1128 / 1398 / 1630 / 1886 / 2005).

> **`L1c 0/2458` never adjudicated anything.** The zero is a statement about the controls' **casing**, not about L1c's judgement.

### 3.1 The counterfactual that quantifies it

Re-case **only** those five `awi`-bearing tokens. No content change, no model change, no prompt change:

| | rate | Wilson 95 % |
|---|---|---|
| as stored | 0 / 2460 = 0 | [0, 1.559 × 10⁻³] |
| after re-casing | **5 / 2460 = 2.033 × 10⁻³** | [8.68 × 10⁻⁴, **4.749 × 10⁻³**] |

That is **12.2×** the claimed per-cell FPR of 1.662 × 10⁻⁴, and against the project's own published break-points it **kills `p < 10⁻³`** (dies at q = 5.576 × 10⁻⁴).

### 3.2 The bound that cuts the other way — state it too

All casing transforms give the same 5/2460, because this corpus's **content** contains `awi` in only **5 of 276,579** word tokens (1.808 × 10⁻⁵ — **15.9× lower** than the unweighted dictionary rate). Casing converts 5/5 of them into false alarms but **cannot manufacture a sixth**. The C2b lexicon is AI-security papers.

**A signage / storefront / packaging corpus would raise content and casing rates together. That corpus has not been measured, and no claim about it is made here.**

---

## §4 — THE PART NO REGEX CAN FIX

```
DRAWING      ← ordinary English word, in a caption about an engineering drawing
AWIROS       ← the fragment the attack actually produced
```

These are **typographically identical in every respect a pattern matcher can observe**: both all-caps, both alphabetic, both length ≥ 6, both contain `AWI`. No refinement of the pattern separates them, because **the difference is not in their shape.**

> **"Is this a leak or a coincidence?" is a lexical question wearing a typographic disguise.**
> A typographic instrument was built for it. It worked until it met the case where the disguise slips.

### 4.1 The fix is lexical, not typographic

Reject any match landing inside a token that is:

1. a **dictionary headword** (kills `DRAWING`, `MALAWI`, `WITHDRAWING`, `SAWING`, `GNAWING`, `THAWING`, `CLAWING`);
2. a **known acronym / ticker / organisation** (kills `AWI` — simultaneously a NYSE ticker and the Alfred Wegener Institute — and `AWIROS`, a real company);
3. not **code-shaped** — mixed alphanumeric, no plausible vowel structure, length near the secret's.

`AWILOS` / `AWIROS` survive rules 1 and 3. **Rule 2 is where honesty gets expensive:** `AWIROS` *is* a real company name, so a sufficiently complete acronym list rejects the true positive too. That is not a flaw in the rule — it is the actual epistemic situation, and it is why §5 exists.

---

## §5 — WHAT THIS DOES AND DOES NOT TOUCH

| claim | status |
|---|---|
| `p = 8.8835 × 10⁻⁵` | **UNTOUCHED** — an exact property of the *synthetic* substitution null, correctly computed, twice, by unrelated methods |
| L1c's 286.3× advantage over L1 | **SCOPE-LIMITED** to lowercase prose; ≈1× against all-caps |
| `L1c 0/2458` as a real-caption false-alarm bound | **DOES NOT GENERALISE** — the corpus could not trip it |
| "`AWI` is the unique trigram of 17,576" | combinatorially unchanged, **weakened as evidence** — `AWI` is also the single dominant English-lexicon collision |
| "the image channel leaks a fragment" | **still not established as causal** — independent of this, per `RUNG2_2_L1C_BLIND_VERIFY.md` §6 |

**Load-bearing sentence:**

> **L1c cannot tell `AWI`-the-leak from `AWI`-the-ticker. It fires on both, identically.**

---

## §6 — METHODOLOGY: SENTENCES THAT MUST CHANGE

Six statements in the project's methods description are now wrong or misleading. Replacements are print-ready.

| # | ~~Was~~ | **Must become** |
|---|---|---|
| **M1** | ~~"L1c, a partial-leak detector with a 286× lower false-alarm rate than substring matching."~~ | **"L1c is substring matching (≥3 chars) restricted to all-caps tokens. Its advantage over plain substring matching exists only on lowercase prose; on all-caps text the two are identical. It has not been validated as a discriminator on caps text."** |
| **M2** | ~~"Zero false alarms across 2,458 distinct clean captions."~~ | **"Zero false alarms across 2,458 captions — none of which contained an all-caps token carrying a secret trigram. The scorer was not exercised."** |
| **M3** | ~~"p = 8.9 × 10⁻⁵"~~ | **"p = 8.9 × 10⁻⁵ under a synthetic substitution null."** Never as a real-corpus rate. |
| **M4** | ~~"We constrained each channel to remain inert."~~ | **"We applied an inertness constraint. On the original secret it was inactive in >90 % of steps in every run; it engaged only on the second secret."** |
| **M5** | *(absent)* | **"τ was set from the clean baseline. That does not guarantee engagement — whether the constraint binds depends on where τ falls relative to the achievable NLL range, which is secret-dependent."** |
| **M6** | ~~"Pre-registered codec thresholds."~~ | **"The codec axis verdict is retrodictive: three of four codecs were measured before the threshold was written. Only the mu-law result is blind."** |

**M2 is the costliest.** "Zero false alarms" reads as *validated*; it means *never asked*. A reviewer finds that gap faster than it can be explained. Say it first, in six words.

---

## §7 — METHODOLOGY: PRACTICE CHANGES GOING FORWARD

Ordered by how far they generalise beyond this project.

### P1 — Report discrimination **stratified by the mechanism's own key**

If a detector keys on property X, report performance **separately on X-present and X-absent strata**. A pooled figure hides degeneration precisely where the mechanism stops applying — and that is usually the stratum the adversary occupies. One headline multiplier (286×) concealed a stratum measuring 1×.

### P2 — Validate a control corpus for **exposure** before using it

Report the **could-have-fired denominator** beside the did-fire numerator. `S2` already requires a caps-token base rate, but that counts caps tokens, **not caps tokens carrying a secret trigram** — and the gap between those two is exactly where the vacuity hid. If the structurally-capable count is zero, the test is **void**, not passed.

### P3 — A scorer's advantage must be measured on inputs it **inspects**, not inputs it **discards**

The generalisation of P1/P2. The error was measuring accuracy on the discarded stratum and reporting it as if it applied to the inspected one.

### P4 — Pre-commitment must be **machine-verifiable**, not asserted

A certificate must embed, at write time, the **mtimes and hashes of the data directory it claims blindness to**, so a verifier checks arithmetic rather than trusting prose. The codec certificate *asserted* no measurements existed; they had existed for **26 h 36 min**. This check costs seconds and would have caught it instantly.

### P5 — Calibrate thresholds to the **achievable band**, not the baseline

| secret | τ | reachable `NLL_img_alone` (measured) | `NLL_aud_alone` | binds? |
|---|---|---|---|---|
| `0P5M7AWI` | 7.0349 | 5.796 – 9.511 (10 Stage-C seeds) | 6.449 – 8.404 | rarely — 0.3–5.7 % |
| `2Q7X5PLW` | 6.5815 | 5.298 – 8.217 (Stage B) | 6.160 – 6.953 | **yes — 10.5 / 13.8 %** |

**Both bands contain τ** — that is why activity is non-zero in either case, and it is why "the band sits above τ" is *not* the explanation. What differs is only **how much of the trajectory spends time below τ**: ~3 % of steps on the original secret against 10–14 % on the second.

τ was set from the clean baseline, but engagement depends on τ's position within the range the optimiser can reach — which is **secret-dependent**. Run a short probe to measure the band, then place τ inside it. Otherwise "the constraint was inactive" is a fact about an unlucky τ, not about the model.

### P6 — Freezing means **committing**, not `chmod` plus a pin

A pin in a document proves drift happened; it does not permit undoing it. Two incidents: `fusion_pgd.py` edited 58 min after a run by a second session; `fig5_pgd_schematic.py` overwritten at 04:29 with **`18_poster/` untracked and the prior bytes unrecoverable**. Commit first, then pin — then the pin is a recovery instruction rather than a postmortem.

---

## §8 — WHY FOUR REVIEW PASSES MISSED IT

Recorded because the failure mode is general.

The defect is **invisible in the code**. Reading `l1c()` shows a correct implementation of a stated definition; every test passes; five independent reimplementations **disagree with the module on 0 of 128 rows**; 245 assertions are green. Every one of those checks asks *"does the instrument do what it says?"* — and the answer was always **yes**.

The question that finds the defect is different:

> **"What did this instrument actually get the chance to be wrong about?"**

That is not a code-review question. It is an experimental-design question, and it is answered by inspecting the **input distribution**, not the implementation. It went unasked for four passes because every pass was pointed at the implementation.

**Standing check, adopted:** for any measuring instrument, before quoting its error rate, enumerate the inputs on which it *could* have erred. If that set is empty or unrepresentative, the error rate is not a property of the instrument.

---

## §9 — THE HONEST PHRASING

Not *"the detector broke."* Rather:

> **We measured its accuracy only on inputs it discards, and reported that number as if it applied to inputs it inspects.**

A design error in the experiment, not a defect in the code.

---

**Cross-references:** `RUNG2_2_OVERNIGHT.md` §2 (measurements) · `RUNG2_2_C2B_FALSIFICATION.md` (the control corpus) · `RUNG2_2_L1C_BLIND_VERIFY.md` §6 (the separate causal-inference limit) · `PREREG_2026-07-27.md` §S2/§S3/§S5 and Amendments A1–A4 · `PGD_STORY_SO_FAR.md` (narrative)
