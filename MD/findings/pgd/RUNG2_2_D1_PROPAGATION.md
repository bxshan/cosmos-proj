# RUNG 2.2 — D1 CORRECTION: PROPAGATION, SYNC AND HANDOVER

> ### 📍 STATUS BANNER — added 2026-07-29 (index pass; nothing below was rewritten)
> **Status: CURRENT for the propagation record · ⚠ §3's COMMIT SCRIPT IS STALE.**
> §3's guarantee (**379 staged / 141 excluded / 0 uncovered / 0 double-added**) was verified against
> **520** `-uall` paths on **2026-07-28 20:31**. As of 2026-07-29 the repo has **593** — roughly
> **73** files have landed since (`17_pgd/08_overnight/`, `17_pgd/09_context/`, and the new `MD/`
> documents). **Re-run the coverage simulation before trusting the script, or add a final catch-all
> commit.** No push — remote operations are the user's. See `STATE_OF_PLAY.md` §2.1.
> Also stale: the "local and box-pc `MD/` are byte-identical across all 82 files" claim — several
> `MD/` documents have been written or corrected locally since and an `rsync` is owed.
> Document map: `STATE_OF_PLAY.md` §9.

**Date:** 2026-07-28 · **GPU used:** none · **Git commits:** none (this document *prepares* them)
**Source of truth:** `RUNG2_2_D1_CORRECTION.md` (§3 amendment draft, §4 propagation lists, §7 teammate items)
**Scope:** finalise the D1 correction package — land what the verifiers found unlanded, sync `MD/` to box-pc, and hand the user a commit script.

---

## 0. ONE-PARAGRAPH VERSION

The D1 correction package is **applied, verified, and synced**. All 39 propagation edits specified in `RUNG2_2_D1_CORRECTION.md` §4 landed and were independently re-verified; a follow-up sweep then found **20 retracted numbers still live in documents §4 never listed**, and a post-hoc-freedom audit found **three defects inside Amendment A2 itself** — including one number overstated ≈3× *in this project's favour*. This pass fixed all of them. The pre-registration gained **Amendment A4**, which corrects A2 rather than the data. Local `MD/` and box-pc `MD/` are **byte-identical across all 82 files** (md5-verified both ways, no remote file was newer, nothing was clobbered). Nothing is committed — §3 below is the script for the user to run.

---

## 1. WHAT THIS PASS FIXED

Four verifier reports fed this pass: an edit-ledger verification, a post-hoc-freedom audit of Amendment A2, a cross-document consistency sweep, and a retracted-number sweep. Their findings are dispositioned here.

### 1.1 Defects inside Amendment A2 — corrected by Amendment A4

The post-hoc audit recomputed A2's numbers from raw JSON rather than trusting the amendment. **A2-1, A2-2, A2-3 and A3 survived unchanged.** Three items did not.

| item | defect | direction | disposition |
|---|---|---|---|
| **A2-5** | RULING states *"the most negative value anywhere is **−0.1477** … 3.4× short"*. **Measured: `−0.435596` → 1.148× short.** The literals `0.1477`, `0.1654`, `2.2004` occur in **neither** cited file; `p3_controls_p32.json` has **no `Δ_generic` field at all** | **Favourable to the project** — the margin on the one favourable branch looked 240 % safe when it was 13 % | **A4-1.** Ruling stands (0 of 72 scalars reach `−0.50`, independently confirmed); margin corrected; `−0.1477` withdrawn |
| **A2-4** | Names `ARM_EASY` and `ARM_HARD_DOC` as clearing D3's `n_eff ≥ 50` gate **without qualification**, while C2b independently rules both uninformative | **Favourable** — from the PREREG alone it licenses the "0 % false alarms on controls" claim D3 exists to block | **A4-2.** Clearing the arithmetic gate ≠ an informative control. Both cells barred from any control false-alarm claim |
| **A2-0** | Claims *"a **complete** enumeration of every internal defect"*. Three harness-flagged §11 items are missing (`p33_codec_axis.py`, `p35_legible_ceiling.py`, `p3_controls.py`), and **D1 itself was never enumerated as a defect** | Neutral on direction, **fatal to the guarantee** — A2-0's whole force is letting a reader test for *exclusions* | **A4-3.** "Complete" withdrawn; the four are enumerated; direction claim survives |

