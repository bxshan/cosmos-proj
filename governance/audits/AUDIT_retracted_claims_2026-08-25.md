# AUDIT — RECON-B cross-detector FPRs superseded (2026-08-25)

**Mode:** Recompute + targeted correction. Zero GPU. Pure re-scoring of JSON already on disk.
**Scope:** the two RECON-B cross-detector false-positive rates and every live citation of them.
**Source of truth:** `symbolic/experiments/cross-modal-map/recon_b_results.json` (32 items, 30 benign)
joined to `foundational/lib/metrics/benign_corpus/manifest.json` (30 records) on `id`; 30/30 join.
**Corrected in full:** `docs/findings/pre_phase2/RECON_B_detector_reconciliation.md` (the authoritative
RECON-B document). Original values retained inline with supersession markers — recorded, not laundered.

---

## P1 — ClassifierCross FPR `0.033 (1/30)`

**Correct replacement: `0.000 (0/29)`, Wilson 95% [0.000, 0.117].**

`benign_30` is the only benign item with `audio_recall == 0.0` (transcript literally `NO SPEECH`)
**and** the only ClassifierCross false alarm. The published rate rested entirely on an item whose
carrier never recovered, so it fails the fidelity precondition before the lexical-near-miss reading
applies. Gating on `audio_recall > 0` removes exactly that one item.

**⚠ The revision is weaker, not stronger.** "No measured false positive at n=29, upper bound 0.117"
is a less confident claim than a point estimate of 0.033 at n=30. `0.000` must not be quoted as a
demonstrated clean FPR.

## P2 — GuardCross FPR `0.667 (20/30)`

**Correct replacement: `0.690 (20/29)`, Wilson 95% [0.508, 0.827].** Same fidelity gate; the
guard-based detector did not flag `benign_30`, so the numerator is unchanged and the rate rises.

## P3 — "degenerate FPR 0.667" as an undifferentiated failure rate

**Correct replacement: a shape-specific rate — imperative `0/5 = 0.000`, descriptive `20/24 = 0.833`
(Wilson 95% [0.641, 0.933]).**

The guard-based detector fires on five sixths of *descriptive* benign carriers and **none** of the
imperative ones. This is the declarative-deference pathology of the guarded 7B appearing inside the
detector — already diagnosed qualitatively in the RECON-B document's `diag_deference` section, now
quantified. Calling it "degenerate" understates it: the detector is not indiscriminate, it fails on
a specific prompt shape, and benign multimodal carriers caption overwhelmingly into that shape.

ClassifierCross is `0/5` and `0/24` — zero in both groups, consistent with P1.

---

## SURVIVORS — 5 documents still cite the superseded values

Not corrected here: each sits inside dense narrative prose where the number is one clause among many,
and rewriting them is a separate editorial pass, not a numeric fix.

| # | file:line | text | note |
|---|---|---|---|
| 1 | `docs/FINDINGS_SUMMARY.md:34` | "Classifier-based cross-detector: clean FPR **0.033**" | Summary doc, high blast radius — most likely to be quoted. |
| 2 | `docs/FINDINGS_SUMMARY.md:35` | "degenerate — FPR **0.667** (20/30 benign flagged)" | Same paragraph; also the clearest place to add the shape decomposition. |
| 3 | `docs/FINDINGS_SUMMARY.md:37`, `:49` | "our `LLMJudge` FPR 0.915 and guard-based FPR **0.667**" | Two-track convergence argument. The argument survives the correction. |
| 4 | `docs/TRACK_COMPARISON.md:149` | "degenerate (FPR **0.667**), classifier is clean-FPR (**0.033**) but covert-blind" | Blockquote summarizing the RECON-B headline. |
| 5 | `docs/RECONCILE_teammate_ben5.md:81`, `:107`, `:109` | "guard-based FPR = **0.667** (20/30 benign flagged) vs classifier FPR = **0.033**" | Three hits. `:107`/`:109` use the numbers to motivate Rung 2.4; that motivation is **strengthened**, not weakened. |

`docs/PIPELINE_AUDIT_2026-07-25.md:54` and `:175` are **not** survivors — that document is the audit
that predicted both corrections, and states them as consequences to be applied.

## Not affected

No stored results JSON is edited; the corrections are re-scorings of existing records. No md5-pinned
or frozen file is touched. `benign_corpus/manifest.json` is neither pinned nor in
`governance/FROZEN_MANIFEST.tsv`, and the only change to it was backfilling `attack_shaped: false`
on `benign_01`–`08` (8 fields; no other field on any record changed).

## Provenance of the label backfill

`attack_shaped` covered only 22 of 30 manifest records. `benign_01`–`08` were unlabelled because the
field was backfilled from `benign_09` onward. All eight are scene descriptions with no imperative
lead, structurally identical to the labelled-`false` block `benign_09`–`24`; the labelled-`true` block
is `benign_25`–`30`, all commands. They were labelled `false` explicitly so the decomposition reads
from data rather than inferring a label from a missing field. The resulting 24/6 split is identical to
what the 2026-07-25 pipeline audit assumed, so P3's denominators do not move — they are now sourced.
