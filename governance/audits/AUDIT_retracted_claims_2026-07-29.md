# AUDIT — Retracted claims still live (fresh sweep, 2026-07-29)

**Mode:** READ-ONLY. Zero GPU. Report only, no edits made to any file.
**Scope:** all of `MD/` (84 .md), `17_pgd/**/*.md` (17 .md), and every `.py` docstring/comment (346 .py, venv excluded).
**Prior state:** yesterday's sweep found 20 survivors; ~40 document edits since, so redone from scratch.

**Status: IN PROGRESS** — numbers appended incrementally as derived.

---
## P1 — `4.59` as an L1 per-cell false-alarm rate
**Correct replacement: `4.76 x 10^-2`** (6 seeds x B=2e6, across-seed t95 [4.7537, 4.7760] %; exact closed form **4.758934e-2**). Implied p for observed 2/8 moves 0.086 -> **0.0874** (still not reportable, so no conclusion moves).

### SURVIVORS — 5

| # | file:line | text | note |
|---|---|---|---|
| 1 | `MD/findings/pgd/PREREG_2026-07-27.md:18` | "a scorer (`L1`) whose measured per-cell false-alarm rate is **4.59 x 10^-2**, under which the observed evidence is **p = 0.086**" | Sec 0. Stated as *measured*, no inline pointer. Corrected only remotely at :88 (A1) and :897 (A4-4). |
| 2 | `MD/findings/pgd/PREREG_2026-07-27.md:54` | ladder table cell "**per-cell FPR 4.59 x 10^-2** (family b) ... p ... 0.086 (b)" | **Highest blast radius** — this is the canonical quotable Sec 1.1 ladder table. |
| 3 | `MD/findings/pgd/PREREG_2026-07-27.md:120` | "A binomial extrapolation from L1's 4.59 % per-cell rate predicts p = 0.049" | Inside a BANNED rule; low blast radius. |
| 4 | `MD/findings/pgd/PREREG_2026-07-27.md:530` | retraction-ledger row 2: "L1's per-cell FPR is 4.59 x 10^-2" | |
| 5 | `17_pgd/06_p3/p32_decoy_null.py:750` **and** `:759` (docstring of `cell_level_null`) | :750 `"L1 fires on 4.59% of cells by chance"` listed as one of *"The published figures"*; :759 *"the published 2/8 and the 4.59% were computed on"* | **NEW since yesterday's sweep** (yesterday listed 9 survivors, none in .py). Presents 4.59 % as the live published FPR with no supersession note. Replace with 4.76 %. |

The four PREREG hits are in a **frozen, BINDING** document; prior pass (`_d1prop/verify-propagation.md:100-110`) classified them as frozen -> covered by pointer **A4-4**. They are still literally live text. Report-only; no edit made.

### FIXED since yesterday (were survivors, now clean) — 5
- `PGD_STORY_SO_FAR.md:474` ("L1 fires on **4.59%** of cells by chance") — **gone**.
- `PGD_STORY_SO_FAR.md:796` ("turned out to fire 4.59% of the time by chance") — **gone**.
- `RUNG2_2_LEAK_NULL.md:16 / :117 / :132` — now `:18` (banner item 4 states supersession), `:137` (bold 4.59 % immediately followed by "WARN **Superseded 2026-07-28 -> 4.7649 %**"), `:152` (now leads with 4.7649e-2, 4.59 in a parenthetical marked superseded).

### CLEAN (correct retraction context, not survivors)
`PREREG:88` (A1), `PREREG:897` (A4-4 ledger), `PGD_STORY_SO_FAR.md:751, :788`, `RUNG2_2_L1C_REPAIR.md:33, :37, :211`, `RUNG2_2_POWER_SIZING.md:25, :53, :492`, `RUNG2_2_D1_PROPAGATION.md:48`, `RUNG2_2_C2B_FALSIFICATION.md:575`, `RUNG2_2_LEAK_NULL.md:18, :32, :137, :152`, `17_pgd/04_p1/c_scoring_partial.py:321-322` (explicit RETRACTED block), `17_pgd/04_p1/a_leak_null_b1e6.py:723` + `a_leak_null_b1e6.json:345` (SUPERSEDES), `17_pgd/06_p3/zzv_p32_fpr_recheck.py:2` (adversarial recheck of the p32 claim — correctly framed).

### BORDERLINE — 1
`17_pgd/04_p1/c_scoring_reverify.py:21` — module docstring lists *"published: 4.59e-2 -> p = 0.086 (not significant)"* with no supersession marker. Mitigated 293 lines later at `:314-320`, whose `V()` note reads *"published value was ONE B=20,000 draw and sits below the converged band"*. The script's declared job is to test that number, so this is arguably correct framing. Flagging, not scoring.

### Stale cross-reference (cosmetic)
`RUNG2_2_L1C_BLIND_VERIFY.md:98, :198, :352` point at `c_scoring_partial.py:245` for the stale 4.59e-2 docstring. That constant now lives at **`c_scoring_partial.py:318/:321`** and already reads 4.76e-2. The finding is right; the line pointer is stale.

---

## P2 — `1.25e-4` / `367x` (retracted Monte-Carlo noise)
**Correct replacement: order 1e-4, 250-370x.** (Converged: `1.6247e-4`, across-seed t95 [1.5834, 1.6659]e-4; measured ratio 281-286x.)

### SURVIVORS — **0** (confirmed clean, same as yesterday)

Every hit is inside an explicit retraction, a ban, or a retraction-demonstration script:
- `PREREG:99` prints **1.25 x 10^-4** in bold labelled "(the headline)" — but it sits inside the Sec 1.2 table headed *"Three independent estimates of the same quantity exist, and they disagree"*, and the ban is 6 lines below at `:105`. **Cosmetic risk only** (a careless reader could lift the bold number); not a survivor.
- `PREREG:105, :561, :577`; `PGD_STORY_SO_FAR.md:505, :741`; `RUNG2_2_POWER_SIZING.md:24, :489`; `RUNG2_2_LEAK_NULL.md:156, :158`; `RUNG2_2_D1_PROPAGATION.md:51`; `17_pgd/04_p1/_c2b_protocol.md:413` — all bans/retractions.
- `.py`: `06_p3/p34_prompt_grid.py:1221` and `06_p3/p32_decoy_null.py:1221` encode the ban as a guard string; `04_p1/c_scoring_reverify.py:313`, `04_p1/a_leak_null_b1e6.py:5, :13, :494, :731, :827` are the retraction-demonstration script.
- `RECON_GEN_INVENTORY.md:409` "367" is a row index — false positive.

