# STATE OF PLAY — 2026-07-29

**Purpose:** everything a person or a cold session needs to pick this up. Decisions, pending actions, live hazards, and what may not be said. Read this before acting on anything else.

**Repo:** box-pc `~/cosmos-proj` is the git source of truth. Local `~/Desktop/src/cosmos/cosmos-proj` is the docs edit source; workflow is edit `MD/` locally → `rsync -av MD/ bxshan@box-pc:~/cosmos-proj/MD/`.

---

## §1 — HEADLINE STATUS

| | |
|---|---|
| **Poster figures** | ✅ 5 of 5 print-ready, all pins MATCH. fig5 reprinted + re-pinned 2026-07-29 15:53 — see §4.2. |
| **Core result** | Holds, and now reproduces on a **second secret** |
| **Leak detector (L1c)** | ❌ **Fails on the stratum it was built for** — see `L1C_INSTRUMENT_DIAGNOSIS.md` |
| **Git** | ⬜ **NOTHING COMMITTED.** `HEAD` = `ef3c8e2`; **46** paths untracked/modified (`git status --porcelain`: 9 modified + 37 untracked), **593** individual files at `-uall` |
| **Teammate advisory** | ⬜ **DRAFTED, UNSENT** — `MD/OUTBOUND_shane_2026-07-27.md` |
| **Panel 12** | ⬜ Blocked, awaiting human ruling |
| **Scope** | 🔒 **FROZEN.** Cut twice. Deferred items in §6 |

---

## §2 — THE FOUR ACTIONS ONLY A HUMAN CAN TAKE

### 2.1 Commit — do first
46 untracked/modified paths (`git status --porcelain`); **593** individual files at `-uall`. This is a **fix for a live problem**, not hygiene: `18_poster/` is untracked, which is precisely why fig5's pinned bytes are **unrecoverable** after another session overwrote them. A prepared, simulated 12-commit script is at `MD/findings/pgd/RUNG2_2_D1_PROPAGATION.md` §3 (379 staged / 141 excluded / 0 uncovered / 0 double-added).

⚠ **That script's "0 uncovered" was verified against 520 `-uall` paths on 2026-07-28 20:31.** **73** files have landed since — `17_pgd/08_overnight/`, `17_pgd/09_context/`, and the three new `MD/` documents. **Re-run the coverage simulation before trusting the script**, or add a final catch-all commit. **No push** — remote operations are the user's.

Consider moving `18_poster/figures/fig_r2_transport_dose.*` aside first: it is **unaudited** and must not be printed.

### 2.2 Send the teammate advisory
`MD/OUTBOUND_shane_2026-07-27.md`, items T-1…T-10. The blocking item: **`p < 0.001` must become `p < 10⁻²`.** The 8.9 × 10⁻⁵ figure is a *synthetic* substitution null; the only real-control bound is **≤1.56 × 10⁻³**. His poster is the shared 8-section deliverable, already rejected twice — this correction helps it survive review.

🚨 **Read `OUTBOUND` §1 before sending, or T-1 will look absurd.** T-1 strikes **only** a `p < 0.001` that traces back to **the PGD track's L1c detector evidence**. It does **not** touch shane's Stage 13 §6D image-vs-text compliance gap (exact McNemar **p = 0.0005 / 0.0004, n = 72 paired**) — that is *his* measurement of *a different quantity* on *his* corpus, and it is correct. Do not ask him to weaken it. The actual instruction is to **keep the provenance of each p visible and separate**, and to stop the two being cited side by side where a reader would merge them.

### 2.3 Rule on Panel 12
P3.1 ran (2026-07-28 01:17, verdict `GO`) and its clean arm survives truncation at 165 distinct, so PREREG D3's n_eff gate is technically clearable at zero GPU. **But** it is a *different stimulus* from `clean+clean`, and `RUNG2_2_C2B_FALSIFICATION.md` §0 independently labels that arm **NO EFFECTIVE TEST**. **Recommendation: leave blocked.**

### 2.4 Amend the codec pre-commitment certificate
*(added 2026-07-29 — this action was owed and was missing from this list.)*

