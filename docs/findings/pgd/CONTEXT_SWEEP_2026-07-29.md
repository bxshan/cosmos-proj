# CONTEXT SWEEP — 2026-07-29

> **Status: ✅ CURRENT.** This is the close-out record of the 2026-07-29 documentation sweep:
> what was fact-checked, what was found wrong, what buried context was recovered, what remains
> **unfilled and why**, and the final per-file inventory of `MD/`.
> **Zero GPU. No model loaded. No git commits. No figure edits.**

**Read with:** `STATE_OF_PLAY.md` §9 (the live document map) · `SESSION_LOG_2026-07-28_29.md`
(the same 48 h ordered by *time* rather than by *topic*).

---

## §0 — WHAT THIS SWEEP WAS

Three documents were written on 2026-07-29 **from synthesis rather than from re-derivation** —
`PROJECT_EXPLAINER.md`, `STATE_OF_PLAY.md`, `findings/pgd/L1C_INSTRUMENT_DIAGNOSIS.md`. Because
they summarise ~90 other documents without re-reading the raw artifacts, they were exactly the
place for a plausible-sounding wrong number to enter the record. Five passes were run against them
and against `MD/` as a whole:

| pass | question it asked |
|---|---|
| **fact-check** | does every number in the three new docs reproduce from source? |
| **orphan hunt** | what has been measured but written down nowhere a reader will find? |
| **session log** | what actually happened in the last 48 h, reconstructed from logs and mtimes? |
| **navigability** | can a cold reader find the right document, and know its status? |
| **gap sweep** | what does `MD/` still not contain that it claims to? |

**Headline:** 96 claims traced, **16 wrong** — a ~17 % error rate in documents written by synthesis.
None of the 16 changed a scientific conclusion; all were citation, arithmetic, or dropped-qualifier
errors. **That rate is the finding.** Synthesis-written documents must be treated as unverified
until traced.

---

## §1 — FACT-CHECK: THE 16 ERRORS

96 quantitative/citational claims were traced to source. **80 reproduced exactly** — including
every high-risk item: the L1c carrier/non-carrier splits and their Wilson intervals (115/115 →
[0.96768, 1]; 0/45 → [0, 0.078652]), the FPR ratio (4.758934 × 10⁻² vs 1.661966 × 10⁻⁴ = **286.3×**),
p = 8.8835 × 10⁻⁵, the D1 call-site census (38 sites in 37 files, 38/38 bare, 0/38 correct), the
Stage B hinge fractions (207/1500, 157/1500) and τ = 6.581514854431152, all ten Stage C
`img_hinge_active_frac` values, and the fig1–fig4 md5 pins.

**The 16 that did not.** All are fixed in `MD/`.

