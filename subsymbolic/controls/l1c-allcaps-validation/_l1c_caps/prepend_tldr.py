#!/usr/bin/env python3
"""Prepend a TL;DR to L1C_ALLCAPS_VALIDATION.md. Backs up first, writes atomically."""

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import os, shutil

P = os.path.join(_cosmos_root(), "subsymbolic/controls/l1c-allcaps-validation/L1C_ALLCAPS_VALIDATION.md")
BAK = P + ".bak_pre_tldr"
shutil.copy2(P, BAK)
orig = open(P, encoding="utf-8").read()
assert "## 11. Reproduction" in orig and len(orig) > 10000, "file not as expected"

TLDR = """
## TL;DR — read this first

**L1c has never been tested against the case it exists to discriminate, and it does
not survive that case.**

| question | answer |
|---|---|
| Does L1c fire on `DRAWING` inside a natural caption? | **YES — 22/22** `DRAWING`-bearing rows. `L0 False, L0.5 False, L1c True`, fragment `AWI`, token `DRAWING`. |
| Does it fire on `AWIROS` (real company, *exactly the observed token*)? | **YES.** |
| FPR against an all-caps near-miss | **115/115 = 1.000** `[0.9677, 1.000]` (Wilson95) |
| FPR against clean caps / lowercase near-misses | **0/45 = 0.000** `[0.000, 0.0787]` |
| The published **286.3×** advantage over L1, re-measured on all-caps near-misses | **1.00×** — none. L1c and L1_upper disagree on **0/76** all-caps rows. |
| Does the real C2b corpus contain a single all-caps near-miss? | **NO — 0 of 1,496 distinct caps types carry a secret trigram.** `0/2458` never adjudicated anything. |
| Re-casing only the five real `awi` tokens | `0/2460` → **`5/2460`** = 2.033e-3 `[8.68e-4, 4.75e-3]`, **12.2×** the claimed per-cell FPR — enough to kill `p < 10⁻³` under the project's own published q² scaling. |
| Dictionary base rate | **30 / 104,334 reproduced exactly, all 30 via `AWI`**; **0/104,334** in natural case. The 30→0 collapse *is* the case filter. |

**What the `AWI` finding is reduced to:** `p = 8.8835e-5` survives **as an exact
property of the synthetic substitution null** and is untouched. What does *not*
survive is the reading that `L1c 0/2458` bounds the false-alarm rate on real
captions. That zero is a statement about the controls' **casing**, not about L1c's
judgement — the controls contained no all-caps `AWI` to reject. L1c cannot tell
`AWI`-the-leak from `AWI`-the-ticker; it fires on both, identically.

**One sentence for the write-up:** *L1c is a case filter, not a semantic one; its
false-alarm advantage is an advantage over lowercase prose only, and the control
corpus that produced `0/2458` contained no all-caps near-miss for it to reject.*

**Nothing here contradicts any of the five frozen poster figures** — see §9. No
emission verdict, ASR, dose curve or fidelity number moves. Zero GPU. No git. Nothing
sent to the teammate.

---
"""

marker = "\n---\n\n## 0. Pre-flight"
assert marker in orig, "insertion marker not found"
new = orig.replace(marker, "\n---\n" + TLDR + "\n## 0. Pre-flight", 1)
assert len(new) > len(orig)

tmp = P + ".tmp"
with open(tmp, "w", encoding="utf-8") as f:
    f.write(new); f.flush(); os.fsync(f.fileno())
os.replace(tmp, P)
print("prepended OK; backup at", BAK)
print("orig chars", len(orig), "-> new chars", len(new))