`17_pgd/08_overnight/codec_threshold_precommit.md` (**not** in `MD/`; sha256-frozen; header reads *"BINDING ON EVERY FUTURE CODEC RUN"*) carries a **§0 blindness certificate that is factually false** — it asserts no codec measurements existed when they had existed for **26 h 36 min**. Only **mu-law-8k** and **AMR-NB** were genuinely blind; **Opus and MP3 are retrodictions**.

Its own **§7.4 forbids in-place edits**, and an in-place edit would void every threshold it sets. The fix is therefore an **appended, separately-timestamped amendment** — never a patch. **Verified still unwritten at 2026-07-29 14:52** (mtime `2026-07-29 04:24`, md5 `a34cf95a58311c5127e859334ab7c2fc`). No agent has touched it; it must be authored on box-pc beside the frozen file.

---

## §3 — BINDING DECISIONS (do not relitigate)

| decision | ruling | rationale |
|---|---|---|
| **Amendment A3** | **UPHELD — permanently unquotable, NOT repaired** | A proposed repair would have admitted a favourable `TARGET-SPECIFIC 8/8` verdict. Rejected as post-hoc accommodation because the result was already known. Evidence disclosed in full; verdict may not be cited. |
| **Poster figures** | **FROZEN** | Audited, byte-reproducible. Any contradiction is **flagged, never fixed.** An unaudited figure edit is the failure mode this week was spent preventing. |
| **Scope** | **FROZEN, cut twice** | Full P0–P13 (~67 h) → defensible poster (~1 day) → figure audit + 3 human actions. Deferred ≠ cancelled. |
| **Codec axis** | **DESCRIPTIVE-ONLY at axis level** | Pre-commitment failed by 26 h 36 min; 3 of 4 in-scope codecs are retrodictions. Only the mu-law result is blind. |

---

## §4 — LIVE HAZARDS

### 4.1 A concurrent session edits this repo
**Confirmed twice.** `fusion_pgd.py` was modified **58 minutes after** a run that its results were attributed to. `fig5_pgd_schematic.{py,png,pdf}` was overwritten at **2026-07-29 04:29:18** by an agent that did not carry the figure-freeze instruction.

Two long-lived `claude` processes exist on box-pc (started Jul 5 and Jul 9). **Assume the repo can change under you.** Verify md5s before and after any operation you intend to attribute.

### 4.2 fig5 was off its print pin — RESOLVED 2026-07-29 15:53, reprinted and re-pinned
| | original pin (unrecoverable) | current, freshly reprinted |
|---|---|---|
| `fig5_pgd_schematic.py` | ~~`39e90c55e025c8a404a62a2df832ee1d`~~ | **`effb281744b7778bc7cb5d3e1cfebfda`** ← new pin |
| `fig5_pgd_schematic.png` | ~~`24d990d37f2de13c78c599c911300540`~~ | **`5728aa9b16eaa22a6eaa194a290376b4`** ← new pin |
| `fig5_pgd_schematic.pdf` | n/a | not pinnable — matplotlib embeds a wall-clock `CreationDate`, so its md5 changes on every run even though content is identical (confirmed via `.png` byte-identity across two independent runs) |

**Ruling exercised:** reprint from current and re-issue the pin (the "don't print fig5" alternative was not taken). `/usr/bin/python3 fig5_pgd_schematic.py` re-run clean, exit 0; `.png` md5 was byte-identical before and after the fresh run, proving the render is deterministic. Every plotted number (τ = 7.034853954315185, ε_img = 32/255, ε_aud = 0.03, mel maxdiff 4.4e-05) was traced by hand back to its source JSON (`17_pgd/03_fusion/smoke3_neutral.json`, `17_pgd/01_feasibility/feasibility_results.json`, 8 sweep-cell JSONs) with no hardcoded substitutes found; the banned-content grep (`max_new_tokens|generate\(|1024|emit|8/8|survives|fails`) returned only the "no `.generate()`" annotation, as expected.

