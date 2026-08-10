# FACT-CHECK SWEEP — three new docs (2026-07-29)

**Agent:** doc fact-check subagent · **GPU:** none · **Commits:** none
**Targets:** `MD/PROJECT_EXPLAINER.md`, `MD/STATE_OF_PLAY.md`, `MD/findings/pgd/L1C_INSTRUMENT_DIAGNOSIS.md`
**Method:** every quantitative/citational claim traced to source; sources are local `MD/findings/pgd/*.md`
(verified byte-identical to box-pc `~/cosmos-proj/MD/findings/pgd/` by md5, all 28 files) plus box-pc data/code.

STATUS: COMPLETE — 16 mismatches found and fixed; see BLOCK 4.

---

## BLOCK 1 — L1c numbers (`L1C_INSTRUMENT_DIAGNOSIS.md`) — VERIFIED

Primary source: `RUNG2_2_OVERNIGHT.md` §2 (lines 155-250); corpus source `RUNG2_2_C2B_FALSIFICATION.md`.
Wilson intervals independently recomputed (standard score interval, z=1.959964).

| claim | source | reproduces? |
|---|---|---|
| 22/22 DRAWING rows | OVERNIGHT:163 | YES |
| 115/115 = 1.000 carriers, Wilson [0.967676, 1.000] | OVERNIGHT:185 | YES — recomputed [0.96767577, 1] |
| 0/45 non-carriers, Wilson [0, 0.078652] | OVERNIGHT:186 | YES — recomputed [0, 0.078651599] |
| 0 disagreements on 76 all-caps rows | OVERNIGHT:188 | YES (verbatim) |
| 30 of 104,334 headwords uppercased; 0 natural case | OVERNIGHT:204-206 | YES |
| 0 of 1,496 caps types; 0 of 324 at len>=5 | OVERNIGHT:196-197 | YES |
| 5 lowercase awi rows 1128/1398/1630/1886/2005 | OVERNIGHT:198-199 | YES |
| 5/2460 = 2.033e-3, Wilson [8.68e-4, 4.749e-3] | OVERNIGHT:215 | YES — recomputed 0.00203252, [0.00086847, 0.00474936] |
| 12.2x over 1.662e-4 | OVERNIGHT:217 | YES — 12.2296 |
| dies at q = 5.576e-4 kills p<1e-3 | OVERNIGHT:222 | YES |
| 5 of 276,579 = 1.808e-5, 15.9x lower | OVERNIGHT:227-230 | YES — 1.8078e-5; ratio 15.905 |
| L1 FPR 4.758934e-2 | PGD_STORY:751,785; PREREG:88; BLIND_VERIFY:146 | YES |
| L1c FPR 1.661966e-4 | PGD_STORY:785; PREREG:89; BLIND_VERIFY:147 | YES |
| ratio 286.3x | PGD_STORY:785; PREREG:89 | YES — 4.758934e-2/1.661966e-4 = 286.344 |
| p = 8.8835e-5 exact, synthetic substitution null | PGD_STORY:785; LEAK_NULL:12 | YES |
| scorer md5 f1611f213eed4327e713718ed45c3b6b | OVERNIGHT:249 | YES (verbatim; live check pending) |

### MINOR defects found in Block 1 (both inherited from OVERNIGHT/C2B, magnitude negligible)

- **M-a. `0/2460` Wilson upper is 1.559e-3, not 1.560e-3.** 1.560e-3 is the bound for `0/2458`.
  `C2B_FALSIFICATION.md:307-308` states both explicitly (2460 -> 0.001559; 2458 -> 0.001560).
  L1C doc 3.1 and OVERNIGHT 2.5 both label the 2460 row with the 2458 value.
- **M-b. denominator mixing in L1C 3.** "2,458 distinct clean captions ... 9,797 caps-token
  instances, 1,496 distinct types". `C2B:146-147` explicitly warns these do not share a denominator:
  9,797 / 1,496 are over **2,460 rows**; the over-distinct count is **9,796**. Same slip exists in
  C2B:107 itself, so it is inherited, not introduced.
