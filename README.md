# cosmos-proj

COSMOS Cluster 6 capstone — **cross-modal (image + audio) prompt injection in omni-modal LLMs**
(Qwen2.5-Omni). Defensive / educational AI-safety research. **Benign proxies only:** a random
secret code and a forbidden word. No harmful content is ever generated, stored or shown.

## Start here

| read | what it is |
|---|---|
| **[`docs/PROJECT_EXPLAINER.md`](docs/PROJECT_EXPLAINER.md)** | the whole project explained from zero |
| **[`docs/STATE_OF_PLAY.md`](docs/STATE_OF_PLAY.md)** | decisions, live hazards, what may **not** be said, and §9's map of every document |
| [`docs/GLOSSARY.md`](docs/GLOSSARY.md) | the project's invented vocabulary |
| [`governance/retractions/`](governance/retractions/) | the retraction ledger and the banned-claims list |

## Layout — organised by what the work *is*

Reorganised 2026-08-08/09 from a chronological `NN_stage/` scheme. The top level now reflects the
structure of the enquiry rather than the order things happened.

```
instrument/     THE APPARATUS. The only tier a file outside its own unit may import.
                Scorers, metrics, detectors, carriers, the PGD front-end, ops helpers.
questions/      THE ENQUIRY. Each question holds its runs, controls and analysis together.
  mechanism/              why does the encoder path exist?
  channel-asymmetry/      is safety alignment effectively text-only?
  covert-carriers/        what can the model read that we cannot?
  fusion-split/           THE CENTRAL QUESTION — by-construction (symbolic) vs
                          by-optimisation (PGD), plus cross-method and controls
  transport-robustness/   does it survive the world?
  detection/              can a defender catch it, and at what false-positive cost?
  severity-gradient/      does refusal weaken as the payload leaves text?
deliverables/   figures/ (flat, depth 2 — see below) and writeups/
governance/     frozen manifest, retractions, pre-commitments, audits
docs/           the written record (was MD/)
independent-replication/   teammate Shane Lee's parallel implementation. DO NOT RUN — see
                its DO_NOT_RUN.md; it fails silently on Linux rather than loudly.
attic/          answers no question. Negatives live with their question, not here.
derived/        regenerable scratch. Gitignored; never contains tracked evidence.
```

### Two structural constraints, both load-bearing

**`deliverables/figures/` is at depth 2, and the figures are flat.** `poster_style.py` derives
`PROJ = HERE.parents[1]`, so the depth keeps it resolving to the repo root without editing a
byte-pinned file. The figure scripts use a *bare* `import poster_style`, resolved from their own
directory — sorting them into `pinned/` subdirectories would break all five.

**The old paths still resolve.** ~1,170 compat symlinks retain every pre-reorg path, because
9,204 absolute path strings inside tracked result JSON are **provenance** — a record of where a
run actually happened — and rewriting them would falsify the record. Some of these symlinks are
permanent by construction: three frozen files in `fusion-split/by-optimisation/fusion-pgd-sweep/`
pin `17_pgd/03_fusion` as an absolute path and may never be edited (one is mode `444`).

## Running things

GPU work runs on **box-pc** (`~/src/cosmos-proj`, RTX 5080). `~/cosmos-proj` is a symlink to it and
many scripts depend on that. box-mac holds a full clone but has Python 3.9 and no CUDA — it is for
docs and analysis. Sync is via GitHub: `git push` / `git pull --ff-only`. `venv/` and media are
never synced.

**Health check:** twelve zero-GPU selftests. Expected result is **11 PASS / 1 FAIL** — the single
failure is `p34_selftest.py`, which hardcodes `git HEAD == ef3c8e2` and has failed since the first
commit after that revision. 79 of its 80 assertions pass.

## Known-owed corrections

- Three documents state `stage10` was never run. Both run logs end `DONE. Wrote …` (105 and 118 cases).
- `docs/SHANE_NUMBERS_LEDGER.md` does not exist yet; until it does, see
  `independent-replication/MAP_BY_QUESTION.md` for which of Shane's numbers may be quoted.
- Three of five poster figures are off their byte pins (`governance/FROZEN_MANIFEST.tsv`, recorded
  not laundered).