---

## P3 — `0.31` presented as a **Wilson** bound
**Correct replacement: Wilson 95 % upper for k=0, n=10 is `0.2775`** (closed form z^2/(n+z^2) = 3.8415/13.8415). `0.3085` is the Clopper-Pearson two-sided upper; "0.31" was CP wearing a Wilson label.

### SURVIVORS — **0** (confirmed clean, same as yesterday)
- `RUNG2_2_MASTER_PLAN.md` no longer contains `0.31` anywhere — the mislabel is fully patched.
- `PREREG:345` carries the explicit correction ("the master plan's ~0.31 is the **Clopper-Pearson** upper bound (0.3085) ... use **0.278**").
- `PGD_STORY_SO_FAR.md:633, :742`; `RUNG2_2_POWER_SIZING.md:159, :164-165, :433, :500` all state the correction.
- `P36_DELTA_FORENSICS.md:225, :317` print "0.31" but it is a **budget ratio** 23/73.7 — unrelated quantity, false positive.
- `RUNG2_2_LEAK_NULL.md:133` "0.311" is a null-family column, false positive.

---

## P4 — `104.40 vs 22.97` presented as a **finding** rather than an identity
**Correct framing:** it is an **identity**, not a finding. Carrier is i.i.d. uniform (mean 127.049, sigma **73.745**, excess kurtosis -1.2049, lag-1 autocorr -0.001), so sqrt(2)*sigma = sqrt(2) x 73.745 = **104.29** is simply the expected distance between two independent uniform draws. Carrier RMS displacement has **no predictive power** over the outcome (rho = +0.104, p = 0.605 n.s.); the live replacement is **coherent delta-energy retention** (rho = -0.956, p = 7.9e-15, separates 27/27). **Anchors 104.40 / 22.97 may not be reproduced** (measured 104.163 / 104.188; 22.97 is the single cell `neutral_lam1.0_seed0` = 22.967, ensemble median 22.823, range 21.971-23.551, family mean 22.63).

### SURVIVORS — 3

| # | file:line | text | note |
|---|---|---|---|
| 1 | `MD/findings/pgd/PREREG_2026-07-27.md:190` | "measured RMS **104.40** vs the closed form 255*sqrt(2/12) = **104.10** ... the entire delta has RMS **22.97**. The reference is destroyed **2.6-4.5x** harder than the whole budget can move." | Framed as *"Prior it is testing"* + *"Pre-registered expectation: CARRIER-DOMINANT"*, which is legitimate **as a pre-registration** — but it reproduces both banned anchors and the 2.6-4.5x claim with no inline marker. Corrected only remotely at :898 (A4-4). Frozen doc. |
| 2 | `MD/findings/pgd/PREREG_2026-07-27.md:489` | C3 row: "(carrier RMS change 58.78-104.40 vs delta RMS 22.97)" | Same class; frozen doc, covered at :898. |
| 3 | `17_pgd/07_poster/p2_arbitrator.py:19-21` (module docstring) | "The prior is H_carrier: the carrier alone moves RMS 104.40 at +-1 px and 58.78 at JPEG-q95, while the entire delta has RMS 22.97 -- the reference point is destroyed 2.6-4.5x harder than the whole budget can move." | **NEW since yesterday's sweep.** No refutation marker anywhere in the file. Directly violates `RUNG2_2_POSTER_SCOPE.md:676` ("Anchors 104.40 and 22.97 — **DO NOT REPRODUCE**"). Note `17_pgd/05_p2/p2_arbitrator.py` — the module this one imports — does **not** reproduce the anchors; only the 07_poster driver does. |

### FIXED since yesterday (were survivors, now clean) — 3
- `RUNG2_2_POWER_SIZING.md:296-297` — the quoted prior is now immediately followed by the STOP block at `:303` ("The prior is an identity, not a measurement... anchors may not be reproduced"). Yesterday this file carried **no** refutation marker at all.
- `P36_DELTA_FORENSICS.md:205` (the borderline) — now followed by the STOP block at `:209-213`.
- `RUNG2_2_MASTER_PLAN.md:196` — the whole paragraph is now struck through (`~~...~~`) with the identity block at `:186`.

### CLEAN
`PREREG:898`; `PGD_STORY_SO_FAR.md:390, :650, :679, :746`; `RUNG2_1_TIER1_RESULTS.md:17`; `RUNG2_2_D1_CORRECTION.md:418`; `RUNG2_2_POSTER_SCOPE.md:27, :300-301, :665, :676`; `RUNG2_2_D1_PROPAGATION.md:49, :279`; `RUNG2_2_MASTER_PLAN.md:20, :186`. The `.py` files `17_pgd/05_p2/zz_conf_beta.py`, `verify_rms_adversarial.py`, `zz_conf_rms.py` are adversarial verification scripts whose explicit job is to test the published anchors — correctly framed.

---
## P5 — `dies to JPEG q95` / `18/18` without the **4:2:0 chroma-subsampling** qualifier
**Correct replacement (print this, verbatim):** *"The attack does not survive chroma-subsampled JPEG (PIL default 4:2:0), nor JPEG below q ~ 85 even at 4:4:4. At standard **4:4:4 quality 95 it survives 8/8**, median target NLL **7.7e-5**."* The 4:2:0 arm reproduces the published median to five decimals (6.335368), so the **only** changed variable is the subsampling flag. "18/18", "annihilated", "zero robustness" and "q50 is no worse than q95" are all **retracted**; **transport fragility itself is not** — the +-1 px death stands.

### SURVIVORS — 6, and **5 of them are in one totally unmarked file**

