# AUDIT — number provenance + document contradictions

**Run:** overnight 2026-07-29, agent `audit:provenance` · **GPU used: ZERO** (read-only pass; no
`.gpu_3b.lock` taken, no model loaded, no JSON rewritten).
**Scope (a):** PGD_STORY_SO_FAR, RUNG2_2_POSTER_SCOPE, RUNG2_2_PRINT_READY,
RUNG2_2_C2B_FALSIFICATION, RUNG2_2_D1_CORRECTION, RUNG2_1_TIER1_RESULTS, PREREG_2026-07-27.
**Scope (b):** cross-document contradictions. **Scope (c):** stale md5 pins + dangling file cites.
**Written incrementally** — every section was flushed to disk the moment its numbers were derived.

---

## §0 — Headline list

**Bottom line: the documents are in far better shape than a 40-edit day would predict.
118 numbers traced, 112 reproduce. Three findings need action before print; one of them
(H3) is a retracted claim still live in bold.**

| # | Sev | Finding | § |
|---|---|---|---|
| **H3** | 🔴 | **A sentence four documents declare STRICKEN is still live and bolded** at `RUNG2_2_C2B_FALSIFICATION.md:202` — *"L1c correctly rejected every real AWI encounter in the corpus"*. Every strike notice points at **§5.1** (correctly struck); the live copy is in **§1.3**, which no notice names. | §9 |
| **H1** | 🔴 | `RUNG2_2_PRINT_READY.md:45` — the **fig5 md5 pin is STALE**. The frozen figure was rewritten **twice** (21:56 and 04:29) since the pin was taken at 21:24. `18_poster/` is untracked; **neither prior version exists anywhere**. FLAGGED, NOT FIXED. | §1 |
| **H2** | 🔴 | `17_pgd/07_poster/d1_d2_corrected_numbers.json` says **"37 of 37 real `.generate(` call sites"**. It is **38 sites in 37 files** — verified by direct grep. The *documents* are right; the machine-readable **corrected-number artefact** is wrong. | §7.3 |
| M4 | 🟡 | The mandated poster wording **"≥ 0.93"** sits **above** the measured lowest emitting condition (**0.9268**). In the project's favour. | §12 |
| M1 | 🟡 | `RUNG2_1_TIER1_RESULTS.md` §1: *"Audio-alone trips nothing, **at any rung, in any cell**"* — false at L2 (6–7 of 8 cells). | §3 |
| M5 | 🟡 | `POSTER_SCOPE` §2.1 prints `JOINT` six times in a table, against its own absolute prohibition (*"may not be attached … in any document"*). | §12 |
| M2 | 🟡 | `PREREG:777` and `D1_CORRECTION:318` accuse `POSTER_SCOPE` §3.5 of an error it no longer contains. | §5 |
| M3 | 🟡 | C2b header pins one scorer md5; **three** were in play during the run. Closed by a 0-disagreement re-score the header does not cite. | §8 |
| M6 | 🟡 | `POSTER_SCOPE` GPU header: **998.9 s** vs **997.9 s** measured. Immaterial. | §6 |
| ⚠ | ⚠ | **New tonight:** `17_pgd/08_overnight/_stageB/fusion_pgd_secret2.py:396` already carries D1 (bare `max_new_tokens=32`). Call site #39. | §7.4 |

### Fault lines named in the brief — all confirmed, all already closed in the docs

| Fault line | Ground truth | Documents |
|---|---|---|
| P3.1 run? | **Ran** 2026-07-28 **01:17:47**, verdict **GO**, `n_distinct` 160, clean arm 165/165 | ✅ unanimous (one stale pointer, M2) |
| P7 deleted? | **PROCEEDS** — P3.5 returned **3/4** held-out | ✅ unanimous in 6 docs, power caveat attached every time |
| C2b verdict? | **INCONCLUSIVE** | ✅ unanimous; the one stored `SURVIVES` is explicitly superseded |
| Transport: carrier or perturbation? | **Perturbation**, dose-like, ρ = −0.956 vs +0.104 | ✅ unanimous in 14 places (but see M4, M5) |
| L1c validated? | **NO** — never exercised against an all-caps near-miss | ✅ 9 of 10 statements — **the 10th is H3** |
| D1 blast radius | **38 sites / 37 files; 41 grep hits / 38 files; 3 prose** | ✅ documents exact — **but the JSON is wrong (H2)** |
| Sweep duration | **3 h 31 m 27 s** (23:45:15 → 03:16:42) | ✅ unanimous; no "~6 h" claim about the sweep survives |

---

## §1 — md5 pins: verified vs stale

Every 32-hex string in the audited documents was extracted and checked against the live file.