- **M-c. D1 caveat dropped.** `C2B:108` flags 69.7 % and 9,797 as **D1 artifacts** (generations ran
  at 1024 tokens, not the declared 32). At the declared budget they are 25.28 % and 1,003.
  L1C 3 quotes the as-measured pair with no D1 marker, while STATE_OF_PLAY 4.3 says
  "every caps-token base rate is inflated".

---

## BLOCK 2 — second target, ten seeds, codec, D1, figure pins, operating facts

Raw data re-read from box-pc JSON (`08_overnight/_stageB/stageB_secret2.json`,
`_stageC/stageC_lam1.0_seed{0..9}.json`), live md5s, live `git rev-parse`.

### REPRODUCES

| claim | source / raw | result |
|---|---|---|
| joint NLL 0.0005 · img-alone 6.8897 · aud-alone 6.6894 · clean 6.5597 | OVERNIGHT 1.3 | YES |
| hinge 13.8 % img (207/1500), 10.5 % aud (157/1500) | stageB JSON: 0.138, 0.10466667, 207, 157 | YES, exact |
| tau = 6.5815 (= surrogate baseline 6.5615 + 0.02) | stageB `/baseline/tau` = 6.581514854431152 | YES, exact |
| `best_L_total` 0.000459 at it=903 | stageB = 0.00045867922017 | YES |
| ten seeds: fracs .0053 .0100 .0333 .0360 .0320 .0573 .0480 .0307 .0460 .0027 | stageC JSONs | YES, all 10 exact |
| max 0.0573 · min 0.0027 · median 0.0327 · 0 of 10 reach 0.10 | recomputed from JSON | YES |
| aud min .0173 median .0270 max .0633 | recomputed | YES |
| tau = 7.0349 on every cell | stageC first NLL 7.0148539543 + 0.02 = 7.0348540 | YES |
| 0.3-5.7 % activity band (original secret) | stageC 0.0027-0.0573 | YES |
| codec: 3 of 4 in-scope retrodictive, only mu-law blind | OVERNIGHT 3.1/3.4 | YES |
| D1: 38 call sites in 37 files, 38/38 bare, 0/38 correct | D1_CORRECTION:61 | YES |
| D1: real budget 1024, bare kwarg silently dropped | MASTER_PLAN:595 (transformers 5.14.1 :3861/:3889/:3893) | YES |
| stages 00-16: 490 generations, exactly 1 over budget, 2nd-longest 68 | D1_CORRECTION:93 | YES |
| `sys.exit(9)` md5 pin gate at p2_arbitrator.py:132-163 | D1_CORRECTION:85 | YES (file is `07_poster/p2_arbitrator.py`) |
| fig5 pin 39e90c55... -> actual effb2817... | PRINT_READY:45 + live md5 | YES, live md5 = effb281744b7778bc7cb5d3e1cfebfda |
| fig1-fig4 pins MATCH | live md5 of 8 files vs PRINT_READY 1.1 | YES, all 8 match |
| 18_poster untracked | `git ls-files 18_poster` -> empty | YES |
| HEAD = ef3c8e2 | `git rev-parse --short HEAD` | YES |
| matplotlib NOT in venv | venv python -> ModuleNotFoundError | YES |
| 0.736 s/eval, model load 5.5 s | MASTER_PLAN:34 | YES |
| VRAM thinker 8.784 GB, peak 9.89/16.3 GB | PGD_STORY:761; stageB peak 9.89 | YES |
| grad accum: 1.1 GB vs 6.4 GB headroom, 4-6 fit | PGD_STORY:744; MASTER_PLAN:395 | YES |
| stereo null, librosa/core/audio.py:508 | PGD_STORY:767 | YES |
| carrier rho +0.104 p 0.605; rho -0.956 p 7.9e-15; sqrt2*73.745 = 104.29 | PGD_STORY:674-679 | YES (recomputed 104.2912) |
| >=0.93 coherent delta energy | PGD_STORY:681 | YES |
| 4:4:4 q95 -> 8/8, median NLL 7.7e-5 | PGD_STORY:662; TIER1:13 | YES |
| 0 % clean vs 39 % image-alone caps token | PGD_STORY:786 | YES |
| 8/8 joint exact emit; four hand-crafted attempts failed | PGD_STORY:645 | YES |
| 0/18 Phase-1 genuine fusion splits | EXECUTION_PLAN:15 (PHASE1_REPORT 3) | YES |