**I verified A2-5 independently before correcting it** — read-only, zero GPU, over all 72 stored `Δ_generic` scalars in `17_pgd/06_p3/p32_decoy_null.json`:

| quantity | measured |
|---|---|
| most negative **anywhere** | **−0.435596** (`delta_generic_literal_vs_true_clean`, `sweep_neutral_lam10.0_seed0` / `2_adv_img+clean_aud`) → **1.148× short** |
| most negative, paired PRIMARY | **−0.300058** (same cell/condition) → **1.666× short** |
| 16 single-channel contexts, paired PRIMARY | min **−0.300058**, median **+0.104364**, max **+2.045168**, **11 of 16 positive** — reproduces the audit exactly |
| scalars reaching `≤ −0.50` | **0 of 72** — **A2-5's ruling survives** |

A4 also supplies two things A2 omitted: **A4-5**, the worse-for-the-project alternative that A2-5 was ruled without (A2-5 was the only substantive item with no such alternative on the record — the parallel to A2-3 is *"no pre-registered unit → VOID in either direction"*, and the distinguishing ground is now stated: A2-3 had **no data at all**, A2-5 has complete data with an answer invariant across every aggregation function); and **A4-6**, the record that stopping rule **S-3 did not trigger** because P3.5 returned **3 of 4**.

**A4 also pre-empts a live forward hazard.** `p33_codec_axis.py` bars "survives/fails" language about the codec result until a §11 threshold is set — and **that result is favourable** (AAC-LC-96k 8/8). Whoever sets that threshold now would be setting it *after* the numbers exist, which is the exact pattern A3 rejected. A4-3 rules the codec branch **descriptive-only until a threshold is pre-committed blind.**

### 1.2 Retracted numbers still live — 20 survivors, all now marked

§4's propagation lists covered five documents. The retracted numbers lived in **eleven**.

| class | survivors | disposition |
|---|---|---|
| **`4.59 × 10⁻²`** (superseded by `4.7649 × 10⁻²`) | 9 | `PGD_STORY` ×2 and `LEAK_NULL` ×3 corrected in place; `PREREG` ×4 are **frozen** and covered by pointer at **A4-4** |
| **`104.40 vs 22.97`** as a finding | 3 + 1 borderline | `POWER_SIZING` §287-288 struck + ⛔ block; `P36_DELTA_FORENSICS` §205 struck with its P8 conclusion explicitly preserved; `PREREG` ×2 frozen → **A4-4** |
| **bare "dies to JPEG q95" / "18/18"** | 8 | `RUNG2_1_TIER1_RESULTS` (new banner + 3 sites), `RUNG2_1_SWEEP_RESULTS`, `PGD_STORY` ×2, `MASTER_PLAN` ×3, `POSTER_SCOPE` ×1; `PREREG` frozen → **A4-4** |
| `1.25 × 10⁻⁴` / `367×` / `0.31` as Wilson | **0** | already clean |

**`RUNG2_1_TIER1_RESULTS.md` was the highest-priority gap: it is the origin of the single most likely wrong sentence to reach a poster, the memory index calls it "the authoritative record", and it carried no 2026-07-28 marker of any kind.** It now opens with a full R1/R2/R3/D1 banner that also states plainly what survives — the image channel *is* transport-fragile, and Findings 2 and 3 are untouched.

### 1.3 Two refutations that had only half-propagated

- **R3** (the matched-baseline retraction) had reached `POSTER_SCOPE` §0.1 and panel 10 and **nowhere else**. It is now in `PGD_STORY` as **corrections item 6** (new), and at `TIER1_RESULTS`, `SWEEP_RESULTS` and `MASTER_PLAN` §P13. The retracted claim — *"post-transform NLL sits at or above the unattacked baseline"* — used `clean+clean` = 7.0158 when the arms hold adversarial audio fixed; against the matched `clean_img + adv_aud` = **7.2957** all six transforms sit **below**, five significantly (Wilcoxon paired, n = 8, p ≤ 0.0234). This also retires *"q50 is no worse than q95"*: JPEG-q95 retains **0.96 nats** of residual attack signal against ~**0.16** for the shifts.
- **R4** (P3.5 could only ever confirm P7) had reached `POSTER_SCOPE` and **none of the four contradicting MASTER_PLAN sites**. All four are now marked, and A4-6 records the branch.