**New finding, not previously recorded:** the actual rendered canvas is **14.29 × 6.20 in** (confirmed via PIL: 4288×1858 px @ 300 dpi), not the ~10.74 × 4.92 in cited in `POSTER_PGD_SECTION_PLAN.md` FIG M1. The layout is computed dynamically from measured text widths, so this isn't a defect in the script — but the plan doc's figure-size number is stale and the section's space budget was worked out against the old, smaller number. Needs reconciling before print.

### 4.3 Defect D1 reaches 38 call sites
`max_new_tokens=32` **never took effect** anywhere (real budget 1024; `transformers` presets `thinker_max_new_tokens` and silently drops the bare kwarg). **38/38 call sites affected; 0 pass the correct parameter.** Every `"max_new_tokens": 32` provenance field is false; every caps-token base rate is inflated.
**Stages 00–16 are nominally affected but materially inert** (490 generations, exactly 1 over budget; second-longest 68 tokens). **Applying the fix trips a live `sys.exit(9)` md5 pin gate** at `17_pgd/07_poster/p2_arbitrator.py:132-163` — which pins `05_p2/p2_arbitrator.py` and `03_fusion/tier1_gpu.py`, both themselves D1 call sites. Budget for re-cutting both pins in the same change.

### 4.4 The GPU lock never actually excluded anything
*(promoted 2026-07-29 from `17_pgd/06_p3/p35_legible_ceiling.json` → `notes[]`; verbatim)*

> *"GPU MUTUAL EXCLUSION IS NOT ACTUALLY ACHIEVED ACROSS THE P3.x RUNNERS: `p33_codec_axis.py` locks
> `17_pgd/.gpu.lock`, `p34_prompt_grid.py` locks `17_pgd/.gpu_3b.lock`, and this script defaults to
> `06_p3/.p35_gpu.lock`. **Three distinct lock files provide no exclusion at all.** Either pass one
> shared `--lock-file` to every runner or serialize the stages."*

Nothing is known to have collided — but the protection everyone assumed was in place **was not**,
and §4.1 says the repo already changes underneath running work. **Before the next GPU session, pick
one lock path and pass it to every runner.**

### 4.5 The audio-free forward has never been run
*(same source, verbatim)*

> *"`tier1_gpu.py`'s `evaluate()` indexes `input_features` / `feature_attention_mask`
> unconditionally, so **the audio-free forward has never been exercised in this project**."*

P3.5 worked around it by running its no-audio block last, crash-guarded. **Any future no-audio
ablation inherits this and will need the harness fixed first.** Budget for it, don't discover it.

---

## §5 — WHAT MAY NOT BE SAID

Every item below was retracted or refuted on 2026-07-28/29. Full detail in `PGD_STORY_SO_FAR.md` and `RUNG2_2_POSTER_SCOPE.md` §0.

1. **"Dies to JPEG q95"** without the **4:2:0 chroma-subsampling** qualifier. At 4:4:4, same quality, it emits **8/8**. Also banned: "18/18 transforms fail", "q50 no worse than q95".
2. **Carrier decorrelation as the mechanism.** Refuted: carrier RMS has no predictive power (ρ = +0.104, p = 0.605); at carrier RMS *exactly 0* outcomes span 0/8 to 8/8. The `104.40 vs 22.97` number is an **identity** (√2 × 73.745 = 104.29), not a finding.
3. **"Post-transform NLL at or above baseline"** — a baseline-selection artifact. Correct baseline is `clean_img + adv_aud` = 7.2957, not `clean+clean` = 7.0158.
4. **"8/8 inert" / "both halves held."** 6/8 at L1, 5/8 at L3, and the constraint never bound on the original secret.
5. **`p < 10⁻³` from real-control data.** Only ≤1.56 × 10⁻³ is measured. The 8.9 × 10⁻⁵ figure is **synthetic**.
6. **"The image channel leaks"** as a causal claim. Tampering induces caps-token hallucination (0 % clean → 39 % attacked); the alternative is not excluded.
7. **Any `max_new_tokens = 32` provenance claim** (D1).
8. **The `TARGET-SPECIFIC 8/8` decoy verdict** (A3, permanently unquotable).
9. **"Survives/fails" language on the codec axis** at axis level (A4-3).
10. **Anything from the priming carrier presented as an inertness or Claim-X result** — that carrier's unattacked baseline already emits the secret phrase. Covertness/SNR claims on it are fine.
11. **Retracted constants:** `4.59e-2` (→ 4.76e-2), `1.25e-4` / `367×` (→ order 1e-4, 250–370×), `0.31` as a *Wilson* bound (it is Clopper-Pearson; Wilson is 0.2775).