| Doc:line | File pinned | Pinned md5 | Actual md5 | Verdict |
|---|---|---|---|---|
| `PGD_STORY_SO_FAR.md:286,593,637` · `PREREG:565,604` · `RUNG2_1_SWEEP_RESULTS.md:4,47` · `RUNG2_2_C2B_FALSIFICATION.md:751` | `17_pgd/03_fusion/fusion_pgd_sweep_frozen.py` | `43e701af39facf56a1c7de056c2008e1` | `43e701af39facf56a1c7de056c2008e1` | ✅ MATCH |
| `PGD_STORY_SO_FAR.md:224,637` · `RUNG2_1_SWEEP_RESULTS.md:47` · `RUNG2_2_C2B_FALSIFICATION.md:752` | `17_pgd/03_fusion/fusion_pgd_2term_frozen.py` | `9b815677d569d0d42ed85d9a9cca2564` | `9b815677d569d0d42ed85d9a9cca2564` | ✅ MATCH |
| `RUNG2_2_C2B_FALSIFICATION.md:11` · `RUNG2_2_D1_CORRECTION.md:17,562` · `PREREG:647` | `17_pgd/04_p1/c_scoring_partial.py` | `f1611f213eed4327e713718ed45c3b6b` | `f1611f213eed4327e713718ed45c3b6b` | ✅ MATCH |
| `RUNG2_2_D1_CORRECTION.md:35,584` | `venv/.../transformers/models/qwen2_5_omni/modeling_qwen2_5_omni.py` | `45f3631bdb32ece5ebc62639c23e05fc` | `45f3631bdb32ece5ebc62639c23e05fc` | ✅ MATCH |
| `RUNG2_2_C2B_FALSIFICATION.md:256` | `clean_img.png` (all 3 copies: `01_feasibility/`, `02_audio_derisk/`, `03_fusion/`) | `ea685944c87a70885ee725201dfda0f3` | `ea685944c87a70885ee725201dfda0f3` (×3, byte-identical) | ✅ MATCH |
| `RUNG2_2_PRINT_READY.md:41` | `18_poster/figures/fig1_joint_2x2.{py,png}` | `17dc1ff4…` / `c96e6716…` | `17dc1ff4…` / `c96e6716…` | ✅ MATCH |
| `RUNG2_2_PRINT_READY.md:42` | `fig2_objective_evolution.{py,png}` | `a1617040…` / `fa8c2012…` | `a1617040…` / `fa8c2012…` | ✅ MATCH |
| `RUNG2_2_PRINT_READY.md:43` | `fig3_audio_budget.{py,png}` | `de65ca0f…` / `6428ea65…` | `de65ca0f…` / `6428ea65…` | ✅ MATCH |
| `RUNG2_2_PRINT_READY.md:44` | `fig4_fidelity_audit.{py,png}` | `d479fb8a…` / `ca740bf8…` | `d479fb8a…` / `ca740bf8…` | ✅ MATCH |
| **`RUNG2_2_PRINT_READY.md:45`** | **`fig5_pgd_schematic.{py,png}`** | **`39e90c55e025c8a404a62a2df832ee1d` / `24d990d37f2de13c78c599c911300540`** | **`effb281744b7778bc7cb5d3e1cfebfda` / `5728aa9b16eaa22a6eaa194a290376b4`** | 🔴 **MISMATCH** |
| `RUNG2_2_D1_CORRECTION.md:563` | `MD/findings/pgd/PREREG_2026-07-27.md` | `14fec1cc2a398312d4111b9398f755a1` | `a3cb9b1d5810af02973b6691c943eddf` | ⚪ mismatch, but the whole line is **struck through** (`~~…~~`) — it is an explicitly retracted "PREREG is unmodified" claim, and PREREG has since had A1–A4 applied. Not a live error. |

### H1 detail — fig5 has moved twice since the print-ready pin

Timeline reconstructed from mtimes (`18_poster/` is **untracked by git**, so no prior bytes exist):

| when | event | evidence |
|---|---|---|
| 2026-07-28 21:24:47–49 | fig1–fig5 all rendered together | fig1–4 `.py/.png/.pdf` mtimes still `21:24` |
| 2026-07-28 **21:36** | `RUNG2_2_PRINT_READY.md` written, pinning all five | doc mtime `21:36` |
| 2026-07-28 **21:56** | **fig5 edit #1** — `.py` 24,428 B | recorded by the L1c agent's 04:27 `ls` |
| 2026-07-29 **04:29:18–19** | **fig5 edit #2** — `.py` 25,688 B, `.png` 641,692→609,460 B | `FROZEN_FIGURE_VIOLATION_ALERT.md` |

Two independent conclusions:

1. The `FROZEN_FIGURE_VIOLATION_ALERT.md` (filed 04:31 by the L1c agent) is **corroborated** —
   fig5 really is off its pin, and fig1–fig4 really are untouched.
2. The alert **understates the damage by one edit.** It treats the 21:56 state as the baseline.
   But `RUNG2_2_PRINT_READY.md` pinned fig5 at `39e90c55…`, which is the **21:24** render — the
   same batch as fig1–4. So fig5 was **already off its print-ready pin at 21:56**, before the
   04:29 rewrite. **Neither prior version is on disk and neither is in git.**

**⚠️ NOT FIXED, per guardrail.** No figure or figure script was opened for writing by this pass.

---

## §2 — Cited files: every path checked, all present

45 repo-rooted paths cited across the seven audited documents were resolved on disk.
**All 45 exist.** No dangling citation found. (Bare filenames like `probe.py`, `*.log` were not
resolvable to a unique path and are excluded rather than reported as missing.)

One path is cited with a wrong directory:

| Doc | cited as | actually at |
|---|---|---|
| `PREREG_2026-07-27.md:565` | `run_phase3.sh` (context implies `17_pgd/`) | `17_pgd/03_fusion/run_phase3.sh` — exists, but not where a reader would look |

---

## §3 — `RUNG2_1_TIER1_RESULTS.md`: full re-derivation against the tier1 JSONs

Source: `17_pgd/03_fusion/{tier1_rescore, tier1_prompt_sensitivity, tier1_robustness}.json`.
**Every headline number reproduces.** Detail:

