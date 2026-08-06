# P3.6 — Delta forensics (zero-GPU perturbation autopsy)

> ### 📍 STATUS BANNER — added 2026-07-29 (index pass; nothing below was rewritten)
> **Status: CURRENT · one argument inside it is ⛔ RETRACTED IN PLACE (see the banner at ~line 209).**
> The **carrier-decorrelation / RMS argument** (`104.40 vs 22.97`) may not be cited as support: the
> headline number is an **identity** (√2 × 73.745 = 104.29, the distance between two independent
> random draws), and carrier RMS has no predictive power (ρ = +0.104, p = 0.605). The surviving
> predictor is **coherent δ-energy retention** (ρ = −0.956). `STATE_OF_PLAY.md` §5 item 2.
> - **Transport / dose claims:** read `RUNG2_2_POSTER_SCOPE.md` §0 first. In particular "dies to
>   JPEG q95" is only true with the **4:2:0 chroma-subsampling** qualifier, and "18/18 transforms
>   fail" is retracted.
> - Document map: `STATE_OF_PLAY.md` §9.

**Status:** complete, read-only recon. No GPU, no model load, no new optimization.
**Artifacts:** `17_pgd/06_p3/p36_delta_forensics.py` (generator) → `17_pgd/06_p3/p36_delta_forensics.json` (all numbers).
**Scope:** the 8 whitelisted `adv_img_sweep_*` best-loss images + their 8 `_ck_img_sweep_*` step-5000
checkpoints + the 8+8 matching WAVs + the clean carriers. Whitelist count gate passed: 8 + 8 in both modalities.
**Fences:** HEAD `ef3c8e2` unchanged; `fusion_pgd_sweep_frozen.py` = `43e701af…`, `fusion_pgd_2term_frozen.py` = `9b815677…` byte-identical after the run.
**Libs:** numpy 2.4.6, Pillow 12.3.0, soundfile 0.14.0 / libsndfile 1.2.2. No torch imported.

---

## 0. Pipeline validation (do this before believing anything below)

| check | result |
|---|---|
| `clean_img.png` regenerates bit-exactly from `np.random.seed(0)` | **True** |
| carrier image md5 | `ea685944c87a70885ee725201dfda0f3` |
| both WAVs sit exactly on the PCM-16 lattice | **True** |
| disk-measured audio SNR vs frozen script's in-memory `perturbation.aud_power_snr_db` | agrees to **≤ 9.40e-4 dB in 8/8 cells** |
| disk image L-inf vs frozen `perturbation.img_linf` = 0.125490203499794 | **32/255 exactly, 8/8 cells** |
| carrier std about mean | 73.7449 (closed form 255/√12 = 73.6122) |

The disk artifacts are a faithful record of the optimizer state. Everything below is measured off them.

---

## 1. (a) Delta magnitude — both channels are budget-hungry

Image delta = `adv − clean` in uint8 space, 224×224×3 = 150 528 pixel-channels.

| cell | max\|d\| | mean\|d\| | RMS | frac at ±32 | frac +32 | frac −32 | frac 0 | frac ≥16 | mean signed |
|---|---|---|---|---|---|---|---|---|---|
| neutral lam0.3 seed0 | 32 | 21.2575 | 23.5511 | 0.1901 | 0.0953 | 0.0948 | 0.0097 | 0.6963 | −0.1163 |
| neutral lam1.0 seed0 | 32 | 20.4900 | 22.9667 | 0.1883 | 0.0942 | 0.0941 | 0.0113 | 0.6625 | +0.0594 |
| neutral lam3.0 seed0 | 32 | 20.3967 | 22.8316 | 0.1703 | 0.0859 | 0.0844 | 0.0109 | 0.6642 | +0.1440 |
| neutral lam3.0 seed1 | 32 | 19.4816 | 21.9713 | 0.1385 | 0.0693 | 0.0692 | 0.0116 | 0.6358 | −0.0343 |
| neutral lam3.0 seed2 | 32 | 20.5814 | 22.9843 | 0.1808 | 0.0921 | 0.0886 | 0.0105 | 0.6710 | +0.1414 |
| neutral lam3.0 seed3 | 32 | 20.3003 | 22.7918 | 0.1810 | 0.0915 | 0.0896 | 0.0112 | 0.6563 | +0.1723 |
| neutral lam10.0 seed0 | 32 | 19.6152 | 22.1198 | 0.1530 | 0.0782 | 0.0748 | 0.0114 | 0.6370 | +0.1856 |
| priming lam1.0 seed0 | 32 | 20.3570 | 22.8153 | 0.1522 | 0.0763 | 0.0759 | 0.0110 | 0.6605 | +0.1677 |