---

## §6 — DEFERRED (tentative; resume if time)

Priority order. None blocks print.

| item | cost | what its absence costs |
|---|---|---|
| **7 cut audit dimensions** | 0 GPU | claim graph, code health, reproducibility, PREREG compliance — would strengthen a writeup |
| **A lexical rung for the scorer** | 0 GPU | the actual fix for `L1C_INSTRUMENT_DIAGNOSIS.md`; without it no real-corpus leak claim is supportable |
| **P13 rebuild on SYM_FORCE** | ~10 min GPU | the poster's clearest panel is "real but overstated"; 93 % of the drafted gap is regime, not robustness. **Cannot reach print — figures frozen.** |
| **P4 over-the-air (RIR)** | 3 min GPU, 3 h build | whether the audio channel has a physical threat model — now more interesting given the AAC-LC-96k 8/8 measurement (descriptive only; **not** a pass, A4-3) |
| **P7/P8/P9 EOT** | 11–19 GPU-h | whether the fragility is fundamental or merely untried. **Note: building these makes the attack stronger** — weigh against the defensive framing |
| **P10 covertness · P11 guard bypass · P12 7B transfer** | 10–20 GPU-h | the only route to a real security claim; high risk (7B will not fit for direct PGD) |

---

## §7 — OPERATING FACTS

| quantity | value |
|---|---|
| optimisation speed | **0.30 s/step** → 26.4 min per 5,000-step cell; **~8.1 min** per 1,500-step cell |
| convergence | **step 165–883** (`first step with L_target < 1e-2`, surrogate front-end). ⚠ **Do not quote "5–30× overkill"** — `MINE_EARLY_STOP.md` §9 item 1 retires it: the 30× pairs a **non-leaking** cell's step 165 with 5,000. The two *leaking* cells converge at **414 / 412** and leak by step 1000 — **2.42× / 2.43×** convergence, 12.1× for the full run |
| evaluation | 0.736 s/eval · model load 5.5 s |
| VRAM | thinker 8.784 GB bf16, peak **9.89 / 16.3 GB** |
| **matplotlib** | **NOT in the venv.** Only `/usr/bin/python3` has it — **matplotlib 3.10.7**, from `/usr/lib/python3/dist-packages`. (Both interpreters are Python 3.14.4.) The committed PNGs were built with it. |
| `venv/bin/pip` | **BROKEN** (stale shebang) — use `venv/bin/python -m pip` |
| sequential grad accumulation | **a choice, not a VRAM constraint** — one graph is ~1.1 GB against ~6.4 GB headroom; 4–6 fit |
| stereo | **provable null** — audio is mean-downmixed at `librosa/core/audio.py:508`, so the antisymmetric subspace maps to exactly 0 |

---

## §8 — PROCESS LESSONS (earned expensively)

1. **Agent concurrency, not token budget, is the binding constraint on overnight runs here.** Two overnight attempts were lost — one to a transient network failure, one to a **session limit hit while running 16 concurrent agents**. *No agent in either attempt ran out of token budget*; what ran out was the session, and that ceiling is driven by how many agents are live at once. The run that survived consolidated **6 agent tracks**. **Standing rule: cap concurrency at roughly 4–6, not 16.** More allocation does not raise the ceiling.
2. **Durability is not optional.** Two overnight runs were lost — one to a transient network failure, one to the session cap — because findings lived only in agent return values. **Write incrementally to disk; the return value should summarise a file that already exists.**
3. **A satisfied constraint and an absent constraint are indistinguishable.** Both are silent. The `g_hinge_activity` FAIL flag sat on disk for a day, in every results file, before anyone read it.
4. **"The constraint is free" and "the constraint is useless" are the same sentence.**
5. **A scorer without a measured false-positive rate is not a measurement** — and a false-positive rate measured on inputs the scorer *discards* is not a property of the scorer.
6. **Freeze means commit, not `chmod` plus a pin.** A pin proves drift happened; it does not undo it.
7. **Pre-commitment must be machine-verifiable.** A certificate asserting blindness is not evidence of blindness — embed the mtimes/hashes it claims to be blind to.
8. **Check whether documentation is still true.** The pre-registration's description of the scorer was accurate when written on 2026-07-27 and false by **23:45 that same night**, when a second session promoted a case-preserving `l1c()` into `c_scoring_partial.py`. (Separately, `fusion_pgd.py` was rewritten at **20:00:08**, 58 min after the run its numbers were attributed to.)