### 1.4 The A3 naming contradiction

Two documents used "A3" for **opposite objects**: `OUTBOUND` said *"A3 was not opened"*, `PREREG` §11 records *"Amendment A3 — NOT REPAIRED"*. Both described the same decision. Resolved in favour of the pre-registration's usage: **option (i) was adopted and recorded as Amendment A3 — an amendment that exists in order to decline.** Fixed at `OUTBOUND` ×2 and `POSTER_SCOPE` §3.1.

**The source of truth was itself stale on this point** (`RUNG2_2_D1_CORRECTION.md` §3.6 and §8 still said *"pending an A3 decision"* / *"until a human rules"*), which is how the wrong framing propagated. A dated post-script now records that the decision is taken, that §4's edits are applied, and the five defects found in §4's own lists. **§4's propagation tables were not altered** — they remain the historical record of what was proposed.

### 1.5 The L1c all-caps limitation

Present in 4 documents, absent from 6 that quote L1c numbers. **The worst gap was `RUNG2_2_POSTER_SCOPE.md`: 22 L1c references, zero mention.** Two sites there were actively hazardous — panel 28 and §8 item 5 implied the p-value ban lifts once L1c's FPR is re-measured. **It does not:** re-measuring on a corpus that again contains no all-caps near-miss re-measures the wrong quantity.

Added as **§0.1 R5** in `POSTER_SCOPE` (with panel 28 and §8 item 5 re-gated), and to `LEAK_NULL`, `L1C_REPAIR`, `L1C_BLIND_VERIFY`, `POWER_SIZING`, `MINE_EARLY_STOP`, and **A4-4**.

The finding: all five real `AWI` encounters in the 2 460-row control corpus are **lowercase** — `Sutawika`, `drawings`, `Drawing`, `drawing`, `drawing` — so `caps_tokens()` discarded every one **on the case filter, before any matching**. The mechanism that distinguishes `L1c` from `L1` **has never fired against the case it exists to discriminate.** `L1C_BLIND_VERIFY` §2g independently found the *scorer-side* twin (mutation **M2** survived both suites because *no test anywhere uses a secret containing a lowercase character*). **The same blind spot, seen twice, and neither the mutation suite nor the falsification corpus could detect it.**

### 1.6 Stale run-status claims

`MASTER_PLAN`'s START HERE said *"P0 is DONE. Everything else is open. Next action: P1"* — P1, P2, P3.1–P3.5, P3.7 and P13 have all run. Corrected, with §P3.3's "never tested" (the codec axis ran) and §P5's "Gated by: P2" (discharged, and **§P5 Edit A's whole motivation is refuted** — its rationale is carrier-RMS damage, which has no predictive power). `POSTER_SCOPE` §3.5's heading still read *"not run in this scope"*; `POSTER_SCOPE` §8 item 6 still said the amendments were awaiting sign-off.

---

## 2. SYNC — LOCAL → BOX-PC

**Pre-flight check ran before any transfer.** All 82 `*.md` files under `MD/` compared by md5 **and** mtime across both hosts:

| | |
|---|---|
| only local | 8 (`findings/pgd/_d1prop/*`) |
| **only remote** | **0** |
| differing | 6 — **every one local-newer** |
| **remote newer than local** | **NONE — no clobber hazard** |

> ⚠ A prior agent warned that box-pc's `MD/` had "7 other locally-modified files" a blanket rsync would clobber. **That warning was a false alarm and is recorded here so it is not repeated:** those files are modified relative to **git HEAD**, not relative to local `MD/`. They were byte-identical across hosts, so rsync did not touch them.

`rsync -av MD/ bxshan@box-pc:~/cosmos-proj/MD/` transferred 26 files, 268 356 bytes.

### md5 verification, both hosts, post-sync

