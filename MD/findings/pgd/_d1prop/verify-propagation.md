# Verification pass — did every §4 propagation edit actually land?

Agent label: `verify-propagation`. 2026-07-28. **Zero GPU. Zero git. No file modified** (this record only).
Source of truth: `MD/findings/pgd/RUNG2_2_D1_CORRECTION.md` §4 (lines 353–422), read verbatim.

Method: for each edit, grep the target file for (a) the literal OLD anchor and (b) a distinctive NEW
fragment. REPLACE-type edits must show OLD gone + NEW present. APPEND-type edits must show OLD
present + NEW appended. Every check was run against the live local file, not against an agent report.

## STATUS: COMPLETE

---

## PART 1 — EDIT-BY-EDIT LEDGER

Spec'd edit count = **39** (14 C + 19 P + 2 S + 1 S-banner + 3 M). All 39 verified landed.

### §4.1 → RUNG2_2_C2B_FALSIFICATION.md (774 lines)

| edit | type | OLD gone | NEW present | landed line | verified |
|---|---|---|---|---|---|
| C-1 | replace | yes | "caps-token base rate of 69.7 % as measured … ⚠ Both figures are D1 artifacts" | 107–110 | ✅ |
| C-2 | replace | `YES (3.49×)` gone | both budgets + `**YES both ways**` | 130 | ✅ |
| C-3 | append | OLD kept | `(3/165 = 0.018182 …)` / `(3/160 = 0.018750 …)` | 133–134 | ✅ |
| C-4 | replace | yes | `9,797 → 1,003` · `1,496 → 210` · `15,985 → 2,120` / `15,981 → 1,914` | 140–142 | ✅ |
| C-5 | add | n/a | ⚠ Bookkeeping correction block, single denominator stated | 145–149 | ✅ |
| C-6 | add col | n/a | `0/1,003 → [0, 0.00381536]`, `0/210`, `0/270` | 169–174 | ✅ |
| C-7 | replace | "as the honest exposure-invariant bound" gone | second ≈10× inflation, 8,794/9,797 = 89.8 %, 0/270 ≤ 1.40e-2 | 176–183 | ✅ |
| C-8 | append | OLD kept | `2 369` / `0.00161906`, still p<10⁻² not p<10⁻³ | 396–398 | ✅ |
| C-9 | replace | "69.7 % is a real 3.49× exceedance" gone | 25.3 % / 1.26× lead | 414–416 | ✅ |
| C-10 | replace | "3.49× the trigger" gone | both budgets both arms, "Fires either way" | 434–437 | ✅ |
| C-11 | replace ×3 | yes | full NEW at 594–597; qualifier clause at 641–644 and 758–762 | 3 sites | ✅ |
| C-12 | strike+replace | OLD retained **inside** `⛔ STRUCK 2026-07-28 (was: …)` | lowercase / case-filter finding | 601–608 | ✅ |
| C-13 | append | OLD kept | "Quantified 2026-07-28: … 9.73× looser" | 717–720 | ✅ |
| C-14 | replace | `160/165 distinct` gone | `165/165 distinct — 160/160 in the sampled sub-arm` | 102 | ✅ |
| (banner) | **extra-spec** | n/a | ⚠ D1 CORRECTION BANNER, 3 findings + Unchanged para | 17–68 | ✅ |

C-12 note: OLD text survives only as a quoted, struck record. That matches the project's own
"the wrong number is shown *and* struck" reading rule. Not a miss.
Banner note: §4.1 does NOT instruct a banner (only §4.3 does, for PGD_STORY). Additive, defensible.

### §4.2 → RUNG2_2_POSTER_SCOPE.md (731 lines)