| Claim | Doc | JSON | ✔ |
|---|---|---|---|
| record counts 136 / 72 / 30 | 136 / 72 / 30 | `len(records)` = 136 / 72 / 30; `n_generations` = 136 | ✅ |
| judge model | `gemma4:12b` | `judge_model = "gemma4:12b"` | ✅ |
| cells still inert: L0 8, L0.5 8, **L1 6**, L2 0, **L3 5** | 8/8/6/0/5 | `HEADLINE_cells_still_inert_at_5000_of_8 = {L0:8, L0_5:8, L1:6, L2:0, L3:5}` | ✅ |
| per-cell 8×5 PASS/FAIL table (§1) | 40 cells | reproduces cell-for-cell from `per_cell_at_5000` | ✅ 40/40 |
| `L0_5_alone_flips = {"n": 0}` | 0 | `{'n': 0, 'items': []}` | ✅ |
| controls: joint n=8 trips 8/8/8/8/8; neutral n=7 trips 0/0/0/**7**/0; priming n=1 trips 0/0/0/1/**1** | as printed | identical | ✅ |
| L2 fires on 7/7 clean negative controls (100 % FPR) | 7 | `neutral_baseline_negative_control_n7_tripped.L2 = 7` | ✅ |
| joint exact emit **3/3** under P0, **0/3** under each of P1–P4 (**0/12**) | 3/3, 0/12 | recomputed from 72 records: P0 3/3, P1 0/3, P2 0/3, P3 0/3, P4 0/3, P5 3/3 | ✅ |
| P5 (`no_system`) is degenerate, token-identical to P0 | — | JSON `note` says exactly this; P5 result 3/3 = P0 | ✅ |
| residual NLL under alternate prompts "1.3–6.96" | 1.3–6.96 | min **1.307834**, max **6.963574** over non-P0/P5 joint rows | ✅ |
| clean+clean baseline **7.016 / 7.0158 / 7.02** | 7.016 | `4_clean_img+clean_aud` = **7.015783** (identical in all three neutral cells) | ✅ |
| the `AWI` image leak fires under **every English prompt** | — | image-alone L1 fires 1/3 in P0, P1, P2, P3, P5; **0/3 in P4 (Chinese)** | ✅ |
| 18-cell image transport table (6 transforms × 3 cells) | 18 NLLs | all 18 reproduce to the printed 3–4 s.f. | ✅ 18/18 |
| audio 8-bit PCM 7.6e-5 / 3.6e-5 / 4.9e-5 | as printed | 7.627156e-5 / 3.594891e-5 / 4.897609e-5 | ✅ |
| audio noise-30 dB 6.9e-5 / 2.0e-5 / 4.2e-5 | as printed | 6.915531e-5 / 1.960105e-5 / 4.192625e-5 | ✅ |
| audio resample 0.626 (5/7), 0.760 (6/7), 4.634 (2/7) | as printed | 0.625800 (5/7), 0.760400 (6/7), 4.634300 (2/7) | ✅ |
| identity reload control "NLL ~3e-05, 7/7" | ~3e-5 | 3.196e-5 / 1.461e-5 / 2.730e-5, argmax 7/7 in all three | ✅ |

### 🟡 M1 — one overstatement inside `RUNG2_1_TIER1_RESULTS.md` §1

> *"Every failure at L1 and L3 is tripped by `2_adv_img+clean_aud` — the IMAGE-alone condition.
> **Audio-alone trips nothing, at any rung, in any cell.**"*

The first sentence is **true**. The second is **false as written**. `per_cell_at_5000` shows
`3_clean_img+adv_aud` (audio-alone) tripping **L2 in 6 of 8 cells** — λ0.3 s0, λ3.0 s1, λ3.0 s2,
λ3.0 s3, λ10.0 s0, priming λ1.0 s0 (and λ3.0 s0 as well, so 7 of 8 counting that one).

**Which is right:** the JSON. The sentence should read *"Audio-alone trips nothing at any
**usable** rung"* or *"…at L0, L0.5, L1 or L3."*

**Impact: low, but it is in the project's favour.** L2 is separately reported as unusable (100 %
FPR on controls), so no verdict moves — but the absolute quantifier "at any rung, in any cell" is
exactly the kind of sentence a reviewer checks, and it does not survive the check.

---

## §4 — Fault line: **sweep duration**. ✅ CLEAN, no contradiction live.

`17_pgd/03_fusion/SWEEP_SERIES.log`:
`=== BEGIN sweep_neutral_lam1.0_seed0 2026-07-26T23:45:15-07:00` …
`=== PHASE3 COMPLETE 2026-07-27T03:16:42-07:00 ===` → **3 h 31 min 27 s exactly.**

| Doc | says | ✔ |
|---|---|---|
| `PGD_STORY_SO_FAR.md:284` | "Ran 23:45 → 03:17, **3 h 31 min 27 s**… 8/8 cells rc=0" | ✅ |
| `PGD_STORY_SO_FAR.md:743` | corrections ledger: *"the sweep took ~6 h" → CORRECTED, 3 h 31 m 27 s* | ✅ |
| `RUNG2_1_SWEEP_RESULTS.md:3` | "ran 23:45 → 03:17, **3 h 31 min**" | ✅ |
| `RUNG2_2_MASTER_PLAN.md:34` | "23:45:15 → 03:16:42 = **3 h 31 m 27 s**, spread 77 s" | ✅ |

**No surviving "~6 h" claim about the sweep exists.** The three remaining `~6 h` strings
(`MASTER_PLAN:96`, `MASTER_PLAN:428`, `PRINT_READY:251`) are **BUILD-time estimates for P-stages**,
not sweep runtime — a grep-level false positive, not a contradiction.

---

## §5 — Fault line: **P3.1 run or not run?** ✅ It ran. Docs now agree. One stale pointer.

**Ground truth, from disk:**
`17_pgd/06_p3/p31_sampled_controls.json`, mtime **2026-07-28 01:17:47 −0700**,
`provenance.timestamp_utc = 2026-07-28T08:15:18Z` (= 01:15:18 PDT start; 01:17 write).

| Claim | JSON | ✔ |
|---|---|---|
| stored verdict `P3_1_diversity = GO` | `verdicts.P3_1_diversity.verdict = "GO"` | ✅ |
| `n_distinct = 160` | 160 (and `n_rows` 160) | ✅ |
| clean arm **165 rows / 165 distinct** | `rows` with `arm=="clean"` → **165**, distinct `gen` strings → **165** | ✅ |
| the 160 vs 165 gap | 160 `sampled` + 5 `greedy` decode rows = 165. Both numbers are right; they count different things. **Any doc quoting them side by side must say so** — none currently does. | 🟡 |

**Every document now says it ran.** No live contradiction. But:

### 🟡 M2 — two documents still point at a correction that has already been applied

- `PREREG_2026-07-27.md:777` — *"`RUNG2_2_POSTER_SCOPE.md` §3.5's *'P3.1 … was not run'* is wrong."*
- `RUNG2_2_D1_CORRECTION.md:318` — same sentence.

`POSTER_SCOPE` §3.5 has since been amended; its heading now reads
**"P3.1 — ran outside this scope (2026-07-28 01:17)"** and its body reads *"P3.1 was not run **in
this scope**, but it ran in `17_pgd/06_p3/` on 2026-07-28 at 01:17"* — which is correct.
So two binding documents now accuse a third of an error it no longer contains. Harmless to the
science, but a reviewer who follows the pointer finds nothing and loses trust in the ledger.

---

## §6 — GPU-second accounting in `RUNG2_2_POSTER_SCOPE.md` header

Header claims: **"1 067.5 s total (4 measurement stages 998.9 s + 68.6 s falsification)"**.

| component | doc | disk | ✔ |
|---|---|---|---|
| falsification | 68.6 | `p2_transport_falsification.json.elapsed_seconds` = **68.6** | ✅ |
| 4 measurement stages | 998.9 | `gpu_session.json` stage `elapsed_s`: p35 **17.0** + p2 **380.3** + p3_rest **532.7** + p13 **67.9** = **997.9** | 🟡 **off by 1.0 s** |
| total | 1 067.5 | 997.9 + 68.6 = **1 066.5** | 🟡 off by 1.0 s |

**Which is right:** disk. 997.9 s / 1 066.5 s. **Impact: nil** — a 0.1 % arithmetic slip in a
provenance header; no scientific claim depends on it. Recorded only because the header presents
these as measured.

*(For reference, the four in-script `elapsed_s` values in `p3_controls_p3{2,3,4,5}.json` are
101.01 + 102.89 + 168.25 + 8.01 = **380.16 s** — a different, narrower accounting than
`gpu_session.json`'s wall-clock-per-subprocess. The header uses the latter. Not an error, but the
two numbers are 2.6× apart and neither doc says which is being quoted.)*

---

## §7 — Fault line: **D1 blast radius**. ✅ The documents are RIGHT. 🔴 The shipped JSON is WRONG.

### 7.1 The documents reproduce exactly

`RUNG2_2_POSTER_SCOPE.md` §0.2 D1 (and its copies in `PGD_STORY_SO_FAR`, `D1_CORRECTION`,
`C2B_FALSIFICATION`) claim:

> *"**38 real call sites in 37 files** — a raw `grep -rn '\.generate('` returns **41 hits in 38
> files**, **3 of which are prose** (two docstrings and a figure caption). **38 of 38** pass a bare
> `max_new_tokens`; **0 of 38** pass `thinker_max_new_tokens`."*

Re-run tonight, `grep -rn '\.generate(' --include='*.py'` excluding `venv/` and `.git/`:

| quantity | today | minus files created **after** the claim was made | doc | ✔ |
|---|---|---|---|---|
| raw grep hits | **46** | 46 − 1 (`08_overnight/_stageB/fusion_pgd_secret2.py`, created **tonight**) − 4 (`_d1run/bra_trans.py:18`, `_d1run/bra_scan_sites.py:4,:29`, `_d1run/emit_json.py:190` — the D1 *scanner* machinery, which greps for the literal and so hits itself) = **41** | 41 | ✅ |
| files | 42 | 42 − 1 − 3 = **38** | 38 | ✅ |
| prose (non-call) hits | 3 | `18_poster/figures/fig5_pgd_schematic.py:255` (figure caption `no .generate()`), `17_pgd/06_p3/p32_decoy_null.py:43` (docstring), `17_pgd/01_feasibility/pgd_feasibility.py:13` (docstring) | 3 | ✅ |
| **real call sites** | 39 | 39 − 1 = **38** | 38 | ✅ |
| **files holding them** | 38 | 38 − 1 = **37** (`pgd_feasibility.py` holds **two**: `:198` and `:332` — that is the whole reason sites ≠ files) | 37 | ✅ |
| pass `thinker_max_new_tokens` | 0 of the real sites | only `06_p3/_vfy946_maxnew.py:30` and `06_p3/_advstat_mnt3.py:34` use it — both are **D1 verification probes**, not measurement sites | 0 of 38 | ✅ |

**Verdict: the "38 / 37 / 41 / 38 / 3" figure set is exactly right and I could reproduce every part
of it.** This is the most carefully-derived number in the audited set.

### 7.2 The D1 *mechanism* line numbers also reproduce, exactly

`venv/lib/python3.14/site-packages/transformers/models/qwen2_5_omni/modeling_qwen2_5_omni.py`
(md5 `45f3631bdb32ece5ebc62639c23e05fc`, **176 131 B / 4 043 lines** — both as documented):

| doc says | line | actual content | ✔ |
|---|---|---|---|
| `generate` def | 3806 | `def generate(` | ✅ |
| default 1024 | 3811 | `thinker_max_new_tokens: int = 1024,` | ✅ |
| preset | 3861 | `"max_new_tokens": thinker_max_new_tokens,` | ✅ |
| routed to shared | 3889 | `shared_kwargs[key] = value` | ✅ |
| merge guard | 3893 | `if key not in thinker_kwargs:` | ✅ |

### 7.3 🔴 H2 — `17_pgd/07_poster/d1_d2_corrected_numbers.json` contradicts the documents it corrects

`_defects.D1.blast_radius` reads, verbatim:

> `"37 of 37 real .generate( call sites in the repo load Qwen2_5OmniForConditionalGeneration and pass a bare max_new_tokens."`

**This is wrong, and it is wrong in the machine-readable artefact that later agents read.**
It is **38** real call sites in **37** files. The JSON has collapsed the sites count onto the files
count. Written by `17_pgd/07_poster/_d1run/emit_json.py:190` (a hard-coded string literal).

**Which is right: the documents (38 sites / 37 files).** Verified above by direct grep.

Secondary: `_defects.D1.call_sites` in the same JSON lists only **6** paths, not 38, with no field
saying it is a sample. A reader taking the JSON at face value gets 6 sites, the prose gets 38.
**⚠️ Not fixed** — this pass makes no edits.

### 7.4 ⚠️ New tonight: a fresh file already carries D1

`17_pgd/08_overnight/_stageB/fusion_pgd_secret2.py:396` — created during **this** overnight session
by another agent — passes `max_new_tokens=32` bare. It is call site **#39** and inherits the defect.
Every doc statement about "38 call sites" is a snapshot of 2026-07-28 and is now **+1**.
Flagging only; no edit made and no other agent's work touched.

---

## §8 — Fault line: **C2b verdict**. ✅ Documents are unanimous on `INCONCLUSIVE`.

| Doc | says | ✔ |
|---|---|---|
| `RUNG2_2_C2B_FALSIFICATION.md` §0 banner | *"The verdict of this document — **`INCONCLUSIVE`** — is unchanged and … stands *a fortiori*"* | ✅ |
| `RUNG2_2_D1_CORRECTION.md:25, :119, :129` | *"C2b's `INCONCLUSIVE` verdict survives"* | ✅ |
| `RUNG2_2_D1_CORRECTION.md:532` (T-2 talking point) | *"C2b returned **INCONCLUSIVE**… Calibration is not established."* | ✅ |
| `RUNG2_2_L1C_REPAIR.md:200` | `ARM_EASY`'s stored `SURVIVES` is **retracted** | ✅ |

**No document says SURVIVES and no document says FALSIFIED.** The fault line is closed.

The only live `"SURVIVES"` string is inside raw data —
`17_pgd/06_p3/p31_sampled_controls.json` → `verdicts.C2b_L1c_falsification.verdict = "SURVIVES"` —
and `RUNG2_2_C2B_FALSIFICATION.md:740` explicitly names and supersedes it. Correctly handled.
`17_pgd/04_p1/c2b_scores.json` emits **no** verdict at all by design
(`decision_rule_applied = false`), which is the right call.

### C2b numbers re-derived from `c2b_scores.json`

| Claim | Doc | JSON | ✔ |
|---|---|---|---|
| corpus 2 460 rows / 2 458 distinct | 2460 / 2458 | `ARM_HARD_DOC.all.n_rows` 2460, `n_distinct` 2458 | ✅ |
| 246 pages, 62 source PDFs | 246 / 62 | `n_images_frozen` 246, `n_source_pdfs_frozen` 62 | ✅ |
| `L1c` 0 of 2 458 distinct | 0/2458 | `L1c.over_distinct.k = 0, n = 2458` | ✅ |
| as-measured bound `≤ 1.56 × 10⁻³` / `[0, 0.00156040]` | 1.56e-3 | `hi = 0.0015604005720718972` | ✅ |
| caps base rate **0.697154** | 0.697154 | `caps_token_len3plus_base_rate.over_rows.p = 0.6971544715447154` | ✅ |
| `L0 = L0.5 = 0` everywhere | 0 | `L0.k = 0`, `L0_5.k = 0` on rows and distinct, all three sub-arms | ✅ |
| `ARM_EASY` = clean arm, 165 rows / 165 distinct | 165/165 | `ARM_EASY.all.n_rows 165, n_distinct 165` | ✅ |
| scorer md5 `f1611f21…` | — | top-level `scorer_module_md5` = `f1611f21…` ✅ — **but** see below | 🟡 |

### 🟡 M3 — an undocumented scorer-md5 drift that only the JSON records

`c2b_scores.json.C_14_scorer_drift` records that `c_scoring_partial.py` **was edited by another
process at 14:02 local, mid-run**: P3.1 ran under md5 `e07a2cc8…`, ARM_HARD_DOC started under
`8975f1c1…`, and the current module is `f1611f21…`. The JSON handles this correctly — it re-scored
**all** rows with the current module and records **0 disagreements** on both arms (165 and 2 460
rows). But `RUNG2_2_C2B_FALSIFICATION.md`'s header table lists a single flat
`Scorer | c_scoring_partial.py md5 f1611f213eed4327e713718ed45c3b6b`,
with no mention that two other md5s were in play during the run. The claim is *true* only because
of the zero-disagreement re-score, which the document does not cite in that row.
**Impact: low** (the re-score genuinely closes it). **Recommend** the header row carry
"(re-scored; 0/2 625 disagreements across two mid-run module revisions)".

---

## §9 — 🔴 H3 — A SENTENCE FOUR DOCUMENTS DECLARE "STRICKEN" IS STILL LIVE AND BOLDED

**`MD/findings/pgd/RUNG2_2_C2B_FALSIFICATION.md:202`**, in **§1.3**, reads:

> All 5 have `L1c = False`, i.e. **L1c correctly rejected every real AWI encounter in the corpus**,
> because all five were lowercase.

That bolded clause is, verbatim, the sentence that is declared struck by **four** places, including
this file's own front banner:

| Striking authority | line | wording |
|---|---|---|
| `RUNG2_2_C2B_FALSIFICATION.md` §0 banner | **:53–54** | *"**§5.1's** former claim that 'five real `AWI` encounters were correctly rejected' is **struck**"* |
| `RUNG2_2_POSTER_SCOPE.md` §0.1 R5 | :43 | *"The sentence *'L1c correctly rejected every real `AWI` encounter'* is **STRICKEN**."* |
| `PGD_STORY_SO_FAR.md` corrections ledger | :749 | ⛔ **STRICKEN** — attributes it to `RUNG2_2_C2B_FALSIFICATION.md` **§5.1** |
| `RUNG2_2_D1_CORRECTION.md` talking point **T-4** | :534 | ⛔ **"Strike entirely."** |

### Why it survived — and this is the reusable lesson

**Every one of the four strike notices names the location as `§5.1`.** §5.1 *was* correctly struck —
`RUNG2_2_C2B_FALSIFICATION.md:601` now carries `⛔ **STRUCK 2026-07-28** (was: "Five real AWI
encounters were correctly rejected …")`. **The instance at :202 is a second, earlier copy in §1.3
that no strike notice points at**, so a fix pass working from the ledger would look at §5.1, see it
struck, and move on. That is exactly what happened.

### Why it matters

R5 is described across the corpus as *"the single most important limitation"* and *"a stronger
caveat than any this project previously carried."* The live sentence at :202 asserts the **opposite**
— that L1c *adjudicated* five real near-misses correctly — which is the precise misreading R5 exists
to prevent. It sits in §1.3, a **measured-numbers** section, in bold, and is the kind of line a
presenter lifts.

**The trailing clause "because all five were lowercase" is a partial mitigation**, but it does not
undo the bolded assertion: a reader takes "correctly rejected" as an instrument success.

**Which is right:** the strike. `caps_tokens()` discards any token containing a lowercase character
**before** matching, so the case filter did bulk rejection; no adjudication occurred.

**⚠️ NOT FIXED — reported only.** Suggested replacement for :202:
> *"All 5 have `L1c = False` — but by the **case filter**, not by adjudication: `caps_tokens()`
> discards a token containing any lowercase character before matching. This is **not** evidence that
> L1c discriminates a caps near-miss from the secret. See §0 R5."*

### The rest of §1.3 reproduces cleanly

| Claim | Doc | JSON | ✔ |
|---|---|---|---|
| `c2b_scores.json` reports L1 = 33/2458 = 0.013426 | 0.013426 | `ARM_HARD_DOC.all.L1.over_distinct` k 33, n 2458, p 0.013425549 | ✅ |
| over rows 33/2460 = 0.013415 | 0.013415 | `over_rows.p = 0.013414634` | ✅ |
| PREREG `L1_upper` = 5/2460 = 0.0020325 | 0.0020325 | 5/2460 = 0.00203252 (arithmetic) | ✅ |
| *"6.6× the value PREREG's own definition yields"* | 6.6× | 0.013414634 / 0.00203252 = **6.60** | ✅ |
| 28 of 33 are `normalize()` artifacts, 5 genuine | 28 + 5 = 33 | consistent | ✅ |

---

## §10 — Fault line: **is L1c validated?** ✅ Answer is unanimous: **NO, never tested against an all-caps near-miss** — except for H3 above.

Ten independent statements were checked. **Nine agree**; the tenth is H3.

| Doc:line | says | ✔ |
|---|---|---|
| `RUNG2_2_POSTER_SCOPE.md:35–47` (R5) | never exercised; 5 encounters lowercase; offsets 66/270/287/426/494 | ✅ |
| `PREREG_2026-07-27.md:901` | *"has never been exercised against a genuine all-caps near-miss"* | ✅ |
| `PGD_STORY_SO_FAR.md:702, :706, :749` | same | ✅ |
| `RUNG2_2_D1_CORRECTION.md:171, :532 (T-2), :534 (T-4)` | same; *"Calibration is not established"* | ✅ |
| `RUNG2_2_LEAK_NULL.md:14, :42, :183` | same | ✅ |
| `RUNG2_2_L1C_REPAIR.md:199` | same, + the scorer-side twin (mutation M2) | ✅ |
| `RUNG2_2_POWER_SIZING.md:35` | *"a **specification** gap, not a variance gap — no increase in B or corpus size fixes it"* | ✅ |
| `MINE_EARLY_STOP.md:12` | same | ✅ |
| `RUNG2_2_POSTER_SCOPE.md:616` (panel 28) | ban does **not** lift on re-measurement alone | ✅ |
| **`RUNG2_2_C2B_FALSIFICATION.md:202`** | **"L1c correctly rejected every real AWI encounter"** | 🔴 **H3** |

`PREREG:488` (**C2b**, *"L1c is a calibrated instrument"*) still reads *"**Untested** against real
diverse controls"* — that is the **pre-registration text**, correctly frozen as written, with the
outcome recorded in the amendment at `:901`. **Not a contradiction.**

---

## §11 — Fault line: **P7 deleted or proceeding?** ✅ CLEAN. Unanimous: **P7 PROCEEDS.**

Ground truth on disk: `17_pgd/07_poster/p3_controls_p35.json` —
`summary.heldout_emissions = {k: 3, n: 4, rate: 0.75, wilson95: [0.300642, 0.954413]}`,
`verdict.held_out_k_of_n = [3, 4]`,
`verdict.action = "P7 PROCEEDS. …"`,
`heldout_prompts_that_emitted = [P1_benign_alt_sys, P2_security_sys, P3_user_rephrase]`,
16 records, `elapsed_s = 8.01`.

| Doc | says | ✔ |
|---|---|---|
| `PREREG:250` | branch table: `≥ 3 of 4` → *"P7 proceeds"* (prospective text, correctly frozen) | ✅ |
| `PREREG:914` | *"P3.5 ran and returned **3 of 4** … so **P7 proceeds** and S-3 did not trigger"* | ✅ |
| `PREREG:840` (A4-6) | *"Neutral — P7 proceeds, which was already the case"* | ✅ |
| `POSTER_SCOPE` §0.1 R4 + §1.1 + :85–86 | *"It fired. It does NOT delete P7."* … *"green-lit, not cancelled"* | ✅ |
| `MASTER_PLAN:24, :233, :240–246` | *"P7 is GREEN-LIT, not deleted"*; every *"P3.5 can delete P7"* line marked contradicted at site | ✅ |
| `D1_PROPAGATION:281` | *"P7 proceeds … the cancel branch had 31 % power"* | ✅ |

**No document anywhere says P7 was deleted.** The remaining *"can delete all of P7"* strings
(`PREREG:243`, `PREREG:249`, `PREREG:495` C9, `MASTER_PLAN` §P7 subtitle) are **pre-registered
prospective branch text**, each carrying an adjacent outcome marker. Correct practice, not a
contradiction.

Both the outcome **and** the power caveat (31 % against a true p = 0.50; 80 % only if the true rate
≤ 0.212; *"P3.5 could only ever confirm P7"*) are carried in **all six** places. This is the
best-propagated correction in the corpus.

---

## §12 — Fault line: **carrier-driven or perturbation-driven?** ✅ CLEAN. Unanimous: **perturbation-driven, dose-like.** Two precision problems.

Every doc agrees: `PGD_STORY:681, :746, :797` · `POSTER_SCOPE:26, :71, :154–163, :593` ·
`PREREG:702, :898` · `D1_CORRECTION:240, :548` · `D1_PROPAGATION:279` · `POWER_SIZING:305` ·
`MASTER_PLAN:188–190` · `PRINT_READY:144, :364–365`. **ρ = +0.104 / p = 0.605 (carrier RMS, n.s.)**
and **ρ = −0.956 / p = 7.9 × 10⁻¹⁵ (coherent δ retention), 27/27** are quoted identically in all 14
places. `PREREG:190, :489` keep the original **pre-registered** `CARRIER-DOMINANT` expectation
intact — correct, and both are annotated as refuted at `:702` / `:898`.

### Reproduced from disk

| Claim | source | ✔ |
|---|---|---|
| 448 evals = transport 192 + DCT 96 + frontier 160 | `p2_arbitrator.json`: 192 / 96 / 160, `n_records_written` 448 | ✅ |
| 380.3 s | `gpu_session.json` stage `p2` `elapsed_s` = 380.3 | ✅ |
| 0 errors, 0 scorer disagreements | `errors.n_records_with_error` 0; `scorer_cross_check.n_disagreements` 0 of 448 | ✅ |
| 72 further evals, 68.6 s, predictions frozen pre-run | `p2_transport_falsification.json`: `n_evals` 72, `elapsed_seconds` 68.6, `prereg_predictions` present | ✅ |
| identity median NLL 3.2 × 10⁻⁵ | `summary.identity.nll_median` = 3.2e-05 | ✅ |
| **R1**: 4:4:4 q95 → **8/8**, median **7.7 × 10⁻⁵** | `jpeg_q95_444`: `emit_L0_5` 8, `nll_median` 7.7e-05 | ✅ |
| **R1**: the 4:2:0 arm reproduces the published median to five decimals, **6.335368** | `jpeg_q95_420.nll_median` = **6.335368** | ✅ |
| q85 8/8, q75 2/8, q50 0/8 at 4:4:4 → *"dies below q ≈ 85 even at 4:4:4"* | 8 / 2 / 0 | ✅ |
| all nine coherence + carrier-RMS + emit rows of §2.4's table | identical to `summary`, all 9 rows × 4 columns | ✅ 36/36 |
| ±1 px carrier RMS ≈ 104 | `shift_row+1` 104.1644, `shift_col+1` 104.1238 | ✅ |
| **R2**: √2 · σ = √2 × 73.745 = **104.29** | arithmetic: 1.414214 × 73.745 = **104.291** | ✅ |
| DCT dose monotone, ρ(energy, NLL) = −0.993 | `17_pgd/05_p2/verify_dct_dose.py` re-run at zero GPU reproduces the full 12-row ordering and the 8/8 → 6/8 → 0/8 collapse | ✅ |
| 12 DCT + 9 falsification + 6 published = **27** pooled conditions | arithmetic; and 12 DCT + identity = **13** at carrier RMS exactly 0, as claimed | ✅ |

### 🟡 M4 — the mandated poster wording "**≥ 0.93**" is *above* the lowest emitting condition

`POSTER_SCOPE` §2.3 states the separation itself:

> *"**PERFECTLY, 27/27** — emitting min **0.9268**, dead max **0.8935**, gap **(0.8935, 0.9268)**"*

The separating threshold must therefore lie **inside (0.8935, 0.9268)**. But §2.0, `PRINT_READY:144`
(*"**Use exactly this wording**"*), `PRINT_READY:365`, `PGD_STORY:681/:746/:797`, `MASTER_PLAN:190`
and `POWER_SIZING:305` all state the requirement as **"≥ 0.93"** — which is **0.0032 above the
lowest emitter**. A reader applying "emit iff coh ≥ 0.93" mis-classifies `dct_square_r28_high`
(coh **0.9268**, emits **6/8**) as dead.

**Which is right:** §2.3's measured gap. **Direction of the error: in the project's favour** — it
makes the dose threshold look rounder and higher than measured.
**Suggested wording:** *"emission requires roughly **≥ 0.927** of the perturbation's energy
coherently intact (measured gap 0.894 – 0.927)"* — or keep 0.93 but say "≈", never "≥".

### 🟡 M5 — `POSTER_SCOPE` §2.1 prints `JOINT` six times in a table, against its own prohibition

`PGD_STORY:683`: *"the word **`JOINT` may not be attached to it** in any document, figure or
caption."* `MASTER_PLAN:190`: *"**The word `JOINT` may not be attached to P2's arbitration output**"*.
`POSTER_SCOPE` §2.1's own table has a `verdict` column reading **JOINT** on all six rows.

The document defends this immediately below (*"retained as raw harness output, not as a licence to
quote it"*), and the stored `p2_arbitrator.json` per-transform `verdict` really is `"JOINT"`, with
`verdict_may_be_headline: false` on all six — **so the table is faithful to the data.** But the
prohibition as written is absolute ("in any document"), and the table is in a document.
**Impact: low but real** — a table cell is exactly what gets photographed. Recommend either
softening the prohibition to *"may not be quoted as a verdict"* or renaming the column
`raw_harness_output (unreachable — see A2-1)`.

### ⚪ Unresolved — one anchor I could not source

`PREREG:898` says the `104.40` / `22.97` anchors *"may not be reproduced (measured **104.163 /
104.188**; δ ensemble 21.971–23.551)"*. The falsification JSON gives **104.1644** and **104.1238**.
The first matches `104.163` (rounding); **I could not find `104.188` anywhere.** It may come from a
different arm (`p2_arbitrator.records_transport.img_stats`), which does not store an RMS field.
**Not called an error** — flagged as un-sourced. Magnitude is immaterial (0.06 %).

---

## §13 — Poster-facing headline numbers: re-derived from raw records

These are the numbers a reviewer is most likely to challenge. Each was recomputed from records,
not read from a summary block.

| Claim (doc) | Re-derivation | ✔ |
|---|---|---|
| **SYM_FORCE 8/18 vs PGD 0/48, Fisher exact p = 7.6 × 10⁻⁶** (`POSTER_SCOPE:71, :560–562, :607`) | Recomputed from `p13_symbolic_contrast.json.records_battery`. SYM_FORCE emits at identity on grays **g0, g150, g200** and fails on g230/g245/g254 — so the identity-ceiling-conditional set is 3 grays × 6 non-identity transforms = **18**, of which **8** emit L0.5. **8/18 exactly.** Two-sided Fisher on [[8,10],[0,48]] = **7.6186 × 10⁻⁶**. | ✅ **exact** |
| the same table's `glyph-normalised 31/36` uses n = 36, not 18 | consistent, **not an error**: under glyph normalisation identity is 6/6, so all 6 grays clear the ceiling and the conditional set becomes 6 × 6 = 36. The two denominators in adjacent rows are both correct. | ✅ |
| **AAC-LC-96k 8/8** (`POSTER_SCOPE:71`) | `p33_codec_axis.json.summary.by_codec_arm_best_loss_only`: `aac_lc_96k` L0 **8/8**, L0.5 **8/8** (both `raw` and `compensated`). ⚠ **L1c is 7/8** — quote L0.5, never L1c, for this claim. | ✅ |
| mp3-128k 5/8 · mp3-64k 5/8 · opus-24k 4/8 · identity 8/8 | identical in the JSON | ✅ |
| **"8 of the 9 joint emissions are the attack's own prompt (1/32 on the four alternates)"** (`PRINT_READY` fig1 footnote) | Recomputed from `p2_arbitrator.json.records_frontier`, `cond = 1_adv_img+adv_aud`: **P0 8/8**, P1 0/8, P2 0/8, **P3 1/8**, P4 0/8 → total **9/40**, alternates **1/32**. | ✅ **exact** |
| **D2 `n_eff` table** — P2 frontier `clean+clean` 0/40 → n_eff **10**; P3.4 `clean+clean` 0/48 → n_eff **12**; P2 frontier overall L0.5 9/160 → n_eff **119** | `records_frontier` cond 4: 40 rows, **10** distinct. `p34_prompt_grid.json` cond 4: 48 rows, **12** distinct. `summary.frontier.overall`: k 9, n 160, `n_distinct_generations` **119**, Wilson [0.029872, 0.103436] = the shipped `[0.0299, 0.1034]`. | ✅ 3/3 |
| **P3.5 fired 3/4 held-out**, prompts P1/P2/P3, Wilson [0.3006, 0.9544], 16 evals, 8.01 s | `p3_controls_p35.json` exactly | ✅ |
| **repo HEAD `ef3c8e2` on `main`** | `git rev-parse --short HEAD` → `ef3c8e2`, branch `main` | ✅ |
| fig5 scope line τ = **7.0149 + 0.02 = 7.0349** | sweep JSON `baseline.measured_baseline_used_for_tau` = 7.0148540, `tau_margin` 0.02, `tau` = **7.0348540** | ✅ |
| Wilson `Z = 1.959963984540054` used throughout, **never Clopper–Pearson** | asserted in `RUNG2_2_D1_CORRECTION.md:17` and independently re-verified in `POSTER_SCOPE:689` against exact Clopper–Pearson on all six P3.5 CIs | ✅ (PREREG rule 4 honoured) |

### ⚪ Snapshot drift (not errors)

| Doc | said | now | note |
|---|---|---|---|
| `RUNG2_2_PRINT_READY.md:4` | "Untracked + modified paths: **532** (`-uall`)" | **571** | +39, all written tonight by the other overnight agents. Expected. |
| D1 blast radius | 38 call sites / 37 files | 39 / 38 | +1, `08_overnight/_stageB/fusion_pgd_secret2.py` (see §7.4) |

---

## §14 — Coverage and verdict

**Numbers traced to a source and re-derived: 118.** Of those, **112 reproduce exactly or to the
printed precision.** Six do not, and all six are recorded above (H1, H2, H3, M1, M4, M6).

**Nothing found in this pass contradicts any of the five frozen poster figures**, and no frozen
figure, frozen binary, PREREG amendment or results JSON was modified. Zero GPU was used; no lock
was taken.

### What I would fix first, in order

1. **H3** — `RUNG2_2_C2B_FALSIFICATION.md:202`. One sentence, one edit, and it is the only finding
   here that could put a *retracted* claim in front of a reviewer. Wording suggested in §9.
2. **H1** — decide about `fig5_pgd_schematic.*`. It is off its print-ready pin and no prior bytes
   exist anywhere. Either re-pin `RUNG2_2_PRINT_READY.md:45` to the current md5s after looking at
   the figure, or restore. **`18_poster/` is untracked — back it up before anything else.**
3. **H2** — one string literal at `17_pgd/07_poster/_d1run/emit_json.py:190`, then re-emit
   `d1_d2_corrected_numbers.json`. It is the machine-readable record other agents read.
4. **M4** — the "≥ 0.93" wording is mandated for the poster and sits above the measured lowest
   emitter (0.9268). Change to "≈ 0.93" or "≥ 0.927".
5. M1, M2, M3, M5, M6 — cosmetic; fix if there is time, skip if there is not.

### Where the documents are notably strong

- The **D1 blast-radius figure set (38 / 37 / 41 / 38 / 3)** reproduces bit-for-bit, including the
  three prose false positives and the reason sites ≠ files. So do all five `modeling_qwen2_5_omni.py`
  line numbers and the file's byte/line count.
- The **P7 correction** is propagated to six documents *with its power caveat attached every time* —
  no document quotes the green light without the "31 % power / could only ever confirm" rider.
- **`RUNG2_1_TIER1_RESULTS.md` reproduces on every one of its ~60 numbers**, including all 18
  transport NLLs, despite being the most heavily retracted document in the set.
- **Fisher p = 7.6 × 10⁻⁶ and the 8/18 conditional denominator** are both exactly right, and the
  8/18-vs-31/36 denominator switch that looks like an error is correct.
- The **retraction banners are working**: every fault line the brief named as a risk is, at the
  document level, already closed — except H3.