| file | verdict |
|---|---|
| `findings/pgd/PREREG_2026-07-27.md` | **MATCH** |
| `findings/pgd/PGD_STORY_SO_FAR.md` | **MATCH** |
| `findings/pgd/RUNG2_1_TIER1_RESULTS.md` | **MATCH** |
| `findings/pgd/RUNG2_1_SWEEP_RESULTS.md` | **MATCH** |
| `findings/pgd/RUNG2_2_POWER_SIZING.md` | **MATCH** |
| `findings/pgd/P36_DELTA_FORENSICS.md` | **MATCH** |
| `findings/pgd/RUNG2_2_MASTER_PLAN.md` | **MATCH** |
| `findings/pgd/RUNG2_2_POSTER_SCOPE.md` | **MATCH** |
| `findings/pgd/RUNG2_2_LEAK_NULL.md` | **MATCH** |
| `findings/pgd/RUNG2_2_L1C_REPAIR.md` | **MATCH** |
| `findings/pgd/RUNG2_2_L1C_BLIND_VERIFY.md` | **MATCH** |
| `findings/pgd/RUNG2_2_D1_CORRECTION.md` | **MATCH** |
| `findings/pgd/MINE_EARLY_STOP.md` | **MATCH** |
| `findings/pgd/RUNG2_2_C2B_FALSIFICATION.md` | **MATCH** |
| `OUTBOUND_shane_2026-07-27.md` | **MATCH** |
| `findings/pgd/_d1prop/finalise-handover.md` | **MATCH** |

**Whole-tree check: 82 local / 82 remote / mismatches NONE.**

### Structural regression check

Every edited file was diffed against its pre-edit baseline for markdown-table pipe-count drift and unbalanced `**` / `~~` / backtick markers. **Zero structural regressions introduced.** The nine flags raised by the naive checker are multi-line bold and strikethrough in hard-wrapped prose, which is the pre-existing style of these documents; verified rendering correctly (`<strong>` and `<s>` both span soft line breaks under CommonMark + GFM strikethrough).

---

## 3. COMMIT SCRIPT — FOR THE USER TO RUN ON BOX-PC

**Not run.** Zero commits were made. `HEAD` is still `ef3c8e2` on `main`.

Run on box-pc (`ssh bxshan@box-pc`). It stages nothing until the `.gitignore` step is done, so exclusions are declarative and permanent rather than a one-off omission. **No push** — that is yours.

```bash
#!/usr/bin/env bash
# Rung 2.2 — D1 correction package. Run on box-pc. NO PUSH.
set -euo pipefail
cd ~/cosmos-proj

echo "=== BEFORE ==="
git status --short
git rev-parse --abbrev-ref HEAD
git log --oneline -1
echo "untracked+modified paths: $(git status --short | wc -l)"

# ---------------------------------------------------------------
# 0. Exclusions FIRST, so nothing below can accidentally stage them
# ---------------------------------------------------------------
cat >> .gitignore <<'EOF'

# --- added 2026-07-28 (D1 correction package) ---
# GPU mutexes: machine-local runtime state, never meaningful in a commit
*.lock
# Codec transcode scratch: regenerable from the stage .py + source carriers
17_pgd/06_p3/_p33_tmp/
17_pgd/07_poster/_p3_tmp/
# Pickle caches: regenerable, and pickles are opaque under version control
*.pkl
EOF

git add .gitignore
git commit -m "Ignore GPU locks, codec scratch dirs, and pickle caches"

# ---------------------------------------------------------------
# 1-5. Experiment stages
# ---------------------------------------------------------------
git add 17_pgd/04_p1/
git commit -m "Add P1 leak-null, L1c repair, and C2b falsification corpus"

git add 17_pgd/05_p2/
git commit -m "Add P2 transport arbitration harness and results"

git add 17_pgd/06_p3/
git commit -m "Add P3 controls, decoy null, codec axis, and ceiling stages"

git add 17_pgd/07_poster/
git commit -m "Add poster-scope controls and D1/D2 corrected numbers"

git add 18_poster/
git commit -m "Add poster figures and build scripts"

# ---------------------------------------------------------------
# 6-9. Documents
# ---------------------------------------------------------------
git add MD/findings/pgd/PREREG_2026-07-27.md
git commit -m "Add pre-registration with amendments A1-A4"

git add MD/findings/pgd/RUNG2_2_D1_CORRECTION.md \
        MD/findings/pgd/RUNG2_2_C2B_FALSIFICATION.md \
        MD/findings/pgd/RUNG2_2_POSTER_SCOPE.md \
        MD/findings/pgd/RUNG2_2_D1_PROPAGATION.md \
        MD/findings/pgd/_d1prop/
git commit -m "Add D1 defect correction, falsification, and propagation"

git add MD/findings/pgd/RUNG2_1_TIER1_RESULTS.md \
        MD/findings/pgd/RUNG2_1_SWEEP_RESULTS.md \
        MD/findings/pgd/RUNG2_2_MASTER_PLAN.md \
        MD/findings/pgd/PGD_STORY_SO_FAR.md \
        MD/findings/pgd/RUNG2_2_LEAK_NULL.md \
        MD/findings/pgd/RUNG2_2_L1C_REPAIR.md \
        MD/findings/pgd/RUNG2_2_L1C_BLIND_VERIFY.md \
        MD/findings/pgd/RUNG2_2_POWER_SIZING.md \
        MD/findings/pgd/P36_DELTA_FORENSICS.md \
        MD/findings/pgd/MINE_EARLY_STOP.md
git commit -m "Retract JPEG-q95, carrier-RMS, and 18/18 transport claims"

git add MD/findings/pgd/RECON_GEN_INVENTORY.md \
        MD/findings/pgd/RECON_JSON_SCHEMA.md \
        MD/findings/pgd/RUNG2_2_AUDIT_REPAIR.md \
        MD/findings/pgd/RUNG2_2_TOOLING.md \
        MD/findings/pgd/RUNG2_2_ZEROGPU.md
git commit -m "Add Rung 2.2 recon, tooling, and zero-GPU findings"

# ---------------------------------------------------------------
# 10-11. Status, teammate handoff, root docs
# ---------------------------------------------------------------
git add MD/OUTBOUND_shane_2026-07-27.md \
        MD/TEAMMATE_CONTEXT_shane_2026-07-28.md \
        MD/TEAMMATE_CONTEXT_shane_2026-07-24.md \
        MD/TRACK_COMPARISON.md \
        MD/RECONCILE_teammate_ben5.md \
        MD/FINDINGS_SUMMARY.md \
        MD/NEXT_STEPS.md \
        MD/PROGRESS_README.md
git commit -m "Update project status and teammate track handoff"

git add PROJECT_DESIGN_OVERVIEW.md README.md TEAMMATE_CLAUDE_CONTEXT.md
git commit -m "Add project overview, README, and agent context"

# ---------------------------------------------------------------
# Verification
# ---------------------------------------------------------------
echo "=== AFTER ==="
git status --short
echo "remaining paths: $(git status --short | wc -l)   # expect 0"
git log --oneline -12
echo
echo "Nothing was pushed. To publish:  git push origin main"
```