| edit | type | OLD gone | NEW present | landed line | verified |
|---|---|---|---|---|---|
| P-1 | replace | "Identical call pattern at" gone | 38 sites / 37 files / 16 transitive / stages 00–16 inert | 40 | ✅ |
| P-2 | replace | "check whether" gone | "`tier1_gpu.py` DOES share the bug" + md5-pin warning | 41 | ✅ |
| P-3 | append | n/a | "D3's blast radius is 15 cells, not the 2 tabulated here." | 45 | ✅ |
| P-4 | replace | "is the fix and has not been run in this scope" gone | P3.1 has already run + both caveats | 53 | ✅ |
| P-5 | replace | "returned `JOINT` on all six transforms" gone | `UNINFORMATIVE` + A2-1 cite | 57 | ✅ |
| P-6 | no-op | — | explicit "(Unaffected by D1 … at both budgets)" note added | 90 | ✅ |
| P-7 | replace | yes | "4/18 = 0.222 as measured" + 2/18 = 0.111 declared | 314 | ✅ |
| P-8 | replace | "The prereg contradicts itself" gone | A2-3 VOID / AMBIGUOUS / A3 gate | 311 | ✅ |
| P-9 | replace | "was not run." gone | ran 2026-07-28 01:17, corpus on disk | 410 | ✅ |
| P-10 | replace | JOINT claim reworded | ⛔ DO NOT PRINT `JOINT`, A2-1, permitted wording | 585 | ✅ |
| P-11 | replace | "Run P3.1 (~134 s GPU) first." gone | corpus exists + Panel 12 stays ⛔ | 586 | ✅ |
| P-12 | replace | "criterion cannot be evaluated and needs a §11 amendment" gone | A2-3, unquotable in either direction | 589 | ✅ |
| P-13 | replace qualifier | old qualifier gone | "does not fire under any aggregation rule … 1 818 forward passes" | 588 | ✅ |
| P-14 | append | OLD kept | "⚠ Under D1 repair P3.2's rate falls to 2/18 = 0.111" | 602 | ✅ |
| P-15 | append | OLD kept | "38 of 38 call sites affected … exactly 1024" | 665 | ✅ |
| P-16 | replace + add | `INTERNALLY DEFECTIVE` gone (0 hits) | A2-1/A2-2 · A2-3 (retired) · new item 25 | 668, 669, 673 | ✅ |
| P-17 | replace | "re-check whether" gone | re-cut two md5 pins + "that half is done" | 684 | ✅ |
| P-18 | replace | "~134 s GPU \| panel 12" gone | "already on disk … 0 s GPU" | 686 | ✅ |
| P-19 | replace | "**three** internal defects" gone | "**five** internal defects" enumerated | 688 | ✅ |

### §4.3 → PGD_STORY_SO_FAR.md (829 lines)

| edit | type | OLD gone | NEW present | landed line | verified |
|---|---|---|---|---|---|
| S-1 | replace | "p < 10⁻³ under L1c" gone | p = 8.8835e-5 + not-a-real-control caveat + 1024-budget clause | 645 | ✅ |
| S-2 | append | OLD kept (correct) | "**Measured 2026-07-28:** … 69.7 % / 25.3 % … case filter did the work" | 765 | ✅ |
| banner | add | n/a | ⚠ 2026-07-28 D1 banner, verbatim + a second pointer line | 9–11 | ✅ |

### §4.4 → RUNG2_2_MASTER_PLAN.md (569 lines)

| edit | type | status | landed line | verified |
|---|---|---|---|---|
| M-1 | **anchor absent** | applied as Standing hygiene item 8 + START-HERE pointer. No literal `max_new_tokens = 32` design spec exists in the file (confirmed by grep) | 19, 569 | ✅ (deviation, disclosed by applier, re-confirmed by me) |
| M-2 | mark REFUTED | ⛔ block at 179–181, old paragraph struck `~~…~~` at 191, START-HERE item at 18 | 18, 179–191 | ✅ |
| M-3 | add criterion | exposure acceptance criterion + 9.73× justification | 105–107 | ✅ |

## DEFECTS IN THE SOURCE OF TRUTH ITSELF (§4)

1. §4.1 header says "**12 edits**"; the table + trailing prose carry **14** (C-1…C-14).
2. §4.2 header says "**11 edits**"; the table carries **19** (P-1…P-19).
3. §4.1 C-12's line pointer (559) is stale — actual OLD sat at 528–529 pre-edit.
4. §4.1 C-11 supplies ONE literal OLD but THREE line ranges; only one range matched literally.
5. §4.4 M-1's OLD anchor (`max_new_tokens = 32`) does not exist in MASTER_PLAN.
All five were worked around correctly by the appliers; they should be fixed in §4 before anyone
re-applies the list.