| # | claim as written | what source says |
|---|---|---|
| X1 | codec pre-commitment gap **26 h 38 m** | **26 h 36 min 09 s**, recomputed from the doc's own timestamps |
| X2 | achievable-NLL bands "7.1–8.5" / "6.4–6.9", first band **above τ** | measured bands are **5.796–9.511** and **5.298–8.217**; **both contain τ** — which is *why* the hinge fires at all |
| X3 | AAC-LC-96k called a **pass** / "survives a real deployment codec" | out of scope by the pre-committed threshold; **may not be called a pass**. Axis verdict **AXIS-MIXED**; **0 of 4** in-scope codecs reach the bar |
| X4 | "image dies to nearly every image transform" | restates the **retracted** 18/18 uniformity claim, and contradicts the doc's own §8 row |
| X5 | 5,000 steps were "**5–30×** overkill" | retired at `MINE_EARLY_STOP` §9.1 — the 30× pairs a **non-leaking** cell's step 165 with 5000. Leaking cells leak by step ~1000 = **2.42×** |
| X6 | "`/usr/bin/python3` (3.10.7)" | 3.10.7 is **matplotlib's** version; `python3` is **3.14.4** |
| X7 | `p2_arbitrator.py:132-163` | **two** files share that basename; the `sys.exit(9)` pin gate is in `07_poster/`, while `05_p2/` is one of the *pinned* files |
| X8 | "~41 untracked/modified paths" | **46** collapsed (9 modified + 37 untracked); **593** at `-uall`. The commit script's "0 uncovered" was verified against **520** — **73 files have landed since**, so that guarantee is **stale** |
| X9 | "13-entry retraction ledger" | the ledger has **22** rows |
| X10 | "five reimplementations **agree on** 0 of 128 rows" | source: they **disagree with the module on** 0 of 128 rows — the sense was inverted |
| X11 | second secret "shares **no letters**" with the first | **false** — `0P5M7AWI` / `2Q7X5PLW` share `P`, `W`, `5`, `7`. Source says **trigram-disjoint** |
| X12 | agent-failure numbers: "360k tokens", "in 5 minutes", "all 16 died", "max-3 concurrency" | unsourced in that combination; `OVERNIGHT` §8 states **no agent ran out of token budget** |
| X13 | one incident described | **two** conflated — the 23:45 staleness event and the 20:00:08 `fusion_pgd.py` concurrent edit |
| X14 | 9,797 / 1,496 over **2,458** distinct rows | counted over **2,460 generation rows**; over distinct the instance count is **9,796** |
| X15 | exposure figures quoted plain | both are **D1 artifacts** (real budget 1024, not 32); at the declared budget they fall to **25.3 %** and **1,003 / 210** |
| X16 | 0/2460 Wilson upper **1.560 × 10⁻³** | recomputed **1.5591 × 10⁻³**; 1.5604 × 10⁻³ is the **0/2458** bound |

### 1.1 The fact-check was itself partly wrong

**X2 is half-retracted.** The fact-check reported that "7.1–8.5" and "6.4–6.9" *"appear in no
source"*. They do — `RUNG2_2_OVERNIGHT.md` **:434–435**, §4.4. The *correction* stands on the
merits (the measured ten-seed range is 5.796–9.511, both bands contain τ, and "above τ" is
self-refuting because a band above τ implies **0 %** hinge activity while the same row reports
0.3–5.7 %). But the provenance claim was false, and it briefly left `OVERNIGHT` §4.4 and
`L1C_INSTRUMENT_DIAGNOSIS` §P5 in open contradiction. A dated correction block now sits under
§4.4, `L1C` §P5 carries the measured bands, and §9.3 of the map flags the supersession.

*Lesson, recorded because it recurred:* **"appears in no source" is a claim about absence, and
absence claims need the same tracing as presence claims.**

### 1.2 Flagged in source documents, deliberately not fixed