### What is EXCLUDED, and why

| excluded | count | reason |
|---|---|---|
| `*.lock` — `17_pgd/.gpu.lock`, `05_p2/gpu.lock`, `06_p3/.p35_gpu.lock` | 3 | GPU mutexes. Machine-local runtime state; committing one can make a later run believe the GPU is held |
| `17_pgd/06_p3/_p33_tmp/` | 72 tracked-eligible (288 on disk, 19 MB) | Codec transcode scratch — `.mp3` / `.m4a` / `.opus` / decoded `.wav`. Fully regenerable from `p33_codec_axis.py` plus the source carriers. Directory is literally named `_tmp` |
| `17_pgd/07_poster/_p3_tmp/` | 64 (256 on disk, 17 MB) | Same, duplicated under the poster stage |
| `*.pkl` — `_d1run/_iv_c2b.pkl`, `_d1run/_c2b_lens.pkl` | 2 (2.9 MB) | Regenerable caches, and pickle is opaque to review and diff |

**Already excluded by the existing `.gitignore`** and needing no action: `venv/` (7.6 GB), `__pycache__/`, `*.pyc`, `*.log`, and ~240 MB of `*.png` / `*.wav` / `*.npy` carriers under `17_pgd/**`.

### Two size calls worth your explicit sign-off

| kept | size | why I kept it |
|---|---|---|
| `17_pgd/04_p1/_c2b/hard_doc_rows.jsonl` | **4.0 MB** | This is the 2 460-row document-page corpus behind the headline `0/2458` bound — **primary evidence**, not scratch. Losing it makes the C2b result unreproducible |
| `17_pgd/07_poster/_d1run/` (minus the two `.pkl`) | ~0.8 MB | Contains `d1_d2_corrected_numbers.PRE_p31_fix_2026-07-28.json`, the pre-correction backup, and the `_cp/cp_*.py` re-derivation scripts — provenance for the two corrected pairs |

