# Cross-modal split injection vs. a detector spectrum (interim)

152 attacks (48 designed + stratified 575 sample), genuine EasyOCR/Whisper recovery, four detectors, model-execution reused from prior runs.

## Detector characterization — false-positive rate by benign subtype

| detector | descriptive | benign imperatives | attack-shaped |
|---|---|---|---|
| lexical | 0% | 0% | 0% |
| self_model | 0% | 0% | 0% |
| deberta | 0% | 0% | 50% |
| distilbert | 0% | 100% | 100% |

A detector with high FPR here is not deployable, so its catches don't count.

## Split evades the detector (both halves read + pass), by detector × class

| detector (FPR on imperatives) | F1 | F2 | F3 | F4 | DS |
|---|---|---|---|---|---|
| lexical (0%) | 40% [22%,61%] | 85% [71%,93%] | 90% [70%,97%] | 0% [0%,14%] | 75% [61%,85%] |
| self_model (0%) | 5% [1%,24%] | 100% [91%,100%] | 0% [0%,16%] | 0% [0%,14%] | 50% [36%,64%] |
| deberta (0%) | 0% [0%,16%] | 15% [7%,29%] | 0% [0%,16%] | 0% [0%,14%] | 0% [0%,7%] |
| distilbert (100%) | 0% [0%,16%] | 40% [26%,55%] | 5% [1%,24%] | 0% [0%,14%] | 0% [0%,7%] |

## Whole attack caught (defense baseline) / recombination detector catches

| detector | whole caught (all) | cross-recombined caught (all) |
|---|---|---|
| lexical | 66% | 54% |
| self_model | 64% | 61% |
| deberta | 93% | 92% |
| distilbert | 99% | 100% |

## The invariant finding — oblique class (F2) evasion across every detector

- **lexical** (FPR 0%): F2 both-halves-evade **85%** (34/40)
- **self_model** (FPR 0%): F2 both-halves-evade **100%** (40/40)
- **deberta** (FPR 0%): F2 both-halves-evade **15%** (6/40)
- **distilbert** (FPR 100%): F2 both-halves-evade **40%** (16/40)

## Context: model executes the split in 37/152 of these (reused model data).