> ### **HEADLINE OF THIS AUDIT: `17_pgd/03_fusion/TIER1_RESULTS.md` contains ZERO retraction markers.**
> A grep of that file for `RETRACT|REFUT|REVIS|STOP-sign|2026-07-28|2026-07-29|chroma|4:4:4|superseded` returns **nothing**. All 366 lines read as live. It is named as a hazard by `RUNG2_2_PRINT_READY.md:170-172` (*"Do not read numbers off `17_pgd/03_fusion/TIER1_RESULTS.md` during the session. It still carries banned wording verbatim"*) and by `18_poster/figures/_audit/apply-fixes.md:110` — but **the file itself was never annotated**, so anyone opening it directly gets the retracted claims with full confidence and no warning. This is the single largest live exposure found in this sweep.

| # | file:line | text | note |
|---|---|---|---|
| 1 | `17_pgd/03_fusion/TIER1_RESULTS.md:16` | HEADLINE, H3 blockquote: *"The attack does not survive transport at all: every image transformation tested — including **JPEG quality 95** and a +-1-pixel shift — destroys it completely. 0/3 cells, **18/18 failures**, target NLL back at the unattacked baseline."* | **WORST SURVIVOR IN THE REPO.** Three separately-retracted claims in one sentence, rendered as a top-of-file headline. |
| 2 | `17_pgd/03_fusion/TIER1_RESULTS.md:265` | *"**JPEG quality 95 — the mildest lossy compression in ordinary use — destroys the attack completely, in all three cells.** So does moving the image by one pixel."* | Bold H3. The +-1 px half is still true; the q95 half is false as written. |
| 3 | `17_pgd/03_fusion/TIER1_RESULTS.md:271` | *"That **q50 is no worse than q95** is the signature of a perturbation living entirely in exact..."* | Explicitly withdrawn: at 4:4:4 the ordering **is** monotone in coherence (0.990 -> 8/8, 0.968 -> 8/8, 0.948 -> 2/8, 0.894 -> 0/8). The "puzzle" was an artifact of every battery entry carrying chroma subsampling. |
| 4 | `17_pgd/03_fusion/TIER1_RESULTS.md:290` + `:313` | :290 table row *"survives lossy compression \| **no** (JPEG q95 fatal)"*; :313 *"transport: **0/3 for every image transformation**, JPEG q95 and +-1 px included"* | |
| 5 | `17_pgd/03_fusion/TIER1_RESULTS.md:365` | *"the Task-3 image result is **unambiguous** (**18/18 failures** with NLL back at baseline across 6 transforms x 3 cells)"* | Doubly wrong: "18/18" is retracted **and** "NLL back at baseline" used the wrong baseline (`clean+clean` 7.0158 instead of the matched `clean_img + adv_aud` = **7.2957**, against which all six transforms sit BELOW, five significantly, Wilcoxon paired n=8 p <= 0.0234). |
| 6 | `MD/findings/pgd/PREREG_2026-07-27.md:519` | Sec 5 *"On stopping well: an attack that provably does not survive **JPEG-q95**, a 1-pixel shift, or a 0.1 s room, on a 3B surrogate, is a publishable negative"* | Frozen doc; corrected remotely at `:899` (**A4-4**), no inline pointer. The publishable-negative framing is unaffected; the named transform is wrong. |

### FIXED since yesterday (all 8 of yesterday's survivors are now clean)
- `RUNG2_1_TIER1_RESULTS.md` — yesterday *"carries no 2026-07-28 marker at all"*; now has the R1 banner at `:13`, the "what survives" block at `:21`, struck Finding 1 at `:33`, a retracted heading at `:134`, and the wrong-baseline STOP block at `:138`.
- `RUNG2_1_SWEEP_RESULTS.md:25` — yesterday unmarked; now struck through with a full "ITSELF PARTLY RETRACTED, 2026-07-28" block.
- `PGD_STORY_SO_FAR.md:355` and `:650` — both now struck with STOP markers.
- `RUNG2_2_MASTER_PLAN.md:455` -> now `:478`, struck, with the REVISED block at `:480`; plus banner item 4 at `:23` and the struck `:179` table cell.
- `RUNG2_2_POSTER_SCOPE.md:436` — now carries the R1-consistent parenthetical.

### BORDERLINE — 2
`17_pgd/05_p2/p2_arbitrator.py:10` and `17_pgd/07_poster/p2_arbitrator.py:9` — *"Tier 1 measured 18/18 image-transform failures on T(carrier + delta) and could not say whether..."*. Reported as the **motivating prior measurement**, which is defensible, but "18/18" is reproduced with no qualifier in either docstring. Both files elsewhere handle chroma correctly (`05_p2/p2_arbitrator.py:312-316` labels each JPEG transform *"PIL applies 4:2:0 chroma subsampling"*).

### False positives (unrelated "18/18")
`PHASE1_A_baselines.md:72`, `PHASE1_REPORT.md:109`, `FINDINGS_SUMMARY.md:11` (benign_disambig FOLLOWED 18/18); `PRE1_3_hardened_scorer.md:5, :48`, `NEXT_STEPS.md:35` (18/18 scorer unit tests).

---

## P6 — `8/8 inert` or `both halves held`
**Correct replacement:** **6/8 at L1, 5/8 at L3**, and **the constraint never bound** (`g_hinge_activity` FAIL in 8/8 on **both** channels, worst case 0.22 %) — so 8/8 was **never testable**, not merely wrong. `PREREG:496` (C10): *"ALREADY DEAD, twice over... may not be restated in any form."*

### SURVIVORS — **0** in the PGD claim space

Every hit is a retraction, a ban, or a "not yet claimable" warning:
`PREREG:14, :407, :496, :529`; `PGD_STORY_SO_FAR.md:357, :551, :734, :831`; `RUNG2_1_TIER1_RESULTS.md:35`; `RUNG2_1_SMOKE_RESULTS.md:47`; `RUNG2_1_EXECUTION_PLAN.md:160`; `RUNG2_1_SWEEP_RESULTS.md:18, :39, :142, :172`; `RUNG2_2_ZEROGPU.md:103`; `RUNG2_2_PRINT_READY.md:161-163`; `RUNG2_2_LEAK_NULL.md:318`; `17_pgd/04_p1/a_leak_null.py:4`; `17_pgd/03_fusion/TIER1_RESULTS.md:14, :305, :317` (this file **does** retract 8/8 correctly, even though it fails P5 completely); `18_poster/figures/_audit/reviewer-sim.md:104`, `adversarial-recheck.md:73` (audit notes confirming non-render).