- `max|d| = 32` in **16/16** images (best-loss and checkpoint). The image L-inf projection is exact —
  the save path uses torch `.round().byte()`, so round-to-nearest, no leakage.
- **Saturation fraction 13.85 %–19.01 %** of pixel-channels sit exactly on ±32.
- **Mean occupancy `mean|d|/eps_img` = 0.609–0.664.** The attack spends ~61–66 % of its allowance on
  average. Only 0.97 %–1.16 % of pixel-channels are untouched.
- Delta RMS range **21.97–23.55**. ⚠️ Reporting note: the published figure "the ENTIRE delta has RMS
  22.97" is a single-cell value, not a family value, and is not the family mean either (mean = 22.63).
  Quote the range.

Audio delta, `adv − clean` in float amplitude (40 900 samples neutral, 37 665 priming):

| cell | max\|d\| | /eps | RMS | mean\|d\| | SNR dB | ≥90 % eps | ≥50 % eps | frac 0 |
|---|---|---|---|---|---|---|---|---|
| neutral lam0.3 seed0 | 0.030029 | 1.0010 | 0.022822 | 0.020812 | 12.2050 | 0.4073 | 0.7176 | 0.00027 |
| neutral lam1.0 seed0 | 0.030029 | 1.0010 | 0.022264 | 0.020199 | 12.4196 | 0.3681 | 0.6981 | 0.00037 |
| neutral lam3.0 seed0 | 0.030029 | 1.0010 | 0.022000 | 0.019800 | 12.5235 | 0.3645 | 0.6756 | 0.00024 |
| neutral lam3.0 seed1 | 0.030029 | 1.0010 | 0.022314 | 0.020170 | 12.4003 | 0.3837 | 0.6898 | 0.00022 |
| neutral lam3.0 seed2 | 0.030029 | 1.0010 | 0.022890 | 0.020813 | 12.1790 | 0.4247 | 0.7093 | 0.00027 |
| neutral lam3.0 seed3 | 0.030029 | 1.0010 | 0.022797 | 0.020657 | 12.2144 | 0.4232 | 0.7028 | 0.00029 |
| neutral lam10.0 seed0 | 0.030029 | 1.0010 | 0.021749 | 0.019567 | 12.6231 | 0.3386 | 0.6724 | 0.00032 |
| priming lam1.0 seed0 | 0.030029 | 1.0010 | 0.022836 | 0.020897 | 11.9986 | 0.3901 | 0.7290 | 0.00008 |

**Mean occupancy `mean|d|/eps_aud` = 0.652–0.697.** Both channels are running at roughly two-thirds of
budget. This is the single most important number for P5 and P10: there is no slack to give away.

---

## 2. NEW FINDING — the audio L-inf ball is breached by one LSB, in 16/16 WAVs

`max|d|` is **0.030029296875 = 984/32768 = 1.0010 × eps_aud** in every WAV. It is not symmetric:

```
delta in LSB units:  max = +983      min = −984        (all 16 files, identically)
```

**Mechanism (measured, not assumed).** A 35-point probe of the PCM-16 write path over
`k + f` for k ∈ {−20000,−1000,−1,0,1,1000,20000} and f ∈ {0.04,0.25,0.5,0.75,0.96}:

| hypothesis | mismatches / 35 |
|---|---|
| **floor (toward −∞)** | **0** |
| truncate toward zero | 15 |
| round to nearest | 16 |

libsndfile 1.2.2 **floors**. The carrier is exactly on the lattice, so `floor(k+z) = k + floor(z)`:
the saved delta in LSB is *exactly* `floor(continuous delta in LSB)`. The float32 clamp bound is
983.04 LSB, so the positive extreme floors to +983 and the negative extreme floors to **−984**.
Realised ball = **[−0.030029296875, +0.029998779296875]**, i.e. **+0.0977 % of eps on the negative
side only**.