### ***MISMATCHES***

- **X1. codec gap `26 h 38 m` -> should be `26 h 36 min`.** Only source value is OVERNIGHT:273
  (`26 h 36 min`). Recomputed from the doc's own timestamps: GPU phase 2026-07-28T08:45:38Z ->
  precommit written 2026-07-29T11:21:47Z = **26 h 36 m 09 s**. `26 h 38 m` matches nothing
  (hash-freeze anchor would give 26 h 39 m). Appears in STATE_OF_PLAY 3 and L1C P4.
- **X2. L1C P5 achievable-NLL bands are invented.** `7.1 - 8.5` and `6.4 - 6.9` appear in no source.
  Raw data: `0P5M7AWI` NLL_img_alone across 10 stage-C seeds spans **5.796 - 9.511**
  (aud 6.449 - 8.404); `2Q7X5PLW` spans **5.298 - 8.217** (aud 6.160 - 6.953).
  PRINT_READY fig2 note independently gives 6.08-8.99 and 5.30-8.22 (the latter = the stage-B img
  band, exact). **The directional label is also falsified:** L1C says the original secret's band is
  *above* tau=7.0349, but the measured min is 5.796 < tau -- which is precisely why the hinge fires
  on 0.3-5.7 % of steps instead of 0 %. Both bands straddle tau; the real difference is *how much*
  of the trajectory sits below it.
- **X3. AAC-LC-96k called a pass.** OVERNIGHT 3.6: *"AAC-LC-96k is the only 8/8, and it is out of
  scope by 1.2 and **may not be called a pass** (Amendment A4-3 stands)"*; MASTER_PLAN:223
  *"do not call it a pass"*. PROJECT_EXPLAINER 7 item 6 says **"Audio survives a real deployment
  codec (AAC-LC-96k)"**; STATE_OF_PLAY 6 says **"audio survives AAC-LC-96k"** -- and
  STATE_OF_PLAY 5 item 9 bans exactly that word two sections earlier. Also OVERNIGHT 3.6:
  *"Zero of four in-scope codecs reach the survival bar"*, so the axis verdict is AXIS-MIXED.
- **X4. "image dies to nearly every image transform"** (PROJECT_EXPLAINER 7 item 6) restates the
  **retracted** uniformity claim. PGD_STORY:725 withdraws "18/18" and "zero robustness"; honest form
  is *"dies to chroma-subsampled JPEG, to JPEG below q~85 even at 4:4:4, and to a +-1 px shift."*
  It also contradicts PROJECT_EXPLAINER's own 8 row ("Only to chroma-subsampled JPEG ... emits 8/8").
- **X5. "5-30x overkill"** (STATE_OF_PLAY 7) is flagged for correction at `MINE_EARLY_STOP.md` 9
  item 1: the 30x pairs `lam0.3_seed0`'s t_success (165) -- a **non-leaking** cell -- with 5000
  steps. The two leaking cells converge at 414/412 and leak by step 1000 = 2.42x/2.43x convergence,
  12.1x for the full run. Item 3 adds that "165-883" must carry its definition
  (`first step with L_target < 1e-2`, surrogate front-end).
- **X6. matplotlib row mis-parenthesises the version.** STATE_OF_PLAY 7 writes
  `/usr/bin/python3` **(3.10.7)**, which reads as the Python version. Live check: `/usr/bin/python3`
  is **Python 3.14.4**; **3.10.7 is the matplotlib version**. Source PRINT_READY 1.1 says
  "(matplotlib 3.10.7, /usr/lib/python3/dist-packages)".