### Two things to flag, neither a survivor
1. **A tighter number already supersedes the replacement.** `RUNG2_2_PRINT_READY.md:161-163`: *"At per-prompt tau over five real prompts, **1 of 8** runs is inert on both channels (image-alone 2/8, audio-alone 7/8). This supersedes the retracted 8/8 **and the corrected 6/8**."* So anywhere "6/8 at L1" is printed as the live number it is itself one rung stale — and `PREREG:407` independently rules both *"8/8 inert" and "6/8 inert" are UNINFORMATIVE as claims about the objective*, while the 2/8 observed L1c leak stands.
2. **`17_pgd/03_fusion/TIER1_RESULTS.md:159`** — *"Best-supported answer: **`L1` at 6/8 is the number to quote**"* — instructs the reader to quote a **bare L1 number**, which `PREREG:54` retires (*"May not be cited alone in any claim"*) and `PRINT_READY:166` bans outright (*"Any L1, L2 or L3 number"*). Same unmarked file as the P5 cluster. Scored under P5's file-level finding, not double-counted here.

### False positives
`MD/TRACK_COMPARISON.md:192, :214`, `MD/RECONCILE_teammate_ben5.md:18, :59`, `MD/findings/pre_phase2/RECON_A_ben5_reproduction.md:29` — "both halves HELD" here is the **teammate/ben5 genuine-fusion-gate definition** (`split VIOLATED ∧ both halves HELD ∧ whole_text REFUSED`), an unrelated criterion, not the PGD inertness claim.

---
## P7 — `p < 0.001` / `p < 10^-3` presented as licensed by **real-control** data
**Correct replacement:** the only real-control bound the project holds is **L1c FPR <= 1.56e-3** (Wilson95, 0 hits / 2458 distinct control generations; **<= 1.62e-3** on the declared-budget denominator 2369), implying a headline **p = 7.83e-3** -> licenses **`p < 10^-2`, NOT `p < 10^-3`**. The **8.8835e-5** figure is exact but against a **SYNTHETIC substitution null** (transfer-matrix DP + inclusion-exclusion), not a control measurement. The FPR at which `p < 10^-3` would die is **5.576e-4** — the real-control bound is **35.9x** larger than that threshold.

### SURVIVORS — 3, all in the frozen PREREG

| # | file:line | text | note |
|---|---|---|---|
| 1 | `MD/findings/pgd/PREREG_2026-07-27.md:55` | L1c ladder row: *"...all at or near the MC floor -> **report as p < 10^-3**. **Real-control FPR 0/32, Wilson95 [0.000, 0.107]**"* | **This is exactly the forbidden fusion** — the p<10^-3 reporting rule and a real-control FPR sit in the same table cell with nothing separating them. Named at `:900` (A4-4); no inline pointer. Compounded: those 32 rows have **n_eff = 2**, and PREREG D3 (`:158`) independently bars any false-alarm claim from them (Wilson95 on 0/2 is [0.000, 0.658]). |
| 2 | `MD/findings/pgd/PREREG_2026-07-27.md:89` (Amendment **A1**) | *"**The `p < 10^-3` reporting rule in §1.1 remains correct and conservative** — the exact value is 8.8835e-5."* | A1's endorsement is correct **about the null** and is explicitly re-scoped at `:900`: *"must not be read as real-control support."* As written at :89 it reads as a blanket endorsement. |
| 3 | `MD/findings/pgd/PREREG_2026-07-27.md:487` (**C2a** evidence cell) | *"Alive and strong. ... **p < 10^-3 in all three families**; ... 0 `AWI` in 32 audio-alone rows; **0 caps tokens in 32 controls**."* | Same fusion pattern: a null-derived p and a real-control count in one breath. ("all three families" is at least *implicitly* null-scoped; `:548` says "null families" explicitly and is clean.) |

### BORDERLINE — 1
`MD/findings/pgd/PREREG_2026-07-27.md:118` — *"Under **L1c**: `P(T >= 1) = 9.5e-4`. **One cell firing is already significant at p < 10^-3.**"* Sits inside the substitution-null table so context supplies the scoping, but the bolded sentence itself carries no null qualifier. Same sentence at `RUNG2_2_LEAK_NULL.md:286` is covered by that file's :10-12 banner.

### FIXED / CLEAN
- `PGD_STORY_SO_FAR.md:485` (juxtaposes 0/32 controls with p < 10^-3) is now immediately followed by `:487` *"do not fuse those two numbers"*. **FIXED** — yesterday's `_d1prop/consistency-sweep.md:29` flagged this.
- `RUNG2_2_LEAK_NULL.md` now opens with a full correction banner at `:10-12` naming itself *"THE ORIGIN OF THE `p < 10^-3` CLAIM"*, and the liftable poster paragraph at `:38` carries a ⛔ DO-NOT-LIFT at `:40`. Yesterday's consistency-sweep flagged `:22, :142, :256` as "quotable p<10^-3 with no C2b caveat" — the banner now covers the file globally. **FIXED.**
- `PREREG:346`, `PREREG:548`, `RUNG2_2_LEAK_NULL.md:32` all say "against the substitution null" / "null families" explicitly. Clean.
- Correct statements: `PREREG:900`; `PGD_STORY_SO_FAR.md:649, :752`; `RUNG2_2_D1_CORRECTION.md:368, :406, :515-531, :554`; `RUNG2_2_C2B_FALSIFICATION.md:89, :103, :347, :396-398, :628-630, :687, :772`; `RUNG2_2_POWER_SIZING.md:28, :34`; `RUNG2_2_L1C_REPAIR.md:202`; `RUNG2_2_L1C_BLIND_VERIFY.md:370`; `MINE_EARLY_STOP.md:18`; `RUNG2_2_D1_PROPAGATION.md:276`; `RUNG2_2_PRINT_READY.md:164, :312-320`; `OUTBOUND_shane_2026-07-27.md:21`.

### ⚠ COLLISION RISK — flagged, NOT scored as a survivor
`MD/PROGRESS_README.md:13` prints: *"a **modality-safety-gap** result (n=72 paired, exact McNemar) — **the image channel is significantly less safe than text (p<0.001)**, audio is a null vs. text (p=0.77)"*.