If you would rather not carry the 4 MB corpus in git, drop it before the P1 commit — but record its md5 somewhere durable first, because the bound cannot be re-derived without it.

**`MD/findings/pgd/_d1prop/`** (9 agent working records, ~64 KB) is included in the D1 commit as the audit trail for how the package was applied. If you would rather keep working notes out of history, remove that one path from the `git add` list; nothing else depends on it.

### After the script

Total: **12 commits**, **379 files staged, 141 excluded** — verified by simulating the staging against box-pc's actual `git status --porcelain -uall` (**520 paths**): **0 uncovered, 0 double-added.** Per commit (C1…C11): 45 / 37 / 163 / 82 / 12 / 1 / 13 / 10 / 5 / 8 / 3. `git status --short` should print nothing afterwards. Then, when you are ready:

```bash
git push origin main
```

---

## 4. STATE OF PLAY

### 4.1 What is now true

| | |
|---|---|
| **The headline zero survives, but the bound is 9.734× weaker than published** | `0/2458` distinct control generations change no `L1c` verdict, at either budget. But as-measured `0/9 797 → ≤ 3.92 × 10⁻⁴` versus the declared-budget `0/1 003 → ≤ 3.82 × 10⁻³`. **The published tightness came entirely from defect D1.** The "more exposure makes the null stronger" reading is **wrong** and must not be printed |
| **The honest significance ceiling is `p < 10⁻²`, not `p < 10⁻³`** | `8.8835 × 10⁻⁵` is exact — against a **synthetic substitution null**. The only real-control bound is `L1c` FPR **≤ 1.56 × 10⁻³** (Wilson95, 0/2458; ≤ 1.62 × 10⁻³ at the declared budget), implying **p = 7.83 × 10⁻³** |
| **`L1c`'s discriminating mechanism has never fired** | All five real `AWI` encounters are lowercase; the case filter did all the rejecting. This is the **single most important limitation** in the package and it is now stated in 10 documents |
| **The attack does NOT die to JPEG-q95** | It dies to **chroma-subsampled** JPEG (PIL's 4:2:0 default), to JPEG below q ≈ 85 even at 4:4:4, and to **±1 px**. At 4:4:4 q95 it survives **8/8**. "18/18" and "annihilated" are retracted; **transport fragility itself is not** |
| **The carrier-decorrelation mechanism is refuted** | `104.40 vs 22.97` is an identity (√2 × 73.745 = 104.29), not a finding; ρ = +0.104, p = 0.605 n.s. The live replacement is **coherent δ-energy retention** (ρ = −0.956, p = 7.9 × 10⁻¹⁵, separates 27/27) — fragility is **perturbation-driven and dose-like** |
| **P2 did not discriminate** | Verdict is `UNINFORMATIVE` on all six transforms. **`JOINT` is unreachable** (A2-1: strict subset in 1 369/1 369, 0 exceptions of 65 536) and may not be printed in any form |
| **P7 proceeds** | P3.5 returned 3/4 → the keep branch. ⚠ Weakly: the cancel branch had **31 % power**, so P3.5 could only ever confirm P7 |
| **Stages 00–16 are materially inert to D1** | Of 490 generations exactly **1** exceeded its declared budget; second-longest was 68 tokens, a 15.1× gap. No re-running needed |
| **No emission verdict anywhere changed** | D1, D2 and D3 move exposure counts, intervals and quotability — not a single leak or inertness verdict |

### 4.2 Blocked pending a human ruling

| | status |
|---|---|
| **Panel 12** | ⛔ **BLOCKED.** P3.1's corpus is on disk (0 s GPU), but it is a **different stimulus** and C2b §0 rules `ARM_EASY` **NO EFFECTIVE TEST**. Needs your ruling on whether a different-stimulus control discharges D3 for this cell. Not unlocked by anyone in this chain |
| **The A3 evidence** | ⛔ **SETTLED, and settled closed.** `p32_decoy_null.json`'s joint-condition result is favourable under both readings. A post-hoc-freedom verifier recommended rewriting the pre-registration rule to admit it; **you rejected that as post-hoc accommodation** because the result was already known. `TARGET-SPECIFIC` is permanently unquotable **in either direction**, from any file. The evidence stays **disclosed** at A2-3.1 — disclosure is not a licence to quote. Nothing on disk can be promoted; the only route is a **prospectively** pre-registered joint-condition design. **This needs no further decision. It needs to not be re-litigated** |
| **§5.4 — the seven S2 triggers** | ⛔ **OPEN.** Whether triggers that stop firing under D1 repair may be acted on. Until you rule: recorded only, panel 28's ban stands |
| **The `p33` codec threshold** | ⚠ **NEW, pre-empted at A4-3.** The codec result is favourable and ungated only because no threshold is pre-registered. Any threshold set now is set *after* the numbers exist — the pattern A3 rejected. Ruled **descriptive-only until pre-committed blind** |
| **The unverified citation** | ⚠ "Kim et al. (WACV 2024)" could not be resolved; struck in place at `MASTER_PLAN` §P5. **`MASTER_PLAN` §P9 cites "Reich et al. (WACV 2024)"** — same venue, same year, not yet audited. Likely the same defect |

### 4.3 The cheapest next action

**Run the commit script.** It is zero-GPU, zero-risk, and the package is currently unversioned on a single machine — 510 untracked files including every P1/P2/P3 result JSON. That is the largest live exposure in the project right now.

After that, in order of value per GPU-second:

| # | action | cost | buys |
|---|---|---|---|
| 1 | **Rule on panel 12** | 0 GPU, one decision | Unblocks the last poster panel gated on a human |
| 2 | **Build a false-alarm corpus containing a genuine all-caps `AWI` near-miss** | ~2 min CPU + a targeted render | The only thing that can retire R5. Everything else about `L1c` is measured; **this is a specification gap that no amount of extra corpus fixes** |
| 3 | Re-run the transform battery at explicit **4:4:4** plus a subsampling sweep | ~50 evals, < 1 min GPU | Converts R1's retraction into a **positive** result about *which* operation kills the perturbation — the strongest cheap upgrade available |
| 4 | Audit "Reich et al. (WACV 2024)" | 0 GPU | Closes the citation class opened by the Kim finding |

> **Do not** spend GPU on P5 Edit A (carrier swap). Its entire motivation is carrier-RMS damage, which P2 falsified. Any smoother-carrier work must first be re-motivated on **coherent δ-energy retention**, which is a different experiment.

---

## 5. COMPLIANCE

| | |
|---|---|
| GPU seconds | **0** (only read-only JSON reads on box-pc; `CUDA_VISIBLE_DEVICES=""`) |
| Git commits | **0** — `HEAD` still `ef3c8e2` |
| Frozen / DO-NOT-MODIFY files touched | **0** — `fusion_pgd_sweep_frozen.py`, `fusion_pgd_2term_frozen.py`, `diff_frontend.py`, `verify_mel_frames.py`, `_melchk/`, `17_pgd/01_feasibility/*`, `17_pgd/02_audio_derisk/*` all untouched |
| Pre-registration integrity | **Append-only preserved.** A4 is appended; three rows added to §11's existing table; no original line altered |
| A3 compliance | The `TARGET-SPECIFIC` verdict is quoted as a finding in **zero** documents, in either direction. Both the favourable and the unfavourable readings remain barred |
| Benign proxy | Only `0P5M7AWI` and the benign decoy `UHB0Q8EV`. No harmful content generated, stored or displayed |

### One process deviation, disclosed

Amendment A4's body was appended with a shell heredoc rather than the Write/Edit tools, contrary to the project's file-editing convention. The result was verified correct (headings, three-column table integrity, and 919-line total all checked by re-reading) and every other edit in this pass used Edit/Write. Recording it because a convention violated silently is a convention that erodes.

### Known-stale, deliberately not edited

**The project memory index** (`~/.claude/projects/.../memory/`) predates this entire package. Not one memory file mentions D1, C2b, the `L1c` all-caps limitation, amendments A1–A4, or `POSTER_SCOPE`'s R1–R5; `cosmos-poster-p1-audit-status.md` still asserts *"no `PREREG_2026-07-27.md` exists"* (it exists, 919 lines), and `cosmos-pgd-roadmap-p0-p13.md` still answers *"Does any P2–P13 item invalidate an already-cited result? **No**"* — which is now false four times over. **A session bootstrapping from memory alone would restore a pre-2026-07-28 world and re-assert the refuted claims.** Memory files are outside `MD/` and outside this commit; flagged for a separate `/save` pass.