---

## PART 2 — RETRACTED-NUMBER SURVIVOR SWEEP (all `MD/findings/pgd/*.md`, 24 files)

Criterion for SURVIVOR: the retracted figure is printed as live/current with no adjacent qualifier,
strike, or pointer to its replacement.

### A. `4.59` (superseded by 4.76 × 10⁻²) — **9 SURVIVORS**
| file:line | quoted text | note |
|---|---|---|
| PREREG_2026-07-27.md:18 | "measured per-cell false-alarm rate is **4.59 × 10⁻²**" | §0. Amendment A1 at :88 corrects it; §0 has no pointer |
| PREREG_2026-07-27.md:54 | table cell "**per-cell FPR 4.59 × 10⁻²** (family b)" | §1.1 ladder table, the canonical quotable table |
| PREREG_2026-07-27.md:120 | "A binomial extrapolation from L1's 4.59 % per-cell rate" | inside a BANNED rule; low blast radius |
| PREREG_2026-07-27.md:530 | "L1's per-cell FPR is 4.59 × 10⁻²" | retraction-ledger row 2 |
| PGD_STORY_SO_FAR.md:474 | "L1 fires on **4.59%** of cells by chance" | **`RUNG2_2_L1C_REPAIR.md:201` explicitly ordered this fix; it was never done** |
| PGD_STORY_SO_FAR.md:796 | "turned out to fire 4.59% of the time by chance" | Part 10 lessons |
| RUNG2_2_LEAK_NULL.md:16 | "4.59 × 10⁻² → order 10⁻⁴" | §0 headline |
| RUNG2_2_LEAK_NULL.md:117 | "**Per-cell false-alarm rate of `L1`, family (b): 4.59 %**" | bold, §4.1 |
| RUNG2_2_LEAK_NULL.md:132 | "over `L1`'s 4.59 × 10⁻²" | §4.2 |

Correctly qualified (NOT survivors): C2B:575 · L1C_BLIND_VERIFY:98/198/352 · L1C_REPAIR:33/37/201 ·
POWER_SIZING:25/473 · PREREG:88 (Amendment A1) · PGD_STORY:763 (retraction ledger).

### B. `1.25 × 10⁻⁴` / `367×` — **0 SURVIVORS (clean)**
All 9 occurrences sit inside explicit retraction / ban / disclosure text:
PREREG:99 (table of the three disagreeing estimates) → banned 6 lines later at PREREG:105 ·
PREREG:561 · PREREG:577 · PGD_STORY:501 · PGD_STORY:718 · POWER_SIZING:24 · POWER_SIZING:470 ·
LEAK_NULL:136 ("Do not quote either number").
Only cosmetic risk: PREREG:99 prints "**1.25 × 10⁻⁴**" in bold labelled "(the headline)" — the ban is
6 lines below, not inline. `RECON_GEN_INVENTORY.md:409` "367" is a row index (false positive).

### C. `0.31` as a Wilson bound (Wilson is 0.2775) — **0 SURVIVORS (clean)**
`RUNG2_2_MASTER_PLAN.md:343` now reads **0.278** with the correction blockquote at :344.
PREREG:345 · POWER_SIZING:155–156 · PGD_STORY:629/719 are all correction records.
`P36_DELTA_FORENSICS.md:212` and `:304` print "0.31" but it is a **budget ratio** 23/73.7, an unrelated
quantity — collision risk only, not a survivor.

### D. `104.40 vs 22.97` presented as a finding rather than an identity — **3 SURVIVORS + 1 borderline**
| file:line | quoted text | note |
|---|---|---|
| PREREG_2026-07-27.md:190 | "…the reference is destroyed **2.6–4.5×** harder than the whole budget can move. **Pre-registered expectation: CARRIER-DOMINANT.**" | §P2 "Prior it is testing". §11 A2-1…A2-5 + A3 do **not** cover R2 |
| PREREG_2026-07-27.md:489 | C3 row: "(carrier RMS change 58.78–104.40 vs δ RMS 22.97)" | same class |
| RUNG2_2_POWER_SIZING.md:287–288 | "The measured prior favours a near-total effect: … RMS 104.40 vs closed form 104.10 … destroyed 2.6–4.5× harder" | live justification for running P2; POWER_SIZING carries **no** refutation marker and is **not in §4's propagation list at all** |
| P36_DELTA_FORENSICS.md:205 | "the correlation-domain twin of the already-published RMS argument (measured 104.40 vs closed-form 104.10) and it says the same thing more sharply" | BORDERLINE — P36 uses the independent-draw (identity) reading, which is the correct one; but "already-published RMS argument" endorses the refuted framing |