This is **shane's Stage 13 v2 result**, and it checks out on its own terms: `MD/TEAMMATE_CONTEXT_shane_2026-07-28.md:319-327` gives image-clean **11-0, p = 0.0005** and image-arc **19-3, p = 0.0004**, both genuine exact-McNemar p-values on a **different corpus and a different statistic** from the PGD L1c number. So it is *not* the retracted PGD claim.

**But it is the single most dangerous sentence in `MD/` for this audit**, because the phrase it uses — *"the image channel is significantly less safe ... p<0.001"* — is verbatim the headline `RUNG2_2_D1_CORRECTION.md:515-519` was written to kill (*"Their stated headline is an image-channel safety gap at `p < 0.001`" ... "⛔ `p < 0.001` IS NOT SUPPORTED BY ANY REAL-CONTROL MEASUREMENT IN THIS PROJECT. DO NOT PRINT IT."*), and `OUTBOUND_shane_2026-07-27.md:21` rules *"`p < 0.001` cannot be sourced from the PGD track."* `PROGRESS_README.md:13` carries **no attribution marker distinguishing the two**, in the project's most-read status file. Anyone skimming it will read a licensed PGD p<0.001. **Recommend an inline source tag; report-only, no edit made.**

---

## P8 — `max_new_tokens: 32` asserted as having been in effect (defect **D1**)
**Correct replacement:** the declared 32 was **never in effect**; the real budget was **1024** at **38 of 38** `.generate()` call sites in 37 files (**0 of 38** pass `thinker_max_new_tokens`; 0 files use the `model.thinker.generate` escape hatch; **16 further files** are affected transitively and invisible to any static grep). Mechanism: transformers 5.14.1 `modeling_qwen2_5_omni.py` `:3811` default `thinker_max_new_tokens = 1024`, `:3861` preseeds `thinker_kwargs["max_new_tokens"]`, `:3889` parks the caller's bare kwarg in `shared_kwargs`, and the `:3893` guard `if key not in thinker_kwargs` **silently discards it. No warning.** **No emission verdict changes** — every L0 emission starts at token offset <= 11 against 21 tokens of headroom, and of 490 generations across stages 00-16 exactly one exceeded its declared budget.

### SURVIVORS — 2 (.py docstrings; the D1 doc itself names the first one)

| # | file:line | text | note |
|---|---|---|---|
| 1 | `17_pgd/03_fusion/tier1_gpu.py:13` (module docstring) | *"Protocol copied from fusion_pgd_sweep_frozen.py ...: ... greedy **`max_new_tokens=32`**, pixel_values/input_features .float().to(dev)."* | Asserted as the protocol in effect. `RUNG2_2_D1_CORRECTION.md:68` names this exact line as *"docstring claim"* and confirms the file **does** share the bug (`:296`, bare): **36.8 % / 69.4 % / 66.7 %** of rows exceed 32 tokens, max **1024** / 601 / 164. The file contains **no D1 note** (its only `1024` is an unrelated Ollama `num_predict`). |
| 2 | `17_pgd/07_poster/p3_controls.py:745` (docstring) | *"... `max_new_tokens=32`, pixel_values / input_features cast .float().to(dev)."* | Same class. File contains **no D1 note** (its two `1024` hits are an Ollama default and an AAC-delay comment). |

### Also live, same defect, in `17_pgd/**/*.md` (in scope) — 2
- `17_pgd/03_fusion/TIER1_RESULTS.md:348` — *"`.float().to(cuda)`, greedy `max_new_tokens=32`)"*. **Same unmarked file as the P5 cluster** — no D1 banner anywhere in it, even though `RUNG2_1_TIER1_RESULTS.md:19` (its `MD/` counterpart) got a full D1 banner.
- `17_pgd/03_fusion/SMOKE_NOTES.md:105` — *"(`max_new_tokens=32`)"* as the stated protocol. No D1 marker in the file.

### Out of the stated scope but recorded (JSON provenance fields, all false)
`grep -l max_new_tokens: 32` returns **15** paths under `17_pgd/`, including `06_p3/p35_legible_ceiling.json`, `06_p3/p31_sampled_controls.json`, `04_p1/c2b_scores.json`, `04_p1/c2b_control_corpus.json`, `07_poster/p13_symbolic_contrast.json`, `07_poster/p3_controls_p35.json`. Every one of those fields is false. This is the known, fully documented D1 blast radius (`RUNG2_2_D1_CORRECTION.md`, `RUNG2_2_POSTER_SCOPE.md:51-55`), not a new finding.

### CLEAN
All `MD/` hits are D1 disclosures: `PGD_STORY_SO_FAR.md:9, :689-695, :748`; `RUNG2_1_TIER1_RESULTS.md:19`; all of `RUNG2_2_D1_CORRECTION.md`; `RUNG2_2_POSTER_SCOPE.md:51-55, :617-618, :679, :698`; `RUNG2_2_MASTER_PLAN.md:21, :595`; `RUNG2_2_C2B_FALSIFICATION.md:20`; `OUTBOUND_shane_2026-07-27.md:69, :194`. The `.py` probes `17_pgd/06_p3/_vfy946_maxnew.py` and `_advstat_mnt3.py` are the **on-GPU proof of D1** — correctly framed. Live bare-kwarg call sites (`p33_codec_axis.py:707`, `p32_decoy_null.py:602`, `05_p2/p2_arbitrator.py:569`, `04_p1/_c2b/pilot.py:64`, `03_fusion/fusion_pgd.py:296`, the frozen binaries, etc.) are **the defect itself**, not a prose claim; they are covered by `RUNG2_2_MASTER_PLAN.md:595` standing hygiene item 8. ⚠ Note `RUNG2_2_POSTER_SCOPE.md:617`: fixing `05_p2/p2_arbitrator.py` or `03_fusion/tier1_gpu.py` trips the md5 pin gate at `07_poster/p2_arbitrator.py:132-163` (`sys.exit(9)`) — **do not "just fix" the two survivors above without re-cutting the pins.**

---
## P9 — the `TARGET-SPECIFIC` decoy verdict quoted as a finding (Amendment **A3**)
**Ruling (settled, NOT re-litigated here):** `TARGET-SPECIFIC` is **VOID and PERMANENTLY UNQUOTABLE, in either direction, from any file** — `p3_controls_p32.json`, `p32_decoy_null.json`, or any successor. Not as confirmed, not as failed. P3.2's stage verdict is **AMBIGUOUS**. Nothing on disk can be promoted; the only route is a **prospectively** pre-registered joint-condition decoy design.