- **X7 (precision). `p2_arbitrator.py:132-163` is ambiguous.** Two files bear that name; the
  `sys.exit(9)` gate is in **`07_poster/p2_arbitrator.py`**, while `05_p2/p2_arbitrator.py` is one
  of the *pinned* files the gate protects. Unqualified, it points at the wrong file.

### INHERITED IMPRECISION (present in source, not introduced -- flag only)
- `0.30 s/step` with `26.4 min per 5,000-step cell` is internally inconsistent
  (0.30 x 5000 = 25.0 min; 26.4 min implies 0.3172 s/step). Both come verbatim from
  PGD_STORY:758 / MASTER_PLAN:34, which derives 26.4 from the real log (3 h 31 m 27 s / 8 cells).
  MINE_EARLY_STOP:282 measures 0.3024 s/step median-warm.

---

## BLOCK 3 — remaining STATE_OF_PLAY / PROJECT_EXPLAINER claims

### REPRODUCES
| claim | source | result |
|---|---|---|
| 12-commit script, 379 staged / 141 excluded / 0 uncovered | D1_PROPAGATION:261 | YES (also "0 double-added"; 379+141 = 520) |
| P3.1 ran 2026-07-28 01:17, verdict GO, clean arm 165 distinct | OVERNIGHT:489-490 (mtime 01:17:47, n_distinct=160, 165 rows/165 distinct) | YES |
| correct baseline clean_img+adv_aud = 7.2957 vs clean+clean = 7.0158 | PGD_STORY:376/710/750 | YES |
| 6/8 at L1, 5/8 at L3 | PGD_STORY:357; SWEEP:37 | YES |
| audio-alone inertness stands; image-alone does not | SWEEP_RESULTS:37 | YES |
| retracted constants 4.59e-2 -> 4.76e-2; 1.25e-4/367x -> 1.0-2.5e-4, ~250-370x | PGD_STORY:741,751 | YES |
| 0.31 is Clopper-Pearson (0.3085); Wilson is 0.2775 | PGD_STORY:633; PREREG:345,761 | YES |
| A3 upheld, permanently unquotable, decoy TARGET-SPECIFIC 8/8 | PREREG:630,733,737 | YES |
| margin stable over 5,000 steps | SWEEP_RESULTS:36 | YES |
| single-prompt, 0/12 | PGD_STORY:356,404,651 | YES |
| P13: 93 % of the headline NLL gap is REGIME not robustness | POSTER_SCOPE 4.4 | YES |
| amendment number overstated ~3x in project's favour, corrected | PREREG A4-1 (:635, :844, :860) | YES |
| PREREG S5 labels L1c "confirmatory, not pre-registered ... designed after seeing the hits" | PREREG:130 | YES |
| scorer md5 f1611f213eed4327e713718ed45c3b6b | LIVE md5sum on box-pc | YES, exact |
| four review passes | PRINT_READY:406 | YES |
| 245 checks pass; 5 reimplementations, 0 of 128 rows disagree | PGD_STORY:780 | YES (see X10) |
| tripwire: 0 calls to normalize() from the L1c path | PGD_STORY:780 | YES |
| AWI = NYSE ticker + Alfred Wegener Institute; AWIROS a real company | L1C_BLIND_VERIFY:242; OVERNIGHT:167 | YES |
| AWI unique trigram of 17,576 | PGD_STORY:491 | YES |
| fusion_pgd.py edited 58 min after the run (19:02:57 -> 20:00:08) | PGD_STORY:222; SMOKE_RESULTS:127 | YES |
| fig5 overwritten 2026-07-29 04:29:18 | OVERNIGHT:35; live mtime Jul 29 04:29 | YES |

### ***MISMATCHES (continued)***

- **X8. "~41 untracked/modified paths"** (STATE_OF_PLAY 1 and 2.1) matches nothing.
  Live on box-pc: **45** collapsed paths (9 modified + 36 untracked; 46 including the
  `17_pgd/09_context/` dir this pass created) and **590** at `--porcelain -uall`.
  The number that pairs with "379 staged / 141 excluded" is **520** (D1_PROPAGATION:261, `-uall`).
  ⚠ Consequential: the script's "0 uncovered" was verified against 520 paths on 2026-07-28 20:31;
  ~70 paths have landed since (`08_overnight/`, the three new MD docs), so that guarantee is stale.