Also: `POSTER_SCOPE:662` rules "Anchors 104.40 and 22.97 — **DO NOT REPRODUCE**" (true values
104.163/104.188; δ ensemble 21.971–23.551). PREREG:190/489 and POWER_SIZING:287–288 reproduce them.
Correctly marked (NOT survivors): PGD_STORY:388/390–398/646/675/723 · MASTER_PLAN:18/179–191 ·
POSTER_SCOPE:27/286/287/651/662 · D1_CORRECTION:418.

### E. bare "dies to JPEG q95" without the 4:2:0 qualifier — **8 SURVIVORS**
| file:line | quoted text | note |
|---|---|---|
| RUNG2_1_TIER1_RESULTS.md:15 | "**Transport destroys the image channel.** JPEG q95 or a **±1 pixel shift** kills the attack. 18/18 image transforms fail." | file named as the source by D1_CORRECTION T-9 and PGD_STORY:722. **File carries no 2026-07-28 marker at all** |
| RUNG2_1_TIER1_RESULTS.md:129 | "No graceful degradation: q50 is no worse than q95." | same file |
| RUNG2_1_TIER1_RESULTS.md:147 | "**Image dies to any transform** (JPEG q95, ±1 px)" | verbatim the banned sentence |
| RUNG2_1_SWEEP_RESULTS.md:25 | "JPEG **q95** or a **±1 pixel shift** annihilates the attack (18/18 image transforms fail…)" | **File carries no 2026-07-28 marker at all** |
| PGD_STORY_SO_FAR.md:355 | Part 6 Finding 1: "JPEG q95 or a ±1 pixel shift kills the attack. 18/18 image transforms fail." | doc-level banner + Part 9 block cover it globally, but the *adjacent* "Why" subsection got an inline ⛔ at :388 and Finding 1 did not |
| PGD_STORY_SO_FAR.md:374 | "No graceful degradation: q50 is no worse than q95." | same block |
| RUNG2_2_MASTER_PLAN.md:455 | "The optimized PGD image fails **18/18** — including near-lossless JPEG-q95 and a ±1 px shift" | §P13 rationale; the START-HERE ⛔ block covers only §P2 / hygiene-8 / §P1.1 |
| PREREG_2026-07-27.md:519 | "an attack that provably does not survive JPEG-q95, a 1-pixel shift, or a 0.1 s room … is a **publishable negative**" | prereg, never edited → needs a §11 pointer |

Correctly marked (NOT survivors): PGD_STORY:646 (struck) / 656–662 / 722 / 772 ·
POSTER_SCOPE:21–23 (R1) · D1_CORRECTION:539 (T-9) · MASTER_PLAN:185.
Data tables at PGD_STORY:367–369, TIER1:122–124, POWER_SIZING:340–342 are raw measurements and are
fine as data; only the *interpretive* sentences above are survivors.

## TOTALS
- Propagation edits verified landed: **39 / 39** (plus 1 extra-spec C2B banner).
- Edits found missing / mis-applied: **0**.
- Retracted-number survivors found: **20** (9 × `4.59`, 0 × `1.25e-4/367×`, 0 × `0.31`-as-Wilson,
  3+1 × `104.40 vs 22.97`, 8 × bare JPEG-q95).
- Files carrying live retracted claims with **no 2026-07-28 correction marker anywhere in the file**:
  `RUNG2_1_TIER1_RESULTS.md`, `RUNG2_1_SWEEP_RESULTS.md`, `RUNG2_2_LEAK_NULL.md`.
  `RUNG2_2_POWER_SIZING.md` is dated 2026-07-28 but carries **no R1/R2/D1 refutation marker** and is
  absent from §4's propagation list entirely.