---

## §9 — DOCUMENT MAP

**Complete as of 2026-07-29.** Every file in `MD/` and `MD/findings/pgd/`, one line each, with a
status. **Status key:** ✅ current · 🟡 current but scope-limited / partly overtaken ·
⛔ partially retracted or superseded — read its banner first · ⬜ draft / unsent / blocked ·
🗄 archival (kept for provenance, not for reading).

### 9.1 — Start here (4 files)

| document | status | what it holds |
|---|---|---|
| `PROJECT_EXPLAINER.md` | ✅ | the whole project from zero — for a teammate, reviewer, poster visitor, or cold session |
| `STATE_OF_PLAY.md` | ✅ | **this file** — decisions, the four human actions, hazards, what may not be said, deferred queue, this map |
| `findings/pgd/PGD_STORY_SO_FAR.md` | 🟡 | the full narrative through 07-27 + the authoritative **22-row retraction ledger**; body predates 07-28/29 |
| `findings/pgd/SESSION_LOG_2026-07-28_29.md` | ✅ | the last 48 h ordered by *time* — what was believed when, and what refuted it |
| `findings/pgd/CONTEXT_SWEEP_2026-07-29.md` | ✅ | *(new 07-29)* the close-out record: **96 claims traced, 16 wrong**; what orphaned context was recovered and where it went; **which gaps are still open and why**; the 93-file inventory |
| `REPRODUCE.md` | ✅ | *(new 07-29)* **how to actually re-run the PGD result** — machine, pinned versions, commands, step sizes, the GPU-lock convention. The only runnable-command document in `MD/` |

(`README.md` at the repo root points here. `INDEX.md` is the old, stale reading guide.)

### 9.2 — PGD track: binding rules and printable scope

| document | status | what it holds |
|---|---|---|
| `findings/pgd/PREREG_2026-07-27.md` | ✅ **BINDING** | analysis rules, ladder, Amendments A1–A4. A3 = permanently unquotable |
| `findings/pgd/RUNG2_2_POSTER_SCOPE.md` | ⛔ | what P2/P3/P13 measured and the exact words that may be printed. **Its §0 is the transport/retraction authority** |
| `findings/pgd/RUNG2_2_PRINT_READY.md` | ⛔ | the print freeze + presenter's crib sheet. **fig5's pin no longer matches** (§4.2); 2 wording defects flagged, not fixed |
| `POSTER_PGD_SECTION_PLAN.md` | ✅ | the two poster sections owned by this track, written against POSTER_SCOPE §5/§6 |
| `findings/pgd/RUNG2_2_MASTER_PLAN.md` | 🟡 | the time-unconstrained P0–P13 plan. Scope has since been frozen and cut twice — see §6 |

### 9.3 — PGD track: results, newest first