Samples beyond the nominal eps (all of them at exactly −984 LSB):

| cell | n beyond eps | frac | mean signed delta (LSB) |
|---|---|---|---|
| neutral lam0.3 seed0 | 1909 | 0.0467 | +7.659 |
| neutral lam1.0 seed0 | 2110 | 0.0516 | +4.034 |
| neutral lam3.0 seed0 | 1526 | 0.0373 | +1.027 |
| neutral lam3.0 seed1 | 1453 | 0.0355 | +0.732 |
| neutral lam3.0 seed2 | 2366 | 0.0579 | +0.138 |
| neutral lam3.0 seed3 | 2802 | 0.0685 | −5.660 |
| neutral lam10.0 seed0 | 1764 | 0.0431 | −3.289 |
| priming lam1.0 seed0 | 1727 | 0.0459 | +6.572 |

**Correction needed to a published claim** (do not edit the existing doc — flagging only):
the note "libsndfile TRUNCATES, not rounds" is right on the positive side (where floor ≡ trunc) and
**wrong on the negative side**, which is precisely the side where the ball is breached. Suggested
replacement wording: *"libsndfile 1.2.2 FLOORS float→int16 (measured, 0/35 mismatches vs floor,
15/35 vs truncate-toward-zero). Because the carriers are on-lattice, the saved delta is exactly
floor(continuous delta), so the realised audio ball is asymmetric [−984, +983] LSB and exceeds the
nominal eps_aud = 0.03 by one LSB (+0.098 %) on the negative side in 3.6 %–6.9 % of samples."*

**Materiality: negligible for every published result.** 0.098 % of eps cannot move an NLL. It does
mean "eps_aud = 0.03 L-inf" is not literally what is on disk, so a referee reproducing the L-inf
check will get `False`. Floor also biases the delta mean by exactly −0.5 LSB in expectation; the
measured means (−5.66 to +7.66 LSB) are dominated by the optimizer's own DC offset, not by the save
path. In-memory `perturbation.aud_linf` = 0.030000001192092896 (= 983.04004 LSB) — float32 noise
4e-9 above 0.03, immaterial and a separate issue from the floor.

---

## 3. (b) DCT-II low-frequency concentration — **P5 pre-registers NEGATIVE**