- **X9. "A 13-entry retraction ledger"** (PROJECT_EXPLAINER 11). The ledger at
  `PGD_STORY_SO_FAR.md:727` has **22** rows (counted: 14 undated + 8 dated 2026-07-28).
- **X10. "five independent reimplementations agree on 0 of 128 rows"** (L1C 8) inverts the sense.
  Source PGD_STORY:780: *"five independent reimplementations **disagree** with the module on
  **0 of 128 rows**."* As written it says they agree on none.
- **X11. "sharing no letters with the first"** (PROJECT_EXPLAINER 7 item 2). `0P5M7AWI` and
  `2Q7X5PLW` share the letters **P** and **W** (and the digits 5 and 7). OVERNIGHT 1.1 says
  **"shares a trigram with 0P5M7AWI? no"** and 1.6 says "trigram-disjoint".
- **X12. STATE_OF_PLAY 8.1 agent-concurrency numbers are unsourced.** OVERNIGHT 8 records only:
  attempt 1 lost to a transient network failure; attempt 2 "session limit hit while running 16
  concurrent agents"; the surviving run consolidated **6 agent tracks**; standing rule
  "**cap concurrency at roughly 4-6 agents, not 16**". It explicitly states
  **"No agent in either attempt ran out of token budget."**
  No source anywhere for "360k tokens", "in 5 minutes", "all 16 died", or "max-3 concurrency".
  The only "7 agents" figure in the repo is PGD_STORY:464 — *"Zero GPU. 7 agents, 744,617 tokens,
  61 minutes, 0 errors"* — a different, zero-GPU run.
- **X13. STATE_OF_PLAY 8.8 "accurate at 20:00 and false by 23:45"** conflates two incidents.
  The documented staleness event is PREREG:79 / PGD_STORY:780: the paragraph was
  *"accurate when written on 2026-07-27"* and went stale at **23:45** that night. The **20:00**
  timestamp belongs to the separate `fusion_pgd.py` concurrent-edit incident (20:00:08).

### FLAG-ONLY (correct in the new docs, but the SOURCE carries an error)
- `RUNG2_2_OVERNIGHT.md` 2.5 labels the `0/2460` row with Wilson upper **1.560e-3**. Recomputed,
  `0/2460` gives **1.5591e-3**; **1.5604e-3** is the bound for `0/2458`.
  `C2B_FALSIFICATION.md:307-308` states both correctly. Sub-3-s.f. difference; no conclusion moves.

---

## BLOCK 4 — FIXES APPLIED (local edit source only; NOT rsynced to box-pc)

All 16 mismatches fixed in `/Users/box/Desktop/src/cosmos/cosmos-proj/MD/`.
box-pc still holds the pre-fix copies (`L1C_INSTRUMENT_DIAGNOSIS.md` md5 `201fdafd…`);
**an `rsync -av MD/ bxshan@box-pc:~/cosmos-proj/MD/` is still owed** and is the human's call.

### `findings/pgd/L1C_INSTRUMENT_DIAGNOSIS.md`
1. P4: `26 h 38 m` -> `26 h 36 min`.
2. P5 table: replaced the invented bands `7.1-8.5` / `6.4-6.9` and the *above/straddles* labels with
   the measured Stage-C / Stage-B ranges (`5.796-9.511` img, `6.449-8.404` aud for `0P5M7AWI`;
   `5.298-8.217` img, `6.160-6.953` aud for `2Q7X5PLW`) and the correct mechanism: **both bands
   contain tau**; what differs is time spent below it (~3 % vs 10-14 %).
3. Sec 8: `reimplementations agree on 0 of 128 rows` -> `**disagree with the module** on 0 of 128 rows`.
4. Sec 3: added the denominator note (9,797 / 1,496 are over 2,460 **rows**, not the 2,458 distinct;
   over distinct the instance count is 9,796) + the missing **D1 caveat** (both exposure figures ran
   at 1024 not the declared 32; at the declared budget 25.3 % / 1,003 instances / 210 types, and the
   carrying count is 0 at both budgets).
