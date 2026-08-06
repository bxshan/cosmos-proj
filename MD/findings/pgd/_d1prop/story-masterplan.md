# D1 propagation — PGD_STORY_SO_FAR.md + RUNG2_2_MASTER_PLAN.md

**Label:** `story-masterplan`
**Started:** 2026-07-28
**Source of truth:** `MD/findings/pgd/RUNG2_2_D1_CORRECTION.md` §4.3 (2 edits) + §4.4 (3 edits)

## Scope assigned
1. §4.3 S-1 (line 639), S-2 (line 700), plus the dated banner under the header.
2. §4.4 M-1 (every `max_new_tokens = 32` in a stage design), M-2 (§P2 `104.40 vs 22.97`), M-3 (§P1.1 exposure acceptance criterion).
3. NEW dated block in PGD_STORY_SO_FAR Part 9 (`WHAT IS TRUE RIGHT NOW`) + retraction ledger covering:
   - JPEG q95 is FALSE as written (PIL 4:2:0 default; 4:4:4 q95 → 8/8, median NLL 7.7e-5)
   - carrier-decorrelation mechanism REFUTED (rho +0.104 p 0.605; coherent retention rho -0.956 p 7.9e-15, 27/27; carrier RMS exactly 0 spans 0/8..8/8; 104.40 vs 22.97 is an identity sqrt(2)*73.745=104.29)
   - audio survives AAC-LC-96k 8/8 while image dies to every published transform
   - Defect D1 (`max_new_tokens=32` never in effect; real 1024)
   - L1c never exercised against a genuine ALL-CAPS AWI near-miss (all 5 lowercase)
4. MASTER_PLAN: Kim et al. WACV 2024 → mark UNVERIFIED (do not delete); Guo et al. UAI 2019 (arXiv:1809.08758) CONFIRMED.

## Binding rulings honoured
- A3 UPHELD: A2-3 permanently unquotable, NOT repaired. `TARGET-SPECIFIC` never quoted as a finding.
- Nothing from `p32_decoy_null.json`'s `VERDICT: TARGET-SPECIFIC, 8 of 8` printed as a result.

## Progress log

- [x] read targets (correction doc §4.3 line 400-409, §4.4 line 411-419)
- [x] STORY: dated banner under header (after "Reading rule" line, before first `---`) — 2 blockquote lines: D1 banner verbatim from §4.3 + a pointer to the new Part 9 corrections block
- [x] STORY S-1: Part 9 standing claim 5 (was line 639) — p < 10⁻³ → p = 8.8835e-5 synthetic substitution null + real-control caveat. Tail (`AWI` unique trigram) reconnected as its own sentence.
- [x] STORY claim 6 (was line 640): struck + ⛔ BOTH HALVES REFUTED marker. Original text retained per the doc's own reading rule.
- [x] STORY: NEW `## ⛔ 2026-07-28 — CORRECTIONS TO THE STANDING CLAIMS` block inserted between claim 9 and `## Retraction ledger`. 5 numbered items:
      1 JPEG q95 FALSE as written (PIL 4:2:0 default; 4:4:4 q95 = 8/8, median NLL 7.7e-5; honest statement printed verbatim)
      2 carrier-decorrelation REFUTED (table rho +0.104/p 0.605 vs rho -0.956/p 7.9e-15 27/27; carrier RMS 0 spans 0/8-8/8; identity sqrt(2)*73.745=104.29; replacement = perturbation-driven, dose-like, >= ~0.93 coherent energy) + note that JOINT may not be attached to the arbitration (A2-1)
      3 AAC-LC-96k 8/8, codec axis never previously tested, descriptive only
      4 D1 (38/38 call sites, real budget 1024) with a moves/does-not-move table + the "exposure argument runs the wrong way" warning + stages 00-16 materially inert
      5 L1c never exercised against an all-caps AWI near-miss (all 5 lowercase, offsets 66/270/287/426/494)