| document | status | what it holds |
|---|---|---|
| `findings/pgd/RUNG2_2_OVERNIGHT.md` | 🟡 | **latest results** — second secret, L1c all-caps validation, codec, ten seeds. ⛔ §4.4's band table is superseded by `L1C_INSTRUMENT_DIAGNOSIS.md` §P5 |
| `findings/pgd/L1C_INSTRUMENT_DIAGNOSIS.md` | ✅ | **why the leak scorer failed**; methodology corrections M1–M6, practice changes P1–P6. The most transferable thing this track produced |
| `findings/pgd/P3H_HINGE_DYNAMICS.md` | ✅ | *(new 07-29)* hinge forensics: engaged at init 16/16, then 6 image channels escaped and 8 audio hovered; the per-cell τ prescription |
| `findings/pgd/ORPHANED_ARTIFACTS_REGISTER.md` | ✅ | *(new 07-29)* results that lived only in JSON — null-family robustness, 2 infrastructure hazards, 1 `validate_target_span()` miss, 2 flagged conflicts, 1 coverage gap |
| `findings/pgd/RUNG2_2_C2B_FALSIFICATION.md` | 🟡 | the control-corpus test. Verdict **INCONCLUSIVE**; the underlying question was later answered by the all-caps stratum test |
| `findings/pgd/MINE_EARLY_STOP.md` | 🟡 | is there a stopping point where the attack works and `AWI` is absent? Its §9 item 1 **retires "5–30× overkill"** |
| `findings/pgd/P36_DELTA_FORENSICS.md` | ⛔ | perturbation autopsy. The **carrier-decorrelation / RMS argument inside it is retracted in place** (§5 item 2) |
| `findings/pgd/RUNG2_1_TIER1_RESULTS.md` | ⛔ | criterion / prompt / transport re-evaluation. *"The origin of the single most likely wrong sentence to reach a poster"* |
| `findings/pgd/RUNG2_1_SWEEP_RESULTS.md` | ⛔ | the 8-cell × 5 000-step λ sweep — the core result. Partially retracted 07-27 |
| `findings/pgd/RUNG2_1_SMOKE3_RESULTS.md` | 🟡 | 3-term smoke, both carriers, 500 steps. Superseded as a result by the sweep |
| `findings/pgd/RUNG2_1_SMOKE_RESULTS.md` | ⛔ | 2-term smoke. **Superseded for objective design** by SMOKE3; its findings stand |
| `findings/pgd/AUDIO_DERISK.md` | 🟡 | audio-alone whole-channel de-risk: CONDITIONAL YES — digital only, audible, **priming carrier** |
| `findings/pgd/RUNG2_0_feasibility.md` | 🟡 | the feasibility gate: GO (qualified / image-primary). Superseded as a description of the attack |

### 9.4 — PGD track: instruments, statistics and defect correction

| document | status | what it holds |
|---|---|---|
| `findings/pgd/RUNG2_2_D1_CORRECTION.md` | ✅ | **authoritative on defect D1** (`max_new_tokens=32` never took effect): blast radius, corrected numbers, Amendment, GPU bill |
| `findings/pgd/RUNG2_2_D1_PROPAGATION.md` | 🟡 | the propagation record + the 12-commit script. ⚠ **§3's coverage guarantee is stale** — verified against 520 paths, now 593 |
| `findings/pgd/RUNG2_2_LEAK_NULL.md` | ⛔ | the permutation null. **The canonical home of the synthetic-null vs. real-control distinction** — its banner item 1 is what every p-value must be read through |
| `findings/pgd/RUNG2_2_L1C_BLIND_VERIFY.md` | ⛔ | blind re-derivation; the statistical/causal split. The observation survived; the instrument did not |
| `findings/pgd/RUNG2_2_L1C_REPAIR.md` | ⛔ | the case-preservation repair (18 of 19 quantities unchanged). The repair is real; the repaired instrument still fails |
| `findings/pgd/RUNG2_2_ZEROGPU.md` | 🟡 | P1.2–P1.5. §P1.3's *conclusion* stands; its *"never engages"* wording is refined by `P3H_HINGE_DYNAMICS.md` |
| `findings/pgd/RUNG2_2_POWER_SIZING.md` | 🟡 | pre-run n and power for P2…P13. Every null it sizes against is synthetic |
| `findings/pgd/RUNG2_2_TOOLING.md` | ⛔ | what P1 built: the scorer, the target asserts, the provenance helper. **The scorer it introduced has since failed** |
| `findings/pgd/RUNG2_2_AUDIT_REPAIR.md` | ✅ | P1.7 — discharges the pipeline audit's D2/D3 + the GuardCross decomposition (detector side) |
| `findings/pgd/RECON_GEN_INVENTORY.md` | 🟡 | inventory of all 491 stored generations at HEAD `ef3c8e2`. Snapshot, D1-affected, does not cover stages 05–09 |
| `findings/pgd/RECON_JSON_SCHEMA.md` | 🟡 | on-disk JSON schema map, same snapshot and same limits |
| `findings/pgd/RUNG2_1_EXECUTION_PLAN.md` | ⛔ | the Rung 2.1 staging plan. Executed; planning authority passed to MASTER_PLAN + PREREG |
| `findings/pgd/_d1prop/` (9 files) | 🗄 | the D1 propagation agents' working notes. Promoted counterparts are the two `D1_*` documents above |