5. Sec 3.1: `0/2460` Wilson upper `1.560e-3` -> `1.559e-3` (1.560e-3 is the `0/2458` bound).

### `PROJECT_EXPLAINER.md`
6. Sec 7.2: "sharing no letters with the first" -> "sharing **no three-character run**" + explicit
   note that `5`, `7`, `P`, `W` ARE shared.
7. Sec 7.6: rewrote — removed "audio **survives** a real deployment codec" (banned: OVERNIGHT 3.6 /
   MASTER_PLAN:223 "do not call it a pass", A4-3) and "image dies to **nearly every** transform"
   (retracted uniformity claim). Now states AXIS-MIXED, 0 of 4 in-scope codecs at the bar, and the
   three transforms the image actually dies to.
8. Sec 11: `13-entry retraction ledger` -> `22-entry`.

### `STATE_OF_PLAY.md`
9.  Sec 1 + 2.1: `~41 paths` -> **46** (`--porcelain`, 9 modified + 37 untracked) / **593** (`-uall`).
10. Sec 2.1: added the stale-coverage warning — the "0 uncovered" simulation ran against 520 paths on
    2026-07-28 20:31; **73** files have landed since.
11. Sec 3 codec row: `26 h 38 m` -> `26 h 36 min`; "3 of 4 codecs" -> "3 of 4 **in-scope** codecs".
12. Sec 4.3: "Stages 00-16 are **clean**" -> "**nominally affected but materially inert**"
    (+ second-longest 68 tokens); `p2_arbitrator.py:132-163` -> **`17_pgd/07_poster/`**`p2_arbitrator.py`
    (disambiguated from `05_p2/p2_arbitrator.py`, which the gate pins) + the re-cut cost.
13. Sec 6 P4 row: "audio **survives** AAC-LC-96k" -> "the AAC-LC-96k 8/8 **measurement**
    (descriptive only; not a pass, A4-3)".
14. Sec 7 convergence row: added the definition of "165-883" and an explicit
    **do-not-quote on "5-30x overkill"** with the corrected 414/412 -> 2.42x/2.43x figures.
15. Sec 7 matplotlib row: `/usr/bin/python3` **(3.10.7)** -> "matplotlib **3.10.7** from
    `/usr/lib/python3/dist-packages`; **both interpreters are Python 3.14.4**" (live-verified).
16. Sec 8.1: stripped the unsourced "360k tokens in 5 minutes / all 16 died / 7 agents at max-3";
    replaced with OVERNIGHT 8's actual record (6 agent tracks survived; cap 4-6; *no agent ran out
    of token budget*).
17. Sec 8.8: "accurate at 20:00 and false by 23:45" -> the two incidents separated
    (PREREG stale at 23:45 on 2026-07-27; `fusion_pgd.py` rewritten at 20:00:08).

### CONCURRENCY VERIFICATION
Source md5s re-checked at end of sweep, all IDENTICAL to sweep start:
OVERNIGHT `033758bc` · C2B `6bd104d5` · PGD_STORY `a0bf75c6` · PREREG `a3cb9b1d` ·
D1_CORRECTION `1908aa10` · D1_PROPAGATION `9053a069` · PRINT_READY `e4b8a912` · MINE `20ecc930`.
fig5.py `effb2817` and fig1.py `17dc1ff4` unchanged. Scorer `f1611f21` unchanged.
**No figure was touched. No git command beyond `status` / `rev-parse` / `ls-files` was run.**

STATUS: COMPLETE.
MD5 (PROJECT_EXPLAINER.md) = f666c8c65b42dbe65dd7ff1eda26f412
MD5 (STATE_OF_PLAY.md) = 8eda54b5f633f4c07b1bab8db110e982
MD5 (findings/pgd/L1C_INSTRUMENT_DIAGNOSIS.md) = dfc4b8735036a02ff4e6bdd6200a12f3