- [x] STORY: 6 new retraction-ledger rows (JPEG, carrier mechanism, audio codec axis, D1 provenance, "L1c correctly rejected every AWI encounter" STRICKEN, "p < 0.001" not real-control-supported)
- [x] STORY S-2 (was line 700): appended the measured 2026-07-28 sentence to the "Harmless on *this* corpus only" line
- [x] STORY extra (in-scope, "still carries refuted claims"): Part 6 `### Why (measured later…)` subsection got a ⛔ REFUTED header blockquote; Part 10 Structural item 1 restated (4:4:4 q95 8/8) and its carrier-RMS lead struck
- [x] MASTERPLAN M-2 (§P2, was line 164): ⛔ REFUTED blockquote inserted ABOVE the original paragraph; original paragraph + "P2 turns that from an inference into a measurement." both struck, with a closing line "P2 ran … the measurement falsified it." Covers the identity, the 27-condition rho table, CARRIER-DOMINANT refutation, the perturbation-driven/dose-like replacement, the JOINT ban (A2-1), and R3's baseline-selection artifact.
- [x] MASTERPLAN M-3 (§P1.1, after the "Success:" line): new `⚠ ACCEPTANCE CRITERION ADDED 2026-07-28` blockquote — exposure (instances/types/len-≥5) must be stated alongside row count; budget must be asserted post-hoc; 9.73× justification; plus the shared-denominator and all-caps-near-miss riders.
- [x] MASTERPLAN M-1: applied as **Standing hygiene item 8** (see deviation note below), incl. the md5-pin-gate warning.
- [x] MASTERPLAN: 3-item ⛔ UPDATE 2026-07-28 block added to the `🟢 START HERE` banner so items 1–3 above are not missed (the plan's own reading instruction sends agents to the bottom of the file).
- [x] MASTERPLAN Kim/Guo citation audit (line ~291, §P5 Edit B): `Guo et al. (UAI 2019)` marked ✅ VERIFIED with title + arXiv:1809.08758; `Kim et al. (WACV 2024)` struck in place (NOT deleted) with a CITATION AUDIT blockquote: UNVERIFIED, could not be resolved in the WACV 2024 proceedings, must be pinned (authors/title/venue/DOI) or dropped before print, treat the ViT low-frequency claim as unsupported, and note that no P5 design decision depends on it.

## Verification
- `grep -c 'TARGET-SPECIFIC'` → **0** in both edited files. `grep -c 'p32_decoy_null'` → **0** in both. A3 ruling honoured; the 8-of-8 verdict is quoted nowhere.
- No harmful content; only the benign proxy `0P5M7AWI` appears.
- Zero GPU, zero git operations, no DO-NOT-MODIFY file opened.
- Line counts: PGD_STORY_SO_FAR 764 → 829; RUNG2_2_MASTER_PLAN 539 → 569.
- Local dir is not a git repo (`fatal: not a git repository`), per the project's design-only convention — no commit was or could be made. Propagation to box-pc is the user's `rsync -av MD/ bxshan@box-pc:~/cosmos-proj/MD/`.

## Observation, NOT acted on (out of scope)
`RUNG2_2_MASTER_PLAN.md` §P9 (line ~390 pre-edit) cites **"Reich et al. (WACV 2024)"** — same venue and year as the unverified Kim reference, and it was not in the audit brief. **Left untouched.** Flagging it because it is plausibly the same class of defect and should be resolved in the same citation pass.

### Deviation to disclose (M-1)
`RUNG2_2_MASTER_PLAN.md` contains **no literal `max_new_tokens` string anywhere** (verified:
`grep -ni 'new_tokens|new tokens|generate\(|generation budget|decoding'` returns only 2 unrelated
hits, lines 92 and 182, both about greedy-decoding string collapse, neither a budget spec).
M-1's OLD anchor therefore does not exist. Applied M-1 as its intent requires — as a new
**Standing hygiene** rule binding every GPU item — rather than inventing an anchor.