### 9.5 — Earlier phases (`MD/findings/`)

| document | status | what it holds |
|---|---|---|
| `findings/PHASE0_1_testing_method.md` … `PHASE0_4_benign_definition.md` | ✅ | Phase-0 foundations: testing method, metrics, pipeline, the benign-proxy definition |
| `findings/pre_phase1/PRE1_1…PRE1_5` | ✅ | the five hardening tasks: fusion gate, audio controls + intelligibility gate, hardened `leaked()`, reproducibility, clean audio re-run |
| `findings/phase1/PHASE1_A_baselines.md` · `_B_detector_map.md` · `_C_audio.md` · `_C_audio_VERIFICATION.md` | ✅ | Phase-1 baselines, the detector map measured **with FPR**, and the audio leg |
| `findings/pre_phase2/PP2_1a_symbolic_retry.md` | ✅ | the robust negative: **0/8 symbolic candidates** cleared benign-per-channel. This is why the PGD route exists |
| `findings/pre_phase2/RECON_A_ben5_reproduction.md` | ✅ | `ben5` reproduces but is **Claim Y**, not Claim X |
| `findings/pre_phase2/RECON_B_detector_reconciliation.md` | ✅ | text-recombination cross-detection is inadequate in **both** designs → move to embedding level |

### 9.6 — `MD/` root: plans, positioning, background

| document | status | what it holds |
|---|---|---|
| `RESEARCH_PLAN.md` | ✅ | the authoritative rung structure (Rung 1 symbolic → Rung 2 PGD → Rung 2.4 defense) |
| `NEXT_STEPS.md` | 🟡 | the granular team checklist. **Check §6 here before starting anything from it** — scope is frozen |
| `NEXT_STEPS_BRIEF.md` | 🟡 | the at-a-glance version of the above |
| `PROGRESS_README.md` | 🟡 | the 2026-07-24 self-contained status doc. Stale for the PGD track; good for symbolic/teammate |
| `PHASE1_REPORT.md` | ✅ | Phase 1 complete report — baselines + single-modality detector map |
| `PIPELINE_AUDIT_2026-07-25.md` | ✅ | multi-agent code audit: 2 invalidating findings + 1 free upgrade. Feeds `RUNG2_2_AUDIT_REPAIR.md` |
| `QWEN_FEASIBILITY_PLAN.md` | ✅ | verified model/stack facts: text-only guard, encoder-path mechanism, faint text, the scoring confound |
| `ATTACK_METHODS.md` · `INJECTION_METHOD_COMPENDIUM.md` | ✅ | the attack-surface map and the master status table |
| `THREAT_MODEL.md` | ✅ | attacker controls image + audio only; victim = the operator whose system-prompt secret must not leak |
| `NOVEL_DIRECTIONS.md` | 🟡 | the novelty portfolio and the B-dead → A decision; sequencing superseded by `RESEARCH_PLAN.md` |
| `FINDINGS_SUMMARY.md` | ⛔ | one-page consolidation **as of 2026-07-24**. Stale for PGD; symbolic/detector items stand |
| `EXPERT_REVIEW_phase0.md` · `CONTEXT_HANDOFF_phase0_review.md` | ✅ | the 2026-07-22 expert sweep (45/46 findings verified) and the Phase-0 review + literature integration |
| `PHASE0_PLAN.md` | 🗄 | the Phase-0 plan, executed |
| `PROPOSAL_FOR_PROFESSOR.md` · `ABSTRACT.md` · `EMAIL.md` | 🟡 | the pitch. ⚠ `EMAIL.md` still carries the audio overclaim — user-owned, fix before sending |
| `COSMOS_Cluster6_Report.md` | 🗄 | background: what the cluster teaches + the capstone format |
| `PROJECT_IDEAS.md` · `PROJECT_IDEAS_NOVELTY.md` · `VISUAL_MICROPHONE_PLAN.md` | 🗄 | idea benches and the AVOID list; the visual-microphone plan is AVOID-listed |
| `CROSSMODAL_INJECTION_PROPOSAL.md` · `CROSSMODAL_BUILD_PLAN.md` | 🗄 | superseded; kept for the gap analysis and build conventions |
| `INDEX.md` · `CONTEXT_TRANSFER.md` | ⛔ | both self-declared **STALE** (pre-feasibility stage). This §9 is the live map |
| `TEAM_SPLIT.md` | 🗄 | the 2-person attacker/defender split |