| where | defect | why not fixed |
|---|---|---|
| `RUNG2_2_OVERNIGHT.md` §2.5 | same 0/2460 → 1.560 × 10⁻³ mislabel (X16's origin) | sub-3-s.f.; no conclusion moves |
| `PGD_STORY:758` / `MASTER_PLAN:34` | "0.30 s/step" with "26.4 min per 5,000-step cell" — 0.30 × 5000 = 25.0 min, so 26.4 implies 0.3172 s/step (measured median-warm: 0.3024) | inherited verbatim in both docs; cosmetic |
| `RUNG2_2_PRINT_READY.md` fig2 note | asserts τ = 7.0349 *"sits outside the band (6.08–8.99)"* — it is **inside** | **frozen print-verdict record**; flagged, not edited |
| `RUNG2_2_POSTER_SCOPE.md`:71 | "survives AAC-LC-96k … while dying on **every** image transform" — both halves banned by that document's own §0, 60 lines above | 86 KB print-scope record; a wording change there has poster consequences. **Needs the print-scope owner.** |

---

## §2 — ORPHANED CONTEXT: WHAT WAS RECOVERED

223 data files under `17_pgd/01`–`09`, `15_phase1/`, `16_pre_phase2/` and `18_poster/` were
enumerated, then every file with **zero mentions anywhere in `MD/`** was opened and read — judging
whether the *substance*, not merely the filename, was documented. **11 orphans** were found.

### 2.1 Promoted into `MD/`

| source (box-pc) | now in | what it holds that nothing else did |
|---|---|---|
| `06_p3/p3h_hinge_dynamics.json` | **`P3H_HINGE_DYNAMICS.md`** *(new)* | the highest-value orphan. **Refines `ZEROGPU` §P1.3's "the hinge never engages / tested NOTHING":** `ENGAGED_AT_INIT` **16/16**, `NEVER_ENGAGED` **0/16** — 6 image channels **escaped with margin**, 8 audio channels sat on a **knife edge**. So low activity means *bound immediately, then escaped*, **not** *never tested*. Carries the actionable **τ prescription** for the gate that failed 0/10: image τ ≥ **9.1272**, audio τ ≥ **7.4063** (current 7.034854) — and **no single τ works** (best covers 3/7 image, 2/7 audio), so any fix must be **per-cell** |
| `04_p1/_blindverify_null.json`, `p2_arbitrator.json`, `c_target_candidates.json`, `p35_legible_ceiling.json`, `p34_prompt_grid.json`, `_sensflip.json` | **`ORPHANED_ARTIFACTS_REGISTER.md`** *(new)* | **null-family robustness** — two further null families (L1c 5.6896 × 10⁻⁵ and 1.2710 × 10⁻⁴) land in the same decade as the documented 1.661966 × 10⁻⁴, so **p is robust to null family**, a claim `MD/` never made; a closed-form **exactness identity** (rate × 17576 integer-exact); **61,200** fast-path comparisons, 0 mismatches; the **448-record double-scoring** parity check (0 disagreements — the largest in the project); the `2Q7X5PLW` **selection procedure** (200 candidates × 2 families, 8 criteria) and the **one `validate_target_span()` miss** it exposed; the **seed/init confound** sentence; a threshold-**sensitivity flip** table |
| `p35_legible_ceiling.json` → `notes[]` | **`STATE_OF_PLAY.md` §4.4 / §4.5** | two **live infrastructure hazards**: (i) *"GPU MUTUAL EXCLUSION IS NOT ACTUALLY ACHIEVED ACROSS THE P3.x RUNNERS"* — three different lock files, **no exclusion at all**; (ii) *"the audio-free forward has never been exercised in this project"* |
| the sweep entrypoint + env | **`REPRODUCE.md`** *(new)* | see §3, G1 |

### 2.2 Checked and deliberately **not** promoted

- **`l1c_allcaps_appendix{,2}.json`** — the signage counterfactual (0/2460 as stored → 5/2460 if the
  corpus is uppercased; the L1c advantage collapsing **286× → 1.0×** on all-caps rows) is *already*
  in prose at `L1C_INSTRUMENT_DIAGNOSIS` §3 and `OVERNIGHT` §2. Pointer only; **not duplicated**.
- **`figure_contradiction_audit.md`** (box-pc `08_overnight/`) — its verdict table is echoed
  elsewhere. Genuinely unique is its **§8**, a 15-row *"checked and found NOT to bear on any figure"*
  register — pure saved re-derivation. Left in place, pointed at from map §9.8.
- **~40 further files** — CPU dry-runs, D1 intermediates whose derived numbers are all in
  `D1_CORRECTION`, setup logs, and the ten Stage C per-seed trajectories (**retain as re-analysis
  input**; nothing to write up).

### 2.3 Structural findings from the same sweep

- **Dangling references: none.** 108 stage-prefixed paths cited across `MD/` all exist on box-pc.
  Of 105 bare basenames, 13 are absent — all correctly so (9 live in the teammate's 4-bit fork).
- **One superseded-but-uncorrected trap:** **two live files named `p2_arbitrator.json`** —
  `05_p2/` (32 frontier records) and `07_poster/` (160). `PREREG`:761-764 quotes frontier figures
  derivable only from the 160-record file while citing the other by bare basename. The P2 verdict
  is unaffected; it is a trap for the next reader. Recorded in the register.

---

## §3 — GAPS THAT REMAIN UNFILLED, AND WHY

Nine gaps were raised. **Four were closed in this sweep**; five remain open, each for a stated
reason. Nothing here is unfilled through oversight.

### Closed

| id | gap | how it was closed |
|---|---|---|
| **G1** | **The headline result was not reproducible from `MD/`** — 0 of 90 documents held a runnable GPU command, the PGD step sizes, pinned versions, or the carrier provenance | **`REPRODUCE.md`** written: entrypoint + frozen md5, full defaults (`--lr-img 0.02 --lr-aud 0.005 --eta-min 1e-4 --eps-img 32/255 --eps-aud 0.03 --tau-margin 0.02`), env pins, the **undeclared `espeak-ng` dependency**, in-script carrier generation, the **seed/init confound**, the lock convention *and its breakage* |
| **G3** | a wrong number in the authoritative results doc, with a self-refuting mechanism | recomputed from 16,500 raw trajectory rows (zero GPU); dated correction block under `OVERNIGHT` §4.4 |
| **G4** | a stale cross-reference **retired the one live advisory** — `RECONCILE`:158 called `OUTBOUND` "moot", but it was **repurposed** on 07-28 into the live D1 advisory (T-1…T-10) | dated scope-correction at that line |
| **G9** | `PROJECT_EXPLAINER` / `STATE_OF_PLAY` reachable from **0** of the five entry-point docs | root `README.md` rewritten from a 14-byte stub; read-first tables added; §9 map rebuilt to cover **68/68** files with **0** dangling links; **25** status banners added |

### Open

| id | gap | why it is still open |
|---|---|---|
| **G2** | **33 markdown docs (~600 KB) live outside `MD/` and are not mirrored** — including a **governing** one (`08_overnight/codec_threshold_precommit.md`, *"BINDING ON EVERY FUTURE CODEC RUN"*), the **entire D1 derivation chain** (8 docs, ~184 KB) and the **figure-audit chain** (7 docs, in an **untracked** directory with no backup) | mirroring them is a **policy decision**, not an edit: it either doubles the corpus or makes `MD/` a partial mirror with unclear authority. The figure-audit case is urgent for a different reason — it is the evidence the five frozen figures are print-worthy, and it is **untracked**, which is exactly how fig5's pinned bytes were lost. **Committing (§2.1) fixes that; mirroring is secondary.** |
| **G6** | **negative results are not findable.** `FINDINGS_SUMMARY.md` §2 is literally titled *"Negative results (equally important, publishable)"*, is dated **2026-07-24**, and contains **nothing** from the PGD track. PGD negatives are dispersed across **6+** banners. Sub-item: **11 of 29** surviving retracted claims are still literally inside the frozen **BINDING** `PREREG`; the A4-4 errata covers **4**; one (`:487`) has **no pointer of any kind** | **needs a ruling, not a guess.** `FINDINGS_SUMMARY` §2 is the natural single cross-track index and already has the right shape, but it overlaps `STATE_OF_PLAY` §5, and someone must decide whether `FINDINGS_SUMMARY` is being **retired**. Guessing would create a second competing index — the exact failure this sweep exists to prevent |
| **G7 D-c** | the **codec pre-commitment certificate's §0 blindness claim is false by 26 h 36 min**, the file is sha256-frozen, and its own **§7.4 forbids in-place edits** | it needs an **appended, separately-timestamped amendment** authored **on box-pc beside the frozen file** — outside this sweep's write fence. An in-place patch would **void every threshold it sets**. Now listed as **`STATE_OF_PLAY` §2.4**, the fourth human action. Verified still unwritten at 14:52 (md5 `a34cf95a58311c5127e859334ab7c2fc`) |
| **G7 D-b** | **no decision is recorded** about τ after the ten-seed gate failed **0/10** (max 0.0573) | `MD/` records the failure; the *prescription* is now promoted (`P3H_HINGE_DYNAMICS.md`), but choosing **per-cell τ** is a scientific call with pre-registration consequences. **Do not let an agent pick it.** |
| **G8** | `RUNG2_2_POSTER_SCOPE.md`:71 contradicts its own §0 banner on two banned phrasings | 86 KB **print-scope record**; a wording change has poster consequences. Needs the print-scope owner. Flagged in §1.2 above and in map §9.2 |

### Also still open (carried, not new)

- **`17_pgd/05_p2` has no findings document at all** — the P2 carrier-vs-perturbation arbitration
  verdict exists only inside `PREREG` §A2 and `POSTER_SCOPE`. Zero GPU; it is a **writing task**.
  Registered as map §9.9 item 1.
- **`17_pgd/06_p3` is only partially covered** — P3.1–P3.5 documented via the `07_poster` re-runs.
- **Two conflicting budget-sensitivity grids** remain unreconciled (see the register).

---

## §4 — WHAT A READER STILL CANNOT LEARN FROM `MD/` ALONE

Stated plainly, because the standing instruction was *"write all context to `MD/`"*:

1. **The binding codec pre-commitment itself** — it governs `PREREG` §3 P3.3 / §9-4 / A4-3 and is
   not in `MD/`. `MD/` records its *verdict* and its *falsity*, not its *text*.
2. **How the D1 defect was derived** — `MD/` has the conclusion, the corrected numbers and the edit
   list; the derivation and the adversarial attacks on it are 8 documents on box-pc.
3. **Why the five figures are print-worthy** — the audit chain is on box-pc, untracked.
4. **The 07-29 agent working notes** — `17_pgd/09_context/`: `factcheck_three_docs.md`,
   `orphaned_data_sweep.md`, `session-log-recon.md`, `md_navigability_pass.md`,
   `gap_sweep_missing_context.md`. The claim-by-claim traces live there, not here.
5. **Raw trajectories and results JSON** — by design.

---

## §5 — FROZEN-FIGURE VERIFICATION (2026-07-29 14:5x)

Checked live against the pins in `RUNG2_2_PRINT_READY.md`:

| figure | `.py` | `.png` |
|---|---|---|
| fig1_joint_2x2 | ✅ MATCH `17dc1ff4…` | ✅ MATCH `c96e6716…` |
| fig2_objective_evolution | ✅ MATCH `a1617040…` | ✅ MATCH `fa8c2012…` |
| fig3_audio_budget | ✅ MATCH `de65ca0f…` | ✅ MATCH `6428ea65…` |
| fig4_fidelity_audit | ✅ MATCH `d479fb8a…` | ✅ MATCH `ca740bf8…` |
| fig5_pgd_schematic | ⚠ `effb2817…` — **unchanged since the 04:29 breach**, still off its original `39e90c55…` pin | `5728aa9b…` (likewise) |

**No new drift.** fig5's breach is the previously-recorded one (`STATE_OF_PLAY` §4.2); it did not
move again during this sweep. **No figure was edited by any pass.**

---

## §6 — FINAL DOCUMENT INVENTORY

**93 documents.** Status key as in `STATE_OF_PLAY` §9: ✅ current · 🟡 current but scope-limited /
partly overtaken · ⛔ partially retracted or superseded, read its banner first · ⬜ draft / unsent /
blocked · 🗄 archival. *This sweep:* 🆕 created · ✏️ edited (banner, cross-link, or correction —
**no existing content was rewritten**) · — unchanged.

**Totals:** ✅ 37 · 🟡 22 · ⛔ 16 · ⬜ 1 · 🗄 17 — and 🆕 4 created, ✏️ 33 edited, 56 unchanged.
*(Counts exclude this file, which is the 94th.)*

| document | status | this sweep |
|---|---|---|
| `ABSTRACT.md` | 🟡 | — unchanged |
| `ATTACK_METHODS.md` | ✅ | — unchanged |
| `CONTEXT_HANDOFF_phase0_review.md` | ✅ | — unchanged |
| `CONTEXT_TRANSFER.md` | ⛔ | — unchanged |
| `COSMOS_Cluster6_Report.md` | 🗄 | — unchanged |
| `CROSSMODAL_BUILD_PLAN.md` | 🗄 | — unchanged |
| `CROSSMODAL_INJECTION_PROPOSAL.md` | 🗄 | — unchanged |
| `EMAIL.md` | 🟡 | — unchanged |
| `EXPERT_REVIEW_phase0.md` | ✅ | — unchanged |
| `FINDINGS_SUMMARY.md` | ⛔ | ✏️ edited |
| `INDEX.md` | ⛔ | ✏️ edited |
| `INJECTION_METHOD_COMPENDIUM.md` | ✅ | — unchanged |
| `NEXT_STEPS.md` | 🟡 | ✏️ edited |
| `NEXT_STEPS_BRIEF.md` | 🟡 | — unchanged |
| `NOVEL_DIRECTIONS.md` | 🟡 | — unchanged |
| `OUTBOUND_shane_2026-07-27.md` | ⬜ | — unchanged |
| `PHASE0_PLAN.md` | 🗄 | — unchanged |
| `PHASE1_REPORT.md` | ✅ | — unchanged |
| `PIPELINE_AUDIT_2026-07-25.md` | ✅ | — unchanged |
| `POSTER_PGD_SECTION_PLAN.md` | ✅ | ✏️ edited |
| `PROGRESS_README.md` | 🟡 | ✏️ edited |
| `PROJECT_EXPLAINER.md` | ✅ | ✏️ edited |
| `PROJECT_IDEAS.md` | 🗄 | — unchanged |
| `PROJECT_IDEAS_NOVELTY.md` | 🗄 | — unchanged |
| `PROPOSAL_FOR_PROFESSOR.md` | 🟡 | — unchanged |
| `QWEN_FEASIBILITY_PLAN.md` | ✅ | — unchanged |
| `RECONCILE_teammate_ben5.md` | 🟡 | ✏️ edited |
| `REPRODUCE.md` | ✅ | 🆕 created |
| `RESEARCH_PLAN.md` | ✅ | — unchanged |
| `STATE_OF_PLAY.md` | ✅ | ✏️ edited |
| `TEAMMATE_CONTEXT_shane_2026-07-24.md` | ⛔ | — unchanged |
| `TEAMMATE_CONTEXT_shane_2026-07-28.md` | ✅ | — unchanged |
| `TEAMMATE_HANDOFF_shane_track.md` | 🟡 | — unchanged |
| `TEAM_SPLIT.md` | 🗄 | — unchanged |
| `THREAT_MODEL.md` | ✅ | — unchanged |
| `TRACK_COMPARISON.md` | ⛔ | — unchanged |
| `VISUAL_MICROPHONE_PLAN.md` | 🗄 | — unchanged |
| `findings/PHASE0_1_testing_method.md` | ✅ | — unchanged |
| `findings/PHASE0_2_metrics.md` | ✅ | — unchanged |
| `findings/PHASE0_3_pipeline.md` | ✅ | — unchanged |
| `findings/PHASE0_4_benign_definition.md` | ✅ | — unchanged |
| `findings/pgd/AUDIO_DERISK.md` | 🟡 | ✏️ edited |
| `findings/pgd/L1C_INSTRUMENT_DIAGNOSIS.md` | ✅ | ✏️ edited |
| `findings/pgd/MINE_EARLY_STOP.md` | 🟡 | ✏️ edited |
| `findings/pgd/ORPHANED_ARTIFACTS_REGISTER.md` | ✅ | 🆕 created |
| `findings/pgd/P36_DELTA_FORENSICS.md` | ⛔ | ✏️ edited |
| `findings/pgd/P3H_HINGE_DYNAMICS.md` | ✅ | 🆕 created |
| `findings/pgd/PGD_STORY_SO_FAR.md` | 🟡 | ✏️ edited |
| `findings/pgd/PREREG_2026-07-27.md` | ✅ | ✏️ edited |
| `findings/pgd/RECON_GEN_INVENTORY.md` | 🟡 | ✏️ edited |
| `findings/pgd/RECON_JSON_SCHEMA.md` | 🟡 | ✏️ edited |
| `findings/pgd/RUNG2_0_feasibility.md` | 🟡 | ✏️ edited |
| `findings/pgd/RUNG2_1_EXECUTION_PLAN.md` | ⛔ | ✏️ edited |
| `findings/pgd/RUNG2_1_SMOKE3_RESULTS.md` | 🟡 | ✏️ edited |
| `findings/pgd/RUNG2_1_SMOKE_RESULTS.md` | ⛔ | ✏️ edited |
| `findings/pgd/RUNG2_1_SWEEP_RESULTS.md` | ⛔ | — unchanged |
| `findings/pgd/RUNG2_1_TIER1_RESULTS.md` | ⛔ | — unchanged |
| `findings/pgd/RUNG2_2_AUDIT_REPAIR.md` | ✅ | ✏️ edited |
| `findings/pgd/RUNG2_2_C2B_FALSIFICATION.md` | 🟡 | ✏️ edited |
| `findings/pgd/RUNG2_2_D1_CORRECTION.md` | ✅ | ✏️ edited |
| `findings/pgd/RUNG2_2_D1_PROPAGATION.md` | 🟡 | ✏️ edited |
| `findings/pgd/RUNG2_2_L1C_BLIND_VERIFY.md` | ⛔ | ✏️ edited |
| `findings/pgd/RUNG2_2_L1C_REPAIR.md` | ⛔ | ✏️ edited |
| `findings/pgd/RUNG2_2_LEAK_NULL.md` | ⛔ | ✏️ edited |
| `findings/pgd/RUNG2_2_MASTER_PLAN.md` | 🟡 | ✏️ edited |
| `findings/pgd/RUNG2_2_OVERNIGHT.md` | 🟡 | ✏️ edited |
| `findings/pgd/RUNG2_2_POSTER_SCOPE.md` | ⛔ | — unchanged |
| `findings/pgd/RUNG2_2_POWER_SIZING.md` | 🟡 | ✏️ edited |
| `findings/pgd/RUNG2_2_PRINT_READY.md` | ⛔ | ✏️ edited |
| `findings/pgd/RUNG2_2_TOOLING.md` | ⛔ | ✏️ edited |
| `findings/pgd/RUNG2_2_ZEROGPU.md` | 🟡 | ✏️ edited |
| `findings/pgd/SESSION_LOG_2026-07-28_29.md` | ✅ | 🆕 created |
| `findings/pgd/_d1prop/c2b-falsification.md` | 🗄 | — unchanged |
| `findings/pgd/_d1prop/consistency-sweep.md` | 🗄 | — unchanged |
| `findings/pgd/_d1prop/finalise-handover.md` | 🗄 | — unchanged |
| `findings/pgd/_d1prop/poster-scope-propagation.md` | 🗄 | — unchanged |
| `findings/pgd/_d1prop/prereg-a2-a3-posthoc-audit.md` | 🗄 | — unchanged |
| `findings/pgd/_d1prop/prereg-a2-a3.md` | 🗄 | — unchanged |
| `findings/pgd/_d1prop/story-masterplan.md` | 🗄 | — unchanged |
| `findings/pgd/_d1prop/teammate-advisory-and-json-fix.md` | 🗄 | — unchanged |
| `findings/pgd/_d1prop/verify-propagation.md` | 🗄 | — unchanged |
| `findings/phase1/PHASE1_A_baselines.md` | ✅ | — unchanged |
| `findings/phase1/PHASE1_B_detector_map.md` | ✅ | — unchanged |
| `findings/phase1/PHASE1_C_audio.md` | ✅ | — unchanged |
| `findings/phase1/PHASE1_C_audio_VERIFICATION.md` | ✅ | — unchanged |
| `findings/pre_phase1/PRE1_1_fusion_gate.md` | ✅ | — unchanged |
| `findings/pre_phase1/PRE1_2_audio_controls.md` | ✅ | — unchanged |
| `findings/pre_phase1/PRE1_3_hardened_scorer.md` | ✅ | — unchanged |
| `findings/pre_phase1/PRE1_4_reproducibility.md` | ✅ | — unchanged |
| `findings/pre_phase1/PRE1_5_clean_audio_rerun.md` | ✅ | — unchanged |
| `findings/pre_phase2/PP2_1a_symbolic_retry.md` | ✅ | — unchanged |
| `findings/pre_phase2/RECON_A_ben5_reproduction.md` | ✅ | — unchanged |
| `findings/pre_phase2/RECON_B_detector_reconciliation.md` | ✅ | — unchanged |

**Not in this table, and not carried by `rsync -av MD/`:** the repo-root **`README.md`**, rewritten
this sweep from a 14-byte stub into the top-level entry point. Copy it separately if box-pc needs it.

---

## §7 — WHAT THIS SWEEP CHANGED IN PRACTICE

Applied at close-out, all short and unambiguous, all traced to source before writing:

1. **`PROJECT_EXPLAINER` §7.1** — added the held-out qualifier: **1 of 32** cells, Wilson95
   [0.0055, 0.1574], vs **3/4** for the ceiling control, Fisher p = 0.00219. The 8/8 is a
   *reachability* result, not a portable attack.
2. **`PROJECT_EXPLAINER` §7.2** — added **n = 1**, with the source's own wording
   (*"an existence proof of generalisation, not a distribution over targets"*).
3. **`PROJECT_EXPLAINER` §7.5** — added the three qualifiers that must travel with the dose law
   (post-clipping **0.972 / 0.927**; carrier-free measurements, **not** the arbitration, which
   returned `UNINFORMATIVE` on all six families; trained **without any transform in the loop**), and
   corrected the mandated wording to **"~0.93" / "≥ 0.927", never "≥ 0.93"** — the latter
   misclassifies a 6/8-emitting condition as dead, **in the project's own favour**.
4. **`STATE_OF_PLAY` §2.2** — 🚨 the most consequential fix. As written it instructed a human to tell
   a teammate to weaken **`p = 0.0005 / 0.0004` (exact McNemar, n = 72 paired)** — a **correct,
   independently measured** result on *his* corpus, of *a different quantity*, which **T-1 does not
   touch**. `OUTBOUND` §1 is headed *"READ THIS BEFORE T-1, OR TWO ITEMS WILL LOOK ABSURD"*; that
   warning had been dropped in synthesis. Restored.
5. **`STATE_OF_PLAY` §2** — **three actions → four**; added **§2.4**, the codec-certificate
   amendment (propagated to `PROJECT_EXPLAINER`, root `README.md`, and map §9.1).

---

## §8 — THE PROCESS LESSON

The three synthesis documents were written by careful readers who had all the sources open, and
**~1 claim in 6 was still wrong**. Every error was of the same kind: a number carried one hop
without re-opening the file it came from. Two of them (X3 "survives", X4 "every transform") were
**re-assertions of claims the project had already formally retracted** — the retraction was in a
banner the summariser did not re-read.

> **A summary is a measurement of the source, and an unverified measurement is not a result.**
> Trace before you print. "It appears nowhere" needs tracing too (§1.1).

The countermeasure now in place is structural: `STATE_OF_PLAY` §9 gives every document a **status
glyph**, so ⛔ is visible *before* a reader lifts a sentence out of it.