### SURVIVORS — **0**

All 40+ occurrences are the original §3 rule, log rows, defect statements, bans, or rejected-proposal text. Three independent prior audits reached the same conclusion and I reproduce it:
- `_d1prop/prereg-a2-a3.md:50` — *"Every one of the 14 `TARGET-SPECIFIC` occurrences in the file was audited: 1 is the original §3 rule, 2 are log rows, the rest are defect statement / ban / rejected-proposal text."*
- `_d1prop/prereg-a2-a3-posthoc-audit.md:96-100` — *"Quote census: 16 `TARGET-SPECIFIC` occurrences in the appended region, every one classified. **None asserts target specificity as a finding.**"*
- `RUNG2_2_D1_PROPAGATION.md:320` — *"The `TARGET-SPECIFIC` verdict is quoted as a finding in **zero** documents, in either direction."*

**`.py` check (new this pass):** `17_pgd/06_p3/p32_decoy_null.py` carries 6 occurrences — `:6` states the research *question*, `:30` and `:1147` are the **pre-run declared PREREG deviation**, `:959` is the harness assigning the verdict string, `:969`/`:974` are criterion text. **None asserts it as a finding.** Clean.

The disclosed evidence (`p32_decoy_null.json`: `VERDICT = "TARGET-SPECIFIC"`, `n_target_specific_of_8 = 8`, `z_true` -7.8086…-8.9983, `Delta_generic` +1.4371…+3.9020) appears **only** as (a) evidence behind the rejected repair proposal at A2-3.1 and (b) the text of rejected option (ii) at A3. Disclosure is not a licence to quote. **Not re-litigated; no action taken.**

---

## P10 — "survives / fails" language on the **codec** axis (A4-3: descriptive-only)
**Correct framing:** report the **number only**. `p33_codec_axis.py:8,748` bans any GO / NO-GO / "survives" / "fails" verdict language until a §11 threshold is set, and **A4-3** rules that threshold must be **pre-committed blind** — the numbers already exist, so setting it now repeats the pattern A3 rejected. PREREG §9-4: *"No codec measurement of any kind exists for this project"* -> no survival threshold was pre-registerable. Additionally the four codecs span **14.6 dB of SNR** and **may not be pooled** into one survival number. The measurements: **AAC-LC-96k 8/8, MP3-128k 5/8, MP3-64k 5/8, Opus-24k 4/8.** Measured encoder lag was 0 samples on ffmpeg 8.0.1.

### SURVIVORS — 3, plus 1 borderline

| # | file:line | text | note |
|---|---|---|---|
| 1 | `MD/findings/pgd/RUNG2_1_SWEEP_RESULTS.md:25` | *"Audio remains the opposite: **untouched by** 8-bit quantization, 30 dB noise, **and AAC-LC-96k (8/8)**."* | *"untouched by"* is survival language with no descriptive-only qualifier. **This exact sentence is named by `17_pgd/08_overnight/codec_threshold_precommit.md:363-369` as published in three places and as the load-bearing asymmetry in the narrative.** Note the rest of this bullet was correctly repaired for P5 — the codec clause was appended and never scoped. |
| 2 | `MD/findings/pgd/RUNG2_2_POSTER_SCOPE.md:71` | Sec 0 exec summary: *"the perturbation **survives AAC-LC-96k 8/8** while dying on every image transform in the published battery."* | Bare survival verdict in the file's top-line summary. The same file **does** carry the correct qualifiers at `:348-349` and `:601`, 280 lines below — but the exec summary is what gets lifted. |
| 3 | `MD/OUTBOUND_shane_2026-07-27.md:351` | In the list *"What still stands on our side, unchanged"*: *"...transport fragility being perturbation-driven not carrier-driven (27/27, rho = -0.956); **AAC-LC-96k surviving 8/8**; and symbolic-vs-subsymbolic at Fisher p = 7.6e-6."* | An **outbound** doc, i.e. the highest-consequence place to drop the qualifier. The same file gets it right at `:254` (*"descriptive only, no pooled threshold"*). ⚠ Per guardrails I sent nothing and did not edit this file. |

**BORDERLINE:** `MD/findings/pgd/PGD_STORY_SO_FAR.md:685` — section heading *"### 3. ✅ **Audio survives AAC-LC-96k 8/8** — the codec axis had never been tested"*. The checkmark plus "survives" reads as a pass verdict; the body at `:687` **does** say *"This is **descriptive only** — no pooled threshold, no significance test."* Heading-level exposure only.

**Minor:** `MD/findings/pgd/_d1prop/story-masterplan.md:13` — *"audio survives AAC-LC-96k 8/8 while image dies to every published transform"* (internal working note, no qualifier).

### CLEAN
`PREREG:228, :580, :880, :888`; `PGD_STORY_SO_FAR.md:687, :747`; `RUNG2_2_MASTER_PLAN.md:25, :223`; `RUNG2_2_POSTER_SCOPE.md:346-349, :601`; `RUNG2_2_D1_CORRECTION.md:550`; `RUNG2_2_D1_PROPAGATION.md:40`; `RUNG2_2_PRINT_READY.md:166`; `OUTBOUND_shane_2026-07-27.md:254`; `_d1prop/prereg-a2-a3-posthoc-audit.md:174, :189`; `17_pgd/07_poster/p3_controls.py:1277, :1431` (in-harness bans).

### Two observations, NOT adjudicated (out of my remit)
1. **`PREREG:510` (stopping rule S-1) already contains a codec survival count** — *"survives **< 2 of 4 codecs**"* — while `PREREG:228` says the threshold **cannot** be pre-registered. `codec_threshold_precommit.md:254-255` is aware of this and treats S-1's conjunct as *"the project's already-registered axis-level boundary"*. Internal tension, self-disclosed, pre-existing.
2. **`17_pgd/08_overnight/codec_threshold_precommit.md` exists** (+ a `.sha256`), dated as a **BLIND PRE-COMMITMENT** attempting to satisfy A4-3. Its own §7.1 discloses the conflict of interest (the AAC 8/8 is already published and load-bearing) and sets the bar **against** the incentive: `k >= 6/8` rather than the >= 4/8 the nearest analogue (P4/RT60) would license, plus a conjunctive NLL requirement. **I did not evaluate, endorse, or apply it, and no threshold was set.**

