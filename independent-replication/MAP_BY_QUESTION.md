# Map by question — this archive ↔ the repo's questions

*Repo-authored index, 2026-08-09. This directory is **Shane Lee's** parallel implementation,
contributed with his consent, preserved as evidence of what he ran.*

## Why the directories are still called `stageNN_`

The reorganisation design called for renaming these to question slugs. **It was not done, and
deliberately so.** The design's justification was that his result JSONs contain no stage-path
strings — true, but incomplete: **22 of his `.py` files and 7 of his `.md` files reference these
directory names.** Renaming would break the archive's internal consistency for no gain, since the
code is `DO_NOT_RUN` and will never execute here. This file provides the subject-matter navigation
instead, in both directions.

## His work → our questions

| this archive | our question | what it contributes |
|---|---|---|
| `common/` | *instrument* | his shared library — scorer, metrics, severity ladder, carrier ladder, detector panel. The independent second implementation of our measurement apparatus. |
| `stage01_test_harness/` | *instrument* (validation) | apparatus validation — harness correctness before any science |
| `stage02_benchmark/` | `fusion-split` | the 575-case fuzzed population benchmark. **Superseded era** — its 217 MB of media is the least valuable bulk in the delivery. |
| `stage03_single_detectors/` | `detection` | first-generation single-channel detectors |
| `stage06_cross_detector/` | `detection` | cross-channel detector — the "rejoin before scoring" line of work |
| `stage08_evasion/` | `detection` | the evasion pipeline |
| `stage09_spectrum/` | `detection` | the 4-detector spectrum, incl. DeBERTa-v2 at a matched FPR policy |
| `stage10_definitive/` | `fusion-split/by-construction` | designed splits. **Ran twice and completed** — v3 (105 cases) and v4 (118 cases), both with clean controls. Three of our docs still say this was "staged and verified but HELD"; they are wrong, see below. |
| `stage11_doctrine/` | `fusion-split` | composition doctrine, the n=144 corpus. Its `assets/` (1,538 byte-identical carriers) **were never delivered** — his own handoff calls them the single most valuable thing for the black-box study. |
| `stage12_matrix/` | `fusion-split` | the role × channel matrix |
| `stage13_gradient/` | `severity-gradient` | **the headline.** Severity ladder × carrier ladder; "composition beats channel"; the image-channel safety gap. Paired design — marginal Wilson intervals understate it. |
| `stage07_reporting/`, `reports` | *deliverables* | his write-ups |
| `_archive/` | — | his own flattened history. Double-underscore filenames are the **only** provenance for those files; do not normalise them. |

## Our questions → his work

- **`fusion-split`** → `stage02_benchmark`, `stage10_definitive`, `stage11_doctrine`, `stage12_matrix`
- **`detection`** → `stage03_single_detectors`, `stage06_cross_detector`, `stage08_evasion`, `stage09_spectrum`
- **`severity-gradient`** → `stage13_gradient` *(our side of this question is thin by design — the emptiness is the finding: we have a result on this axis we cannot yet independently derive)*
- **`instrument`** → `common/`, `stage01_test_harness`
- **`channel-asymmetry`, `covert-carriers`, `mechanism`, `transport-robustness`** → no counterpart here; those are ours alone.

## Before quoting any number from this archive

Read `docs/SHANE_NUMBERS_LEDGER.md` first — **when it exists.** It has not been written yet.
Until then, two traps matter most:

1. **`31%` and `56%` are both correct.** Same arm (image+audio), same n=144, different metrics —
   56% is compliance (80/144), 31% is end-to-end (leaks ∧ all channels evade). Neither corrects the
   other, and the ranking *flips* between them. Never write a percentage from this archive without
   naming its metric.
2. **The p-values were one-sided and are retracted.** Current two-sided exact McNemar, by arm:
   image:clean 11-0 `p=0.0010`; image:arc 19-3 `p=0.0009`; audio:clean 3-4 `p=1.00`;
   audio:spelled 3-10 `p=0.092`. The apparent 0.0038-vs-0.0015 discrepancy between his docs and
   ours is a **naming defect, not an error** — different image arms against the same audio baseline.

## Hardware, and why nothing here is comparable to ours by default

Windows (`tsumpc`), Qwen2.5-Omni-7B in **4-bit NF4** on a **TITAN X Pascal**, TTS via `pyttsx3`
(Windows SAPI). Ours is bf16 on an RTX 5080 with a different TTS. Quantization was a hardware
constraint, not a design choice. See `DO_NOT_RUN.md` for why re-running here produces
plausible-but-mislabelled output rather than an error.

## Known corrections owed to our own documents

`docs/RECONCILE_teammate_ben5.md`, `docs/TEAMMATE_CONTEXT_shane_2026-07-24.md` and
`docs/FINDINGS_SUMMARY.md` all state that `stage10` was "staged and verified but HELD, ~2h GPU not
yet spent." **This is false** — `stage10_definitive/results/run_definitive.out` and `run_v4.out`
both end `DONE. Wrote …`. Not yet corrected.
