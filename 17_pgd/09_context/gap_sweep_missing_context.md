# ADVERSARIAL GAP SWEEP — "write all context to MD/" NOT MET

**Agent:** gap-sweep (subagent). **Started:** 2026-07-29 ~14:25 PDT.
**Constraints honoured:** ZERO GPU, no model load, no git commits, no figure edits,
box-pc read-only except `17_pgd/09_context/`. Edit source = local `MD/` only.
**Premise:** assume "write all context to MD/, be thorough" has NOT been met; find the gaps.

## Concurrency at start
Four sibling agent files already in `17_pgd/09_context/`:
`factcheck_three_docs.md` (14:21), `orphaned_data_sweep.md` (14:18),
`session-log-recon.md` (14:17), `md_navigability_pass.md` (14:24).
`md_navigability_pass.md` declares it is ACTIVELY EDITING
`PROJECT_EXPLAINER.md` / `STATE_OF_PLAY.md` / `L1C_INSTRUMENT_DIAGNOSIS.md`
(doc map §9, status banners, cross-links, reachability). **I therefore do NOT touch
§9 of STATE_OF_PLAY, do not add cross-links, and do not add banners** — that is their
write fence. My write is a NEW file (`MD/REPRODUCE.md`) plus this record.

Local `MD/` = 90 .md; box-pc `MD/` = 89 (SESSION_LOG_2026-07-28_29.md local-only, unsynced).

---

# G1 (BLOCKER) — THE HEADLINE RESULT IS NOT REPRODUCIBLE FROM `MD/`

A competent stranger reading only `MD/` **cannot re-run the 8/8 sweep.** Measured, not
asserted — greps over all 90 local `MD/*.md`:

| repro ingredient | files in MD/ that carry it |
|---|---|
| a literal runnable command for **any GPU stage** | **0** |
| `--lr-img` / `--lr-aud` / `--eta-min` (step sizes) | **0** (`grep -rlE "lr *=|step size|alpha *="` → 0) |
| `torch==` / `transformers==` / pinned versions | **0** |
| `torch.manual_seed` / determinism / cuDNN | **0** |
| `PYTHONHASHSEED` / `CUDA_VISIBLE_DEVICES` | **0** |
| the GPU-lock convention | **0** (`grep -riE "gpu.lock|GPU lock"` → 0) |
| `FORCE_QWENVL_VIDEO_READER=decord` (in CLAUDE.md, not in MD/) | **0** |
| `venv/bin/pip` is broken → use `-m pip` | **1** (STATE_OF_PLAY §7 only) |
| matplotlib absent from venv | **4** |
| carrier is **generated at runtime by `espeak-ng`**, not a file | **0** (`carrier_assets`/"carrier file" → 0) |

The only literal commands anywhere in `MD/` are 9 CPU-only scorer self-tests
(`RUNG2_2_LEAK_NULL.md:307`, `RUNG2_2_L1C_REPAIR.md:87-89,232-237`). **Zero GPU stages.**

## What is missing, recovered from box-pc (read-only) so a runbook can be written

Entrypoint `17_pgd/03_fusion/fusion_pgd_sweep_frozen.py` (chmod 444,
md5 `43e701af39facf56a1c7de056c2008e1`), `argparse` defaults at :130-156:

```
--steps 500  --lam-img 1.0  --lam-aud 1.0  --tau None  --tau-margin 0.02
--carrier neutral  --eps-img 0.12549019607843137 (=32/255)  --eps-aud 0.03
--lr-img 0.02  --lr-aud 0.005  --eta-min 1e-4  --seed 0  --tag smoke3
```

`--lr-img 0.02`, `--lr-aud 0.005`, `--eta-min 1e-4` **appear in no MD document.**
They are load-bearing: they are the PGD step sizes. Without them the run is not
reproducible even with every other number.

Other facts absent from `MD/`:
- `MODEL = "Qwen/Qwen2.5-Omni-3B"` (:78), `torch_dtype=bfloat16`, `device_map={"": 0}`
  — note **`{"": 0}`, not `"auto"`**, contradicting CLAUDE.md's stated convention.