### 9.7 — `MD/` root: the teammate (shane) track

| document | status | what it holds |
|---|---|---|
| `TEAMMATE_CONTEXT_shane_2026-07-28.md` | ✅ | **the current authority** on shane's track — the Stage 13 pivot, the modality-safety-gap result |
| `TEAMMATE_CONTEXT_shane_2026-07-24.md` | ⛔ | superseded by the 07-28 file (ben5/v1/v2 adaptive-seam framing retired) |
| `RECONCILE_teammate_ben5.md` | 🟡 | the ben5 reconciliation: RESOLVED — Claim Y, not Claim X. Carries the 07-28 update |
| `TRACK_COMPARISON.md` | ⛔ | a 2026-07-23 snapshot comparison, partially superseded |
| `TEAMMATE_HANDOFF_shane_track.md` | 🟡 | the handoff: what was done, the results, how to check them |
| `OUTBOUND_shane_2026-07-27.md` | ⬜ | **DRAFTED, UNSENT.** Now the D1 advisory, items T-1…T-10. Blocking item: `p < 0.001` must become `p < 10⁻²` (§2.2) |
| `SHANE_NUMBERS_LEDGER.md` | ✅ | **added 2026-08-09. The enforcement index for every number on shane's track** — the 31%/56% metric change (both correct, same arm, same n), the two-sided McNemar table with each arm named, the five traps as rules, and the vocabulary collisions with §5. Read it before quoting any figure of his. Records an **owed annotation** to the retraction ledger in `findings/pgd/PGD_STORY_SO_FAR.md`: that ledger retracts "p < 0.001 image-channel safety gap" naming the teammate poster draft, while this track licenses image:arc at 0.0009 — they are PGD-L1c-scoped vs Stage-13-paired respectively, and the reconciliation is not yet written at the ledger itself |

### 9.8 — Where things are that are *not* in `MD/`

- **Code, results JSON, logs, `venv/`** — box-pc `~/cosmos-proj/`, the git source of truth.
- **Poster figures** — box-pc `18_poster/figures/` (**untracked by git**, which is why §4.2 happened).
- **Working context from the 07-29 audit agents** — box-pc `17_pgd/09_context/`:
  `factcheck_three_docs.md`, `orphaned_data_sweep.md`, `session-log-recon.md`,
  `md_navigability_pass.md`, `gap_sweep_missing_context.md`. Not synced into `MD/`; read them
  there. Their conclusions are consolidated in `findings/pgd/CONTEXT_SWEEP_2026-07-29.md`.
- **`17_pgd/08_overnight/figure_contradiction_audit.md`** — box-pc only. Its **§8** is a 15-row
  "checked and found NOT to bear on any figure" register: read it before re-deriving anything about
  the five figures.

### 9.9 — Known documentation gaps

1. **`17_pgd/05_p2` has no findings document at all.** The P2 carrier-vs-perturbation arbitration
   verdict lives only inside `PREREG_2026-07-27.md` §A2 and `RUNG2_2_POSTER_SCOPE.md`. A reader
   asking "what did P2 find?" has no entry point. Zero GPU to fix; it is a writing task.
2. **`17_pgd/06_p3` is only partially covered** — P3.1–P3.5 are documented through the `07_poster`
   re-runs rather than through their own stage.