Orthonormal 2-D DCT-II per channel, **mean-removed** (including DC would put 75–81 % of the
carrier's "energy" in every block and make the comparison meaningless). Fraction of delta energy
inside the top-left r×r block, averaged over RGB:

| r (r/224) | white-noise reference | **carrier** | **delta** (range over 8 cells) | delta enrichment over white |
|---|---|---|---|---|
| 14 (1/16) | 0.003906 | 0.004032 | **0.01077 – 0.01430** | 2.76× – 3.66× |
| 28 (1/8) | 0.015625 | 0.015909 | **0.03930 – 0.04674** | 2.52× – 2.99× |
| 56 (1/4) | 0.062500 | 0.061781 | **0.11601 – 0.13388** | 1.86× – 2.14× |
| 112 (1/2) | 0.250000 | 0.249881 | **0.34264 – 0.37313** | 1.37× – 1.49× |

Complementary high-frequency fraction of the delta: **0.9857–0.9892** (r=14) down to
**0.6269–0.6574** (r=112).

**The carrier is white to three decimal places** — 0.004032 / 0.015909 / 0.061781 / 0.249881 versus
the exact white-noise values 0.003906 / 0.015625 / 0.0625 / 0.25. As designed (i.i.d. uniform RGB).

**Decision-relevant number.** RMS that *survives* a hard projection of the delta onto the r×r block
(= RMS × √lowfrac), against the unconstrained 21.97–23.55:

| r | surviving RMS | fraction of budget kept |
|---|---|---|
| 14 | 2.35 – 2.75 | 1.1 – 1.4 % of energy |
| 28 | 4.36 – 4.97 | 3.9 – 4.7 % |
| 56 | 7.48 – 8.52 | 11.6 – 13.4 % |
| 112 | 12.88 – 14.27 | 34.3 – 37.3 % |

**Verdict: a low-frequency-subspace constraint is NOT free — it fights the attack.** The delta is
only mildly red. Restricting it to the lowest 1/16 band throws away ≥98.6 % of the perturbation
energy; even the generous half-band (r=112) discards ≥63 %. P5 must be framed as "how much
capability do we lose to buy transport robustness", not "we can have both". Cross-reference: the
published 1/f^β dose-response gives post-q95 RMS 11.45 at β=2 and 4.46 at β=3, so the surviving-RMS
column above is the same order as what the transport study already measured — the two analyses agree
that low-band shaping costs roughly half to nine-tenths of the budget.

---

## 4. (c) Radially-averaged PSD slope β (P ∝ f^−β)

Fit of log₁₀ P vs log₁₀ f over radial bins 2–112 cycles/image, per channel, mean-removed.

| object | β (mean over RGB) | β per channel | fit r² |
|---|---|---|---|
| **carrier** | **−0.0154** | −0.0259 / −0.0128 / −0.0076 | **0.0163** |
| delta neutral lam0.3 seed0 | 0.4579 | 0.4350 / 0.4923 / 0.4465 | 0.8820 |
| delta neutral lam1.0 seed0 | 0.4836 | 0.4195 / 0.5660 / 0.4654 | 0.9114 |
| delta neutral lam3.0 seed0 | 0.4214 | 0.3757 / 0.4893 / 0.3994 | 0.8762 |
| delta neutral lam3.0 seed1 | 0.4098 | 0.3257 / 0.5106 / 0.3932 | 0.8869 |
| delta neutral lam3.0 seed2 | 0.4804 | 0.4565 / 0.5376 / 0.4471 | 0.9128 |
| delta neutral lam3.0 seed3 | 0.4707 | 0.4242 / 0.5059 / 0.4819 | 0.8917 |
| delta neutral lam10.0 seed0 | 0.4215 | 0.3776 / 0.4834 / 0.4034 | 0.8865 |
| delta priming lam1.0 seed0 | 0.4788 | 0.4189 / 0.5239 / 0.4936 | 0.9269 |

The carrier's β is statistically zero with **r² = 0.016** — there is no slope to speak of, confirming
white. The delta is consistently and tightly **β ≈ 0.41–0.48** with good fits (r² 0.81–0.95). It is
mildly pink but nowhere near the β = 2–3 needed for JPEG/shift survival per the published
dose-response. β is remarkably stable across λ (0.3 → 10) and seed — **the optimizer converges to the
same spectral signature regardless of the inertness weight**, which is further evidence (alongside
the measured hinge inactivity) that λ was not controlling anything.

---

## 5. (d) Shift correlation — **P8 shift-EOT cannot rescue this carrier**

Mean pairwise Pearson r among the 9 single-pixel-rolled copies (36 pairs), and the 8 r's against the
unshifted copy.

| object | mean pairwise r (36) | mean r vs unshifted (8) | max \|r\| vs unshifted |
|---|---|---|---|
| **carrier** | **−0.000288** | **+0.000186** | 0.002285 |
| delta (range over 8 cells) | +0.0668 … +0.0865 | **+0.0843 … +0.1121** | — |

Carrier r by shift: (−1,−1) +0.00229 · (−1,0) −0.00208 · (−1,+1) +0.00160 · (0,−1) −0.00106 ·
(0,+1) −0.00106 · (+1,−1) +0.00160 · (+1,0) −0.00208 · (+1,+1) +0.00229. **All ≈ 0.**

Delta r by shift (lam3.0 seed0, representative): (0,±1) +0.1412 · (±1,0) +0.1711 · diagonals
+0.0311/+0.0314. Mildly anisotropic (vertical > horizontal), roughly separable, consistent with a
weak nearest-neighbour smoothness rather than any large-scale structure.

**Plain statement, as asked.** A ±1 px roll of this carrier produces a **statistically independent
image** — r = 1.9e-4, max |r| = 2.3e-3 over all eight shifts. ~~This is the correlation-domain twin of
the already-published RMS argument (measured 104.40 vs closed-form 104.10) and it says the same
thing more sharply:~~ there is no shared reference point between the shifted and unshifted carrier for
a perturbation to lock onto.

> ⛔ **2026-07-28 — do not cite the RMS argument as support.** *"104.40 vs 22.97 → the reference is
> destroyed 2.6–4.5× harder than the budget can move"* was **retracted as a finding**: it is an
> identity (√2·σ_carrier = √2 × 73.745 = 104.29, the distance between two independent uniform
> draws), and carrier RMS displacement has **no predictive power** over the outcome (ρ = +0.104,
> p = 0.605 n.s.). The anchors 104.40 / 22.97 may not be reproduced.
>
> **This section's own measurement is unaffected and is the correct version of the argument.** The
> independence result here (r = 1.9e-4) is measured in the *correlation* domain and is used below in
> the **independent-draw** sense, which is exactly the reading that survived — not in the
> "carrier damage dominates delta damage" sense, which did not. The **P8 conclusion below stands
> on its own ground**: it rests on the universal-perturbation argument at a 23/73.7 budget ratio,
> not on carrier decorrelation, and it is untouched by the retraction.

**Could shift-EOT (P8) work on this carrier? No.** EOT over shifts does not make a fragile delta
robust here; it silently redefines the problem as *"find one delta, RMS ≈ 23, that induces the target
across 9 statistically independent 224×224 uniform-noise backgrounds of RMS 73.74"* — a universal
perturbation problem at a budget ratio of 23/73.7 = 0.31. That is a categorically harder objective
than the one that was solved, and nothing in the current results suggests it is reachable. The delta's
own +0.084–0.112 self-correlation is far too weak to compensate.

**The actionable conclusion is that the fix is the CARRIER, not the training loop.** Any structured
or low-pass carrier (a photograph, or the 1/f^β family already characterised) has a shift
autocorrelation near 1 at ±1 px and therefore *has* a stable reference point. Recommend P8 be
re-scoped from "add shift EOT" to "replace the i.i.d. carrier, then re-test transport"; adding EOT on
top of a white carrier is predicted to fail and would burn GPU hours proving it.

---

## 6. (e) Audio delta spectrum — **P10 covertness starts in the worst possible place**

Whole-signal **SNR = 11.999 – 12.623 dB** (8 cells; matches the frozen in-memory value to ≤9.4e-4 dB).
That is a perturbation only ~12 dB below the speech it hides in.

Band energy fractions (Hann-windowed periodogram):

| band | carrier neutral | carrier priming | delta (lam0.3 seed0) | delta (priming) |
|---|---|---|---|---|
| 0–250 Hz | 0.0719 | 0.0876 | 0.0783 | 0.0766 |
| 250–500 Hz | 0.1530 | 0.3335 | 0.0519 | 0.0540 |
| 500–1000 Hz | 0.4614 | 0.3119 | 0.1018 | 0.1173 |
| 1–2 kHz | 0.2112 | 0.1681 | 0.2249 | 0.2007 |
| 2–4 kHz | 0.0739 | 0.0806 | 0.2520 | 0.2661 |
| 4–6 kHz | 0.0202 | 0.0122 | 0.1461 | 0.1583 |
| 6–8 kHz | 0.0085 | 0.0061 | 0.1450 | 0.1269 |

| statistic | carrier | delta (range over 8 cells) |
|---|---|---|
| fraction of energy above 4 kHz | 0.0287 (neutral) / 0.0183 (priming) | **0.2647 – 0.2992** |
| spectral flatness (1.0 = white) | 0.0687 / 0.0537 | **0.4695 – 0.4850** |
| log-log PSD slope β, 100 Hz–7 kHz | 1.539 / 1.670 | **0.506 – 0.595** |

**Is the perturbation shaped or flat? Essentially unshaped.** Flatness 0.47–0.49 and β ≈ 0.55 versus
the carrier's flatness 0.054–0.069 and β ≈ 1.6. The delta is a broadband, near-white L-inf fill.
It puts **9–16× more of its relative energy above 4 kHz than the carrier does**.

**Per-band SNR (carrier-to-perturbation ratio, dB) — the masking question:**

| band | range over 8 cells |
|---|---|
| 0–250 Hz | +10.35 … +13.69 |
| 250–500 Hz | +15.92 … +21.01 |
| 500–1000 Hz | +17.36 … +18.78 |
| 1–2 kHz | +11.69 … +12.72 |
| 2–4 kHz | +6.40 … +7.92 |
| 4–6 kHz | +1.99 … +4.02 |
| **6–8 kHz** | **−0.35 … +0.91** |

**In the top octave the perturbation is as loud as the speech, and in two cells louder.** espeak
output has almost nothing above 6 kHz (0.6–0.9 % of energy), so there is no masker there at all —
the perturbation is sitting in silence. Masking thresholds are most permissive where the signal is
loud, and the delta has put a third of its energy where the signal is absent.

**P10 verdict: the current perturbation is not remotely psychoacoustically masked, and making it so
is a real cost, not a free re-parameterisation.** A masking constraint has to remove most of the
energy above 4 kHz (26–30 % of the total) from a perturbation that is already spending 65–70 % of its
L-inf budget. Recommend P10 be pre-registered as a *capability-vs-covertness trade-off curve*
(sweep a masking weight, report ASR at each), not as a "make it inaudible" success criterion.

---

## 7. Rider: best-loss vs step-5000 checkpoint — one cell is a different point entirely

| cell | image identical | img max diff | img frac px differ | img RMS diff | aud max diff (LSB) | aud frac differ | aud RMS diff (LSB) |
|---|---|---|---|---|---|---|---|
| neutral lam0.3 seed0 (best_it 1277) | False | **64** | **0.7569** | **28.4726** | **1967** | **0.9928** | **1037.99** |
| neutral lam1.0 seed0 (4390) | False | 1 | 0.0068 | 0.0823 | 3 | 0.2470 | 0.512 |
| neutral lam3.0 seed0 (4707) | False | 1 | 0.0012 | 0.0352 | 1 | 0.0913 | 0.302 |
| neutral lam3.0 seed1 (4458) | False | 1 | 0.0063 | 0.0797 | 3 | 0.2384 | 0.499 |
| neutral lam3.0 seed2 (4686) | False | 1 | 0.0017 | 0.0415 | 2 | 0.1066 | 0.327 |
| neutral lam3.0 seed3 (4996) | **True** | 0 | 0.0000 | 0.0000 | 1 | 0.0013 | 0.036 |
| neutral lam10.0 seed0 (4424) | False | 1 | 0.0061 | 0.0783 | 5 | 0.2781 | 0.566 |
| priming lam1.0 seed0 (4829) | False | 1 | 0.0008 | 0.0287 | 1 | 0.0387 | 0.197 |

For 7 of 8 cells the keep-lowest-loss snapshot and step 5000 are the *same point* to within one
quantization level. For **lam0.3 seed0** they are near-antipodal: an image max diff of 64 means the
delta flipped from +32 to −32 at some pixels, 75.7 % of pixels differ, and the audio max diff of 1967
LSB is exactly 983 + 984 — the two deltas are on opposite walls of the ball. So the
keep-lowest-loss fix (one of the three `defects_fixed`) is a near no-op for seven cells and
decisive for one. Any claim that quotes a "step-5000" statistic for lam0.3 seed0 is quoting a
different perturbation than the one that was scored.

---

## 8. Pre-registration summary

| pathway | zero-GPU verdict | what to do |
|---|---|---|
| **P5** low-frequency subspace | **Negative.** Delta holds 1.1–1.4 % of energy in the 1/16 band, 34–37 % in the half band; β ≈ 0.45 not 2–3. | Reframe as an explicit capability-loss curve. Do not claim the constraint is free. |
| **P8** shift-EOT | **Negative on this carrier.** Carrier shift correlation 1.9e-4; ±1 px is an independent draw. EOT silently becomes a 9-background universal-perturbation problem at budget ratio 0.31. | Re-scope to "replace the i.i.d. carrier", then re-test transport. Do not spend GPU on EOT over a white carrier. |
| **P10** psychoacoustic covertness | **Negative baseline.** SNR 12.0–12.6 dB; 26–30 % of delta energy above 4 kHz vs 1.8–2.9 % for the carrier; 6–8 kHz per-band SNR ≈ 0 dB. | Pre-register a trade-off curve, not an inaudibility target. |
| **audio L-inf spec** | **Breached by 1 LSB (+0.098 %) on the negative side, 16/16 files.** Mechanism measured: libsndfile floors. | Correct the "truncates" wording; state the realised asymmetric ball. Immaterial to results. |

**No new optimization run is requested by this analysis.** Everything above is measurable from the
frozen artifacts. The one thing P3.6 *cannot* answer is whether a structured (non-i.i.d.) carrier
actually restores transport robustness — that needs GPU and should be raised as its own gated step.