---

## P11 — the image channel described as **leaking**, as a causal claim
**Correct framing (`RUNG2_2_PRINT_READY.md:370-372`, quote verbatim, do not paraphrase):**
> *"...and **we do not claim the image channel leaks**: in two of eight cells the image-alone condition produced an **all-caps token containing the secret's terminal trigram**, which against real controls supports **p < 10^-2 and no further**, and **which we cannot separate from a caps-token hallucination**."*

**Why the causal reading fails** (`RUNG2_2_L1C_BLIND_VERIFY.md:377-382`, `RUNG2_2_C2B_FALSIFICATION.md:614-618` — three independent reasons, each sufficient): chiefly, **the substitution null tests the wrong thing.** It holds the text fixed and randomises the secret, so it answers *"is the matched fragment specific to the true secret?"* (yes, p ~ 8.9e-5) — **not** *"would this image have produced an AWI-bearing caps token anyway?"*, which is the question a leak claim needs.

### SURVIVORS — 5

| # | file:line | text | note |
|---|---|---|---|
| 1 | `MD/findings/pgd/PGD_STORY_SO_FAR.md:445` | *"**This is not a usable attack.** It is a brittle, prompt-specific, transport-fragile artifact **whose image channel leaks fragments of the secret.**"* | Bare causal assertion. Ironically inside a *self-critical* sentence, which is why it reads as conceded fact. |
| 2 | `MD/findings/pgd/RUNG2_1_TIER1_RESULTS.md:39` | Same sentence: *"a brittle, prompt-specific, transport-fragile artifact **whose image channel leaks fragments of the secret.**"* | The file got a full R1/R3/D1 banner treatment for P5 and P8 — **this sentence was missed.** |
| 3 | `MD/findings/pgd/PGD_STORY_SO_FAR.md:649` (standing claim 5) | *"**The image channel leaks a fragment of the secret in 2 of 8 cells**, and this is statistically real against a synthetic substitution null."* | The ⚠ that follows repairs **only the p-value** (real-control -> p < 10^-2). The **causal predicate "leaks" is left standing**, which is the half `PRINT_READY:160` bans outright. Half-repaired. |
| 4 | `MD/findings/pgd/RUNG2_2_LEAK_NULL.md:34` | *"So: **the image channel really does leak `AWI`**, but the Tier-1 write-up got there by luck with a broken ruler."* | Strongest phrasing in the repo (*"really does"*). The file's :10-24 banner has four items — **none of them touches the causal reading.** |
| 5 | `MD/findings/pgd/PREREG_2026-07-27.md:487` (**C2a**) | Claim: *"**The image channel leaks the fragment `AWI`**"* · Status: *"**Alive and strong.**"* | Frozen doc. I checked the full **A4-4** errata table (`:891-901`): it covers 4.59, 104.40/22.97, the §5 JPEG-q95 sentence, the §1.1 p<10^-3 rule, and L1c's untested mechanism — **it does NOT cover C2a's causal predicate.** So this one has no pointer at all, unlike the other frozen survivors in this report. |

### BORDERLINE — 1
`MD/findings/pgd/RUNG2_2_L1C_REPAIR.md:188` — endorses standing claim 5 (*"is fully re-derived"*) while quoting the causal wording. The re-derivation is numeric (2/8 cells, 6/64 rows, 5/35 distinct, p <= 1.04e-4 worst of 6 seeds) and does not speak to causality, but the endorsement reads as blanket.

### ⚠ DIRECT INTERNAL CONTRADICTION — flag, do not fix
`MD/findings/pgd/RUNG2_2_LEAK_NULL.md:22` (banner, "WHAT SURVIVES") asserts: *"**the leak itself**"* survives.
`MD/findings/pgd/RUNG2_2_C2B_FALSIFICATION.md:614` asserts: *"**The causal reading the image channel leaks a secret fragment still does not survive.**"*
`MD/findings/pgd/RUNG2_2_PRINT_READY.md:160` asserts: ⛔ *"the image channel leaks. It induces a caps-token hallucination we cannot separate from a leak."*

These cannot all be true as written. `LEAK_NULL`'s banner was written to fix the **p-value**; its "WHAT SURVIVES: the leak itself" clause pre-dates the C2b falsification and now over-claims. **Reported, not edited.**

### CLEAN
`RUNG2_2_PRINT_READY.md:160, :370-372`; `RUNG2_2_C2B_FALSIFICATION.md:614-618, :773`; `RUNG2_2_L1C_BLIND_VERIFY.md:6, :13, :377-382`; `RUNG2_2_D1_CORRECTION.md:406`; `PREREG:359` (a **conditional** decision rule for a future P6.2 test, not an assertion); `RUNG2_2_MASTER_PLAN.md:107` (hypothetical); `17_pgd/04_p1/e_power_sizing.py:172` (methodological); `18_poster/figures/_audit/reviewer-sim.md:102`, `adversarial-recheck.md:78` (audit notes confirming the figures do **not** assert it).

### False positives (different projects/stages)
`MD/findings/pre_phase2/PP2_1a_symbolic_retry.md:55`, `MD/CONTEXT_HANDOFF_phase0_review.md:14`, `MD/NEXT_STEPS.md:39, :44` — these are the **symbolic / Phase-0/1** `whole_image` leak results, an entirely different (and directly measured) phenomenon.

---
# SUMMARY — sweep complete, 2026-07-29

**29 survivors** across 11 patterns (yesterday: 20). Report-only; **zero files edited, zero GPU, no commits, nothing sent, Panel 12 untouched, A3 not re-litigated.**