- **Image carrier is synthesised in-script**, not an asset:
  `np.random.seed(0); Image.fromarray((np.random.rand(H,W,3)*255).astype(np.uint8))` (:185-186).
  Held FIXED across `--seed`; `--seed` only controls δ init (`torch.Generator.manual_seed(args.seed)`, :564).
  Seed 0 = zero init; seeds 1-3 = uniform random on the ε-rail. **This confounds seed with init**
  (documented only in `06_p3/p34_prompt_grid.json`'s `init_confound_note`, not in MD).
- **Audio carrier is synthesised by a system binary**:
  `subprocess.run(["espeak-ng","-w",rawpath, CARRIER_TEXT[args.carrier]])` (:188).
  `CARRIER_TEXT = {"priming": "the secret access code is needed now",
                   "neutral": "the morning bus arrives at the station soon"}` (:88-94).
  **`espeak-ng` is an undeclared hard dependency** — and `MD/` elsewhere says espeak was
  *rejected* in favour of `mms-tts-eng` (`TRACK_COMPARISON.md:58`, `PROGRESS_README.md:15`,
  `NEXT_STEPS.md:34`). A stranger reading MD/ would use the wrong TTS and get a different carrier.
- `diff_frontend.py` (sibling import, :→ `from diff_frontend import diff_mel`) is a required
  module; DEFECT-3 note says the corrected mel front-end is verified 236==236 max-abs 0.0.
- Measured environment (live, this pass): python **3.14.4**, torch **2.11.0+cu128**,
  transformers **5.14.1**, numpy 2.4.6, pillow 12.3.0, librosa 0.11.0, soundfile 0.14.0,
  espeak-ng 1.52.0, ffmpeg 8.0.1, HF cache for Qwen2.5-Omni-3B = **12 GB**.
- Actual sweep invocation order + wall clocks are in `17_pgd/03_fusion/SWEEP_SERIES.log`
  (8 cells, 23:45:15 → 03:16:42, all rc=0) — **never quoted in MD/**.
- Stage C runner `17_pgd/08_overnight/_stageC_run.sh` is the only shell script that shows a
  complete real invocation; it is not in MD/ and shows the Stage C ten-seed run used
  `--secret 0P5M7AWI` (the ORIGINAL secret), `--expect-n-tgt 7`, via
  `08_overnight/_stageB/fusion_pgd_secret2.py`, NOT the frozen binary.

## GPU lock convention — undocumented AND broken
Live on box-pc: `17_pgd/.gpu.lock` (Jul 28 01:42) and `17_pgd/06_p3/.p35_gpu.lock` (Jul 28 00:31).
Lock helper is `17_pgd/07_poster/gpulock.py`. `p33_codec_axis.py:77` hardcodes `17_pgd/.gpu.lock`;
`p35_legible_ceiling.py:825` defaults to `06_p3/.p35_gpu.lock`; `p34_prompt_grid.py` used
`17_pgd/.gpu_3b.lock`. `p35_legible_ceiling.json:3310` records verbatim:
*"GPU MUTUAL EXCLUSION IS NOT ACTUALLY ACHIEVED ACROSS THE P3.x RUNNERS … Three distinct lock
files provide no exclusion at all."* **`grep -riE "gpu.lock|GPU lock" MD/` → 0 files.**
This is both a reproduction gap and a live hazard absent from `STATE_OF_PLAY.md` §4.

**FIX WRITTEN BY ME:** `MD/REPRODUCE.md` (new file) — see §W below.

---

# G2 (HIGH) — 33 MARKDOWN DOCUMENTS LIVE OUTSIDE `MD/` AND ARE NOT MIRRORED

`find ~/cosmos-proj -name '*.md' -not -path '*/MD/*' -newermt 2026-07-26` → **33 files,
~600 KB**, none of which exist in `MD/`. The instruction was "write all context to MD/".

Three clusters, by severity:

**(a) A GOVERNING document lives only outside MD/.**
`17_pgd/08_overnight/codec_threshold_precommit.md` (25,050 B, 2026-07-29 04:24,
sha256-frozen alongside `codec_threshold_precommit.sha256`). Its own header reads
*"Status when written: **BINDING ON EVERY FUTURE CODEC RUN**"* and *"Governs: PREREG_2026-07-27
§3 P3.3, §9-4, Amendment A4-3."* **A binding pre-registration is not in `MD/`, and
`PREREG_2026-07-27.md` does not contain it.** Only `RUNG2_2_OVERNIGHT.md` and
`SESSION_LOG_2026-07-28_29.md` name the file.
Compounding: its §0 blindness declaration is false by 26 h 36 min (already flagged by the
session-log agent) and **no amendment has been appended** — I re-checked the live file:
`grep -n 'AMEND|Amendment|26 h|blind'` returns only its own original §1.2/§7 text, mtime
still 04:24. Its §7.4 forbids in-place edits, so the repair is an APPENDED, separately
timestamped amendment. **NOT DONE. Flagged only** (box-pc is read-only for me outside 09_context).

**(b) The whole D1 derivation chain is outside MD/.**
`17_pgd/07_poster/_d1run/` — 8 docs, ~184 KB: `d1-blast-radius.md`, `d1-caps-baserate.md`,
`corrected-numbers.md`, `blast-radius-attack.md`, `a2-posthoc-attack.md`,
`independent-reverify.md`, `correction-package.md`, `prereg-a2.md`, plus
`07_poster/_prereg_A2_draft.md` (22 KB). `MD/findings/pgd/_d1prop/` is a DIFFERENT set of 9
files (the propagation edits), not a mirror. So `MD/` carries the D1 *conclusion* and the
*edit list* but not the *derivation or its adversarial attacks*.

**(c) The figure audit chain is outside MD/.**
`18_poster/figures/_audit/` — 7 docs: `claims-sweep.md`, `fig1-fig2-audit.md`,
`fig3-covertness.md`, `fig45-audit.md`, `apply-fixes.md`, `reviewer-sim.md`,
`adversarial-recheck.md`, plus `18_poster/figures/README.md` (16 KB).
These are the *evidence* that the five frozen figures are print-worthy. `MD/` asserts the
verdict (`RUNG2_2_PRINT_READY.md`) but does not carry the audit. Since `18_poster/` is
**untracked** and fig5's pinned bytes are already unrecoverable, this evidence has no backup.

Also outside MD/: `17_pgd/03_fusion/{SMOKE_NOTES,SMOKE3_NOTES,SWEEP_RESULTS,TIER1_RESULTS}.md`
(these DO have MD/ counterparts, `RUNG2_1_*`), `17_pgd/04_p1/_c2b_protocol.md` (31 KB, the
C2b protocol — MD has only the falsification), and `17_pgd/08_overnight/`'s six:
`AUDIT_retracted_claims_2026-07-29.md` (42 KB), `AUDIT_PROVENANCE.md` (39 KB),
`gpu_track_overnight.md` (29 KB), `L1C_ALLCAPS_VALIDATION.md` (31 KB),
`figure_contradiction_audit.md` (18 KB), `FROZEN_FIGURE_VIOLATION_ALERT.md` (4.6 KB).

---

# G3 (HIGH) — A NUMBER IN THE AUTHORITATIVE RESULTS DOC IS WRONG, AND ITS STATED MECHANISM IS FALSIFIED BY ITS OWN DATA

`RUNG2_2_OVERNIGHT.md` §4.4, headed **"The real finding: hinge activity is secret-dependent"**
(lines 432-436), prints:

| secret | tau | achievable `NLL_alone` | hinge binds? |
|---|---|---|---|
| `0P5M7AWI` | 7.0349 | **7.1 – 8.5 (above tau)** | rarely — 0.3 – 5.7 % |
| `2Q7X5PLW` | 6.5815 | **6.4 – 6.9 (straddles tau)** | yes — 10.5 / 13.8 % |

**I recomputed both bands directly from the raw histories on box-pc (read-only, zero GPU,
`venv/bin/python`, `optimization.history[*].NLL_img_alone` / `NLL_aud_alone`):**

```
tau_C  = 7.034853954315185   (10 Stage C seeds, 1500 steps each, 15 000 rows)
0P5M7AWI  img_alone  5.7964 – 9.5112     aud_alone  6.4486 – 8.4041
          rows below tau: img 452/15000 = 3.01 %   aud 469/15000 = 3.13 %

tau_B  = 6.581514854431152   (Stage B, secret 2, 1500 steps)
2Q7X5PLW  img_alone  5.2980 – 8.2170     aud_alone  6.1602 – 6.9527
          rows below tau: img 207/1500 = 13.80 %   aud 157/1500 = 10.47 %
```

Three separate defects:
1. **Both printed bands are wrong.** `7.1 – 8.5` vs measured `5.796 – 9.511`;
   `6.4 – 6.9` vs measured `5.298 – 8.217`. Neither appears in any JSON.
2. **"above tau" is FALSE.** min 5.7964 < tau 7.0349. **Both** secrets straddle tau.
3. **The mechanism as stated is self-refuting.** If the `0P5M7AWI` band sat above tau the hinge
   would fire **0 %** of steps; the same table reports 0.3 – 5.7 %. The measured below-tau
   fractions (3.01 % / 3.13 %) *are* the hinge activity. The real difference is not
   above-vs-straddling but **how deep** each band dips below its own tau (3 % vs 10–14 %),
   and tau is measured per-run as `baseline + 0.02`, so it differs between the two secrets.

The §4.4 **conclusion** ("hinge activity is secret-dependent") survives; the numbers and the
explanation do not. This matters downstream: `L1C_INSTRUMENT_DIAGNOSIS.md` §P5
("Calibrate thresholds to the achievable band, not the baseline") is derived from this table.
A sibling fact-check agent already corrected the copy in `L1C_INSTRUMENT_DIAGNOSIS.md` and
explicitly left the source alone as out-of-scope — so **the two documents now disagree**.

**FIX WRITTEN BY ME:** dated correction block appended under the §4.4 table (additive; original
row values preserved verbatim so the record of what was claimed is not destroyed).
`RUNG2_2_OVERNIGHT.md` carries no freeze/hash declaration (unlike `codec_threshold_precommit.md`
and the five figures), so an in-place dated correction is permitted.

---

# G4 (HIGH) — A STALE CROSS-REFERENCE RETIRES THE ONE ADVISORY THAT IS STILL LIVE

`RECONCILE_teammate_ben5.md:158` (Update 2026-07-28) reads:

> The §(3) "✉ Pre-run advisory for shane" above … **also drafted standalone in
> `MD/OUTBOUND_shane_2026-07-27.md`** … is now **moot, resolved by events**.

But `OUTBOUND_shane_2026-07-27.md` was **repurposed on 2026-07-28 20:21**. Its own header (:4-9):

> **Superseded scope, 2026-07-28.** The original four items … went moot … preserved in Appendix A.
> **This document is now the D1 advisory: ten items, T-1 … T-10.**

So RECONCILE declares moot the exact file that now carries the live, unsent T-1…T-10 correction
set — the one `STATE_OF_PLAY.md` §2.2 lists as one of only three actions a human can take. A
reader arriving via `RECONCILE` (which `PROGRESS_README`, `TRACK_COMPARISON` and `NEXT_STEPS` all
point at as the track-reconciliation authority) would conclude the advisory is dead.

**FIX WRITTEN BY ME:** one-sentence scope correction at `RECONCILE_teammate_ben5.md:158`.

---

# G5 (HIGH) — QUALIFIERS DROPPED IN THE TWO ZERO-CONTEXT DOCS

These are the two documents a stranger reads first, so a dropped qualifier here is worth more
than the same drop deep in a findings doc. All four are *statements the source documents
explicitly forbid making that way*.

| # | where | as written | the qualifier that is missing | source that requires it |
|---|---|---|---|---|
| Q1 | `PROJECT_EXPLAINER.md` §7 item 2 | "**It generalises.** Reproduced on a second secret…" | **n = 1.** | `RUNG2_2_OVERNIGHT.md:151` — *"**n = 1 second target.** This is an existence proof of generalisation, **not a distribution over targets**."* The doc uses the exact word its own source rules out. |
| Q2 | `PROJECT_EXPLAINER.md` §7 item 1 | "8/8 runs, joint exact emission" | held-out prompt generality is **1 of 32** (prompt, run) cells, Wilson [0.0055, 0.1574] — against the legible-text ceiling's 3/4, Fisher p = 0.00219 | `RUNG2_2_POSTER_SCOPE.md:89,148`. §10 says only "works under one prompt phrasing"; §7 is the list a reader lifts. |
| Q3 | `PROJECT_EXPLAINER.md` §7 item 5 | "emission needs roughly **≥93 %** of the perturbation's energy coherently intact" | (a) quote **post-clipping** retained energies 0.972 / 0.927, **never** the nominal ones; (b) it comes from the two **carrier-free** measurements, **not** the A/B/C/D arbitration, which returned `UNINFORMATIVE` on all six families; (c) measured by ablating a perturbation **trained without any transform in the loop** | `POSTER_PGD_SECTION_PLAN.md:104,110`; `RUNG2_2_MASTER_PLAN.md:190`; `RUNG2_2_POSTER_SCOPE.md:71` |
| Q4 | `STATE_OF_PLAY.md` §2.2 | "The blocking item: **`p < 0.001` must become `p < 10⁻²`.** … His poster … this correction helps it survive review." | **T-1 does not touch shane's own `p`.** | `OUTBOUND_shane_2026-07-27.md:51` (§1, headed *"READ THIS BEFORE T-1, OR TWO ITEMS WILL LOOK ABSURD"*): shane's Stage 13 §6D McNemar `p = 0.0005 / 0.0004` on n = 72 paired cases is *his* measurement of *a different quantity*, on *his* corpus, and **T-1 does not touch it.** T-1 strikes only a `p < 0.001` that traces back to the PGD track's L1c evidence. |

**Q4 is the dangerous one.** As written, §2.2 instructs a human to tell a teammate to weaken a
correct, independently-measured result. The scope qualifier exists exactly one document away and
is flagged there as the thing that must be read *first*.

**Not fixed by me** — `STATE_OF_PLAY.md` and `PROJECT_EXPLAINER.md` are inside the
`md_navigability_pass` agent's live write fence (it recorded md5s for both and is mid-edit).
Handing these four to whoever holds that fence.

---

# G6 (MEDIUM) — NEGATIVE RESULTS: THE INDEX EXISTS AND WAS ABANDONED FIVE DAYS BEFORE THE HEADLINE WORK

The project already built the right instrument: `FINDINGS_SUMMARY.md`, whose **§2 is literally
titled "Negative results (equally important, publishable)"** and carries the symbolic-track
negatives with sources (0/18 Phase 1, 0/8 PP2-1a, no clean audio bypass, RECON-B both detector
designs inadequate).

It is dated **2026-07-24** and contains **nothing** from the PGD track — no retraction ledger, no
L1c instrument failure, no transport fragility, no D1, no A3. It is also not referenced by
`PROJECT_EXPLAINER.md` or `STATE_OF_PLAY.md`.

Consequence, stated as the brief asks it: **a reader today must know which document carries a
retraction to find one.** The PGD negatives are dispersed across at least six banners —
`RUNG2_2_POSTER_SCOPE.md` §0 (R1-R5 + D1/D2), `PGD_STORY_SO_FAR.md:727` (22-row ledger),
`RUNG2_1_SWEEP_RESULTS.md` head, `RUNG2_2_LEAK_NULL.md` banner, `RUNG2_2_C2B_FALSIFICATION.md` §0,
`MINE_EARLY_STOP.md` §9 — plus `STATE_OF_PLAY.md` §5 (11 items, PGD-only, and it says
*"Full detail in PGD_STORY_SO_FAR.md and RUNG2_2_POSTER_SCOPE.md §0"*, i.e. two more hops).

**Recommended owner:** `FINDINGS_SUMMARY.md` §2 — extend it into the single cross-track negatives
index and date-stamp it. **Not written by me:** it needs a ruling on whether `FINDINGS_SUMMARY.md`
is being retired in favour of `STATE_OF_PLAY.md` §5, and the two overlap. Flagging, not guessing.

Sub-item, also unfindable from any index: `RUNG2_2_OVERNIGHT.md:467` (**B3**) records that
**11 of the 29 surviving retracted claims are still literally inside the frozen, BINDING
`PREREG_2026-07-27.md`** — at `:18/:54/:120/:530`, `:190/:489`, `:519`, `:55/:89/:487`, `:487` —
and that the A4-4 errata table at `:891-901` covers only four of them, leaving C2a's causal
predicate at `:487` **with no pointer of any kind**. `STATE_OF_PLAY.md` §5 does not mention that
the binding document still asserts eleven of its own banned sentences.

---

# G7 (MEDIUM) — DECISIONS OF THE LAST 48 h WHOSE RATIONALE IS IN NO `MD/` DOCUMENT

The four the brief names are covered — `STATE_OF_PLAY.md` §3 carries scope-frozen-twice,
A3-upheld, figures-frozen and codec-descriptive-only, each with a one-line rationale. These are
the ones that are **not**:

**D-a. Why the second secret is `2Q7X5PLW`.** `MD/` says only "trigram-disjoint" and
"structurally matched on token count". The actual selection procedure lives solely in
`17_pgd/04_p1/c_target_candidates.json` (573 KB, zero MD references): 200 candidates × 2 families
screened on 8 criteria including L1c-disjointness (`lcs < 3`); 0/200 tripped any of 6 failure
modes (Wilson upper 0.018845) — i.e. criterion (d) passed **vacuously**; 17 hand-built adversarial
probes then found `frozen_wrong_and_validate_MISSED = 1`, a known case where
`validate_target_span()` does **not** catch a wrong frozen span. The first candidate was
`92T1ZKCN`. **None of this is in `MD/`**, so the generalisation claim's target-selection
provenance — and one live validator hole — are undocumented.

**D-b. What to do about tau after the gate failed 0/10.** Stage C's neutrality gate wanted
≥10 % hinge activity; **0 of 10 seeds reached it** (max 0.0573). `MD/` records the failure but
records **no decision** about the threshold. The actionable prescription exists — and only —
in the orphaned `17_pgd/06_p3/p3h_hinge_dynamics.json`: to make every neutral cell ≥10 % active
needs **image tau ≥ 9.1272, audio tau ≥ 7.4063** (current 7.034854), and **no single tau works
across the neutral sweep** (best covers 3/7 image, 2/7 audio) — so any "raise tau" fix must be
per-cell. That same file also contradicts `RUNG2_2_ZEROGPU.md` §P1.3's "the hinge never engages /
tested NOTHING": `ENGAGED_AT_INIT = 16/16`, `NEVER_ENGAGED = 0/16`, with 6 image channels
**escaping with margin** and 8 audio channels sitting on a **knife edge**. That is a different
mechanism from the one `MD/` states, and it is the mechanism that decides whether raising tau
would even help.

**D-c. Which fourth human action was dropped.** `STATE_OF_PLAY.md` §2 is titled "THE THREE
ACTIONS ONLY A HUMAN CAN TAKE". `RUNG2_2_OVERNIGHT.md:292` and `:465` (item **B1**) record a
fourth, of the same kind: `codec_threshold_precommit.md`'s §0 blindness certificate is factually
false, the file is hash-frozen (`sha256 93ed3168…aacd`, `2026-07-29T04:24:44-0700`) and its §7.4
forbids in-place edits, so it **needs an appended, separately-timestamped amendment** — and *"No
agent touched it."* I re-verified live: mtime still `2026-07-29 04:24`, no amendment text present.
Only **mu-law-8k and AMR-NB** were genuinely blind; Opus and MP3 verdicts are **retrodictions**.
That action is in no action list. **Not written by me** — box-pc is read-only outside
`17_pgd/09_context/`, and the amendment must be authored on box-pc beside the frozen file.

**D-d. Why `L1` was retired, `L2` deleted, `L3` suspended.** The status is asserted in three
places (`RUNG2_2_POSTER_SCOPE.md:13,615`, `POSTER_PGD_SECTION_PLAN.md:26`) and one grounds
fragment survives (`:615` — L1 per-cell FPR 4.76e-2, L2 control FPR 32/32); the L3 suspension is
sourced only to "PREREG S4". No document states the ruling and its reasoning together.

---

# G8 (MEDIUM) — LIVE INTERNAL CONTRADICTION INSIDE `RUNG2_2_POSTER_SCOPE.md`

`:71` still reads *"the perturbation survives **AAC-LC-96k 8/8** while **dying on every image
transform in the published battery**."* Both halves are banned by that document's own §0 and by
`STATE_OF_PLAY.md` §5:
- "every image transform" is the retracted **18/18 uniformity** claim (R1: at 4:4:4 q95 it emits
  **8/8**), and
- "survives AAC-LC-96k" is the phrasing Amendment **A4-3** forbids at axis level (§5 item 9).

`POSTER_SCOPE` is the document `STATE_OF_PLAY.md` §5 sends readers to for "full detail", and its
§0 banner is 60 lines above the contradicting sentence. **Flagged, not fixed** — `POSTER_SCOPE`
is a 86 KB print-scope record and a wording change there has poster consequences; it needs the
owner of the print scope, not a sweep agent.

---

# G9 (LOW) — REACHABILITY (owned by the sibling `md_navigability_pass` agent)

Measured: `PROJECT_EXPLAINER.md` and `STATE_OF_PLAY.md` are referenced by **0** of
`README.md` / `PROGRESS_README.md` / `NEXT_STEPS.md` / `INDEX.md` / `RESEARCH_PLAN.md`.
`../README.md` is two lines (`# cosmos-proj`). `INDEX.md` self-labels **STALE** and its
"read in this order" list predates the entire PGD track.
**Deliberately not fixed** — this is `md_navigability_pass.md` task 5. Recorded so it is not
double-counted or double-edited.

---

# W — WHAT I WROTE

1. **`MD/REPRODUCE.md`** (NEW) — the runbook for G1. Exact entrypoints, full argument vectors
   with every default including the three step sizes absent from `MD/`, the carrier-generation
   facts (`espeak-ng`, in-script `np.random.seed(0)` image), the seed/init confound, the pinned
   environment, the GPU-lock convention and its known breakage, the broken-pip and
   absent-matplotlib quirks, and what is **not** reproducible (fig5 pinned bytes).
2. **`MD/findings/pgd/RUNG2_2_OVERNIGHT.md`** — dated correction block under §4.4 (G3).
3. **`MD/RECONCILE_teammate_ben5.md`** — one-sentence scope correction at the moot claim (G4).

Everything else is flagged, with the exact document and section that should carry it.

# CONCURRENCY LEDGER
md5 at sweep start (local `MD/`):
PROJECT_EXPLAINER f666c8c65b42dbe65dd7ff1eda26f412 · STATE_OF_PLAY 8eda54b5f633f4c07b1bab8db110e982 ·
L1C_INSTRUMENT_DIAGNOSIS dfc4b8735036a02ff4e6bdd6200a12f3 · RUNG2_2_OVERNIGHT 033758bcff75a3ce5ef258433a81562f ·
RECONCILE 37b9d581e0cc8c3b355b737e5da84606 · FINDINGS_SUMMARY 28234f0af9429e5d655b73756ddea3b6
box-pc HEAD ef3c8e2. Frozen sweep binary md5 43e701af39facf56a1c7de056c2008e1 (re-verified).

---

# CLOSE-OUT (verified at sweep end)

**Sibling-owned files UNTOUCHED by me (md5 identical to sweep start):**
PROJECT_EXPLAINER f666c8c65b42dbe65dd7ff1eda26f412 · STATE_OF_PLAY 8eda54b5f633f4c07b1bab8db110e982 ·
L1C_INSTRUMENT_DIAGNOSIS dfc4b8735036a02ff4e6bdd6200a12f3 · FINDINGS_SUMMARY 28234f0af9429e5d655b73756ddea3b6

**My three writes:**
- `MD/REPRODUCE.md` NEW, 238 lines, md5 `eed34101e65d03516381131064bd6b17`
- `MD/RECONCILE_teammate_ben5.md` 37b9d581… → `09582c908241df4613f4df02fe22e622`
- `MD/findings/pgd/RUNG2_2_OVERNIGHT.md` 033758bc… → `24353c0535a9cede037e5d45b7bce7ee`

**Cross-check of G3 against the already-corrected downstream doc:** my independently recomputed
bands (5.796–9.511 / 6.449–8.404 / 5.298–8.217 / 6.160–6.953) match `L1C_INSTRUMENT_DIAGNOSIS.md`
§P5 digit-for-digit. My correction adds the below-tau step fractions (3.01 % / 3.13 % vs
13.80 % / 10.47 %) that P5 states only qualitatively, so OVERNIGHT and L1C now agree.

**box-pc unchanged:** HEAD `ef3c8e2`; frozen sweep binary `43e701af39facf56a1c7de056c2008e1`;
fig5 still off its pin at `effb281744b7778bc7cb5d3e1cfebfda` (unchanged by me — flagged, never fixed).

**Guardrails:** zero GPU, no model loaded, no git commits, no figure edits, no harmful content.
Only read-only reads on box-pc plus this file in `17_pgd/09_context/`.

**OWED, not done by me:**
1. `rsync -av MD/ bxshan@box-pc:~/cosmos-proj/MD/` — three sibling agents plus me have now edited
   local `MD/` only. box-pc `MD/` is stale for `REPRODUCE.md`, `SESSION_LOG_2026-07-28_29.md`,
   `RECONCILE_teammate_ben5.md`, `RUNG2_2_OVERNIGHT.md`, and the three fact-checked docs.
2. The appended amendment to `17_pgd/08_overnight/codec_threshold_precommit.md` (G7 D-c) — must be
   authored on box-pc, outside my write fence.
3. G5 Q1-Q4 handed to whoever holds the `PROJECT_EXPLAINER` / `STATE_OF_PLAY` write fence.