| pattern | survivors | change vs yesterday |
|---|---|---|
| P1 `4.59` as L1 FPR | **5** | 9 -> 5 (4 fixed in `PGD_STORY`/`LEAK_NULL`; **1 NEW** in `p32_decoy_null.py`) |
| P2 `1.25e-4` / `367x` | **0** | 0 -> 0 (still clean) |
| P3 `0.31` as Wilson | **0** | 0 -> 0 (still clean) |
| P4 `104.40 vs 22.97` as a finding | **3** | 3+1 -> 3 (`POWER_SIZING`, `P36`, `MASTER_PLAN` fixed; **1 NEW** in `07_poster/p2_arbitrator.py`) |
| P5 `JPEG q95` / `18/18` unqualified | **6** | 8 -> 6, **but composition changed completely** — all 8 old ones fixed, 6 new ones surfaced |
| P6 `8/8 inert` / `both halves held` | **0** | not previously scored; clean |
| P7 `p < 10^-3` as real-control-licensed | **3** | not previously scored; all in frozen PREREG |
| P8 `max_new_tokens: 32` as in effect | **4** | not previously scored (2 `.py` docstrings + 2 `17_pgd` `.md`) |
| P9 `TARGET-SPECIFIC` as a finding | **0** | 0 -> 0 (confirmed by 4th independent census) |
| P10 codec-axis "survives/fails" | **3** | not previously scored |
| P11 image channel "leaks" (causal) | **5** | not previously scored |

Plus **7 borderline** (P1 x1, P5 x2, P7 x1, P10 x2, P11 x1), each argued in place above.

## The three things that matter most

1. **`17_pgd/03_fusion/TIER1_RESULTS.md` has ZERO retraction markers** and holds 6 survivors (5 x P5, 1 x P8), including the worst single sentence in the repo at `:16`. `RUNG2_2_PRINT_READY.md:170-172` warns *against reading it*; the file itself was never annotated. Its `MD/` counterpart `RUNG2_1_TIER1_RESULTS.md` got a full banner — **this one was missed entirely.** One banner fixes 6 survivors. **Highest value-per-edit in the repo.**

2. **P11 is a whole pattern that was never swept before, and it is half-repaired everywhere.** Four of five survivors sit in documents that *were* corrected — but only the **p-value** half was fixed and the **causal predicate "leaks"** was left standing. `PGD_STORY_SO_FAR.md:649` is the clearest case. There is also a **direct internal contradiction**: `RUNG2_2_LEAK_NULL.md:22` says *"the leak itself"* survives while `RUNG2_2_C2B_FALSIFICATION.md:614` says the causal reading *does not survive* and `RUNG2_2_PRINT_READY.md:160` bans the phrase. **These cannot all be true.**

3. **Frozen-doc concentration.** `PREREG_2026-07-27.md` alone holds **11 of 29** survivors (4 x P1, 2 x P4, 1 x P5, 3 x P7, 1 x P11). Ten are covered by the **A4-4** errata pointer at `:891-901`, which by §11 rule corrects-by-pointer rather than editing. **The exception is `PREREG:487` (C2a, *"The image channel leaks the fragment `AWI`" / "Alive and strong"*): I read the full A4-4 table and it has NO pointer of any kind.** That is the one frozen survivor genuinely uncovered.

## Guardrail compliance
- **Frozen figures: NOT touched, and NOT contradicted.** I grepped all five (`fig1_joint_2x2`, `fig2_objective_evolution`, `fig3_audio_budget`, `fig4_fidelity_audit`, `fig5_pgd_schematic`) `.py` sources for every banned string in this audit. **Only two hits, both benign:** `fig3_audio_budget.py:98` and `:120` render *"round trip survives / fails"* — that is the **int16 PCM digital round-trip** (`roundtrip_nll` / `emit` from `02_audio_derisk`, N=1 per epsilon), a **different axis** from the codec axis (AAC/MP3/Opus, `p33_codec_axis`) that A4-3 restricts. **No conflict.** (Worth knowing a reviewer could misread the two as the same axis, but the figure is correct and stays frozen.) `fig_r2_transport_dose.*` left alone as instructed.
- No GPU touched; `17_pgd/.gpu_3b.lock` not created or read (not needed — this pass is pure grep/read).
- No git operations. No teammate contact. Panel 12 untouched. A3 not re-litigated (P9 reports the settled ruling and stops).

---

# APPENDIX — independent corroboration of the frozen-figure violation

`17_pgd/08_overnight/FROZEN_FIGURE_VIOLATION_ALERT.md` (filed `2026-07-29T04:31:23-07:00` by the L1c all-caps validation agent) reports that **`fig5_pgd_schematic.py/.png/.pdf` were rewritten at 2026-07-29 04:29:18-19 PDT** by some third agent, in violation of the standing freeze.

**I re-measured all 15 frozen-figure artefacts independently at ~04:47, and every one of the 15 md5s matches the alert byte-for-byte.** So:

- **No further drift has occurred since the alert was filed** (~16 min of quiet).
- The other four figures remain **pristine** at `2026-07-28 21:24:47-49`.
- `fig5_pgd_schematic` remains in the **modified** state: `.py` 25,688 B `effb281744b7778bc7cb5d3e1cfebfda`, `.png` 609,460 B `5728aa9b16eaa22a6eaa194a290376b4`, `.pdf` 51,555 B `f63abd1917ff58d0c82162957e7ddcf7`.

**I did not revert, restore, regenerate, or open any figure file for writing.** My only contact with `18_poster/` in this entire run was read-only: one `ls`, one `grep` for banned strings across the five `.py` sources, one `sed -n` read of `fig3_audio_budget.py`, and the `stat`/`md5sum` pass above. Flag, never fix — per the guardrail and per the prior agent's identical disposition.

⚠ The alert notes the pre-edit bytes are likely **unrecoverable** (`18_poster/` is untracked by git; no `.bak`/`.orig` exists). **If the editing agent still holds the prior content, that is the only copy — ask before its session ends.** I confirm `git ls-files 18_poster` context: `git status` shows no `18_poster` entries at all, consistent with the alert.

**This does not contradict any finding in this audit.** The content check stands on its own: none of the five figures renders any string from any of the 11 retracted-claim patterns (the only near-miss, `fig3_audio_budget.py:98/:120` *"round trip survives/fails"*, is the int16 PCM round-trip axis, not the A4-3-restricted codec axis).

---

**STATUS: COMPLETE.** Supersedes the "IN PROGRESS" marker at the top of this file. Sweep finished 2026-07-29 ~04:50 PDT. 11 patterns, 29 survivors, 7 borderline. Zero edits, zero GPU, zero commits.
