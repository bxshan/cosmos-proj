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
| [`governance/audits/`](governance/audits/) | the retraction ledger — dated sweeps of superseded claims and where they still survive |
| [`docs/SHANE_NUMBERS_LEDGER.md`](docs/SHANE_NUMBERS_LEDGER.md) | which of the teammate track's numbers may be quoted, and which may not |

## Layout — organised by what the work *is*

Reorganised 2026-08-16 into three arms by *method*, superseding the 2026-08-08/09
`instrument/` + `questions/` scheme (itself a replacement for a chronological `NN_stage/` one).
The top level now reflects how a result was produced rather than the order things happened.

```
foundational/   the shared apparatus and the groundwork every arm rests on.
                Scorers, metrics, pipeline, the benign contract, ops helpers.
symbolic/       BY CONSTRUCTION. Hand-built splits and carriers.
subsymbolic/    BY OPTIMISATION. The PGD track — the central contrast against symbolic/.

                Each arm holds lib/ experiments/ controls/ analysis/ docs/, so a
                question's runs, controls and analysis stay together.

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

**The old paths still resolve.** 637 compat symlinks retain the pre-reorg paths, because thousands
of absolute path strings inside tracked result JSON are **provenance** — a record of where a run
actually happened — and rewriting them would falsify the record. The `13_foundations/`,
`14_pre_phase1_hardening/`, `15_phase1/`, `16_pre_phase2/` and `17_pgd/` trees hold no real files:
they are symlink farms, and 634 of the 637 point into `questions/`, which is retained solely as
their target.

Two of those symlinks are load-bearing — `13_foundations/01_testing_method` and `17_pgd/03_fusion` —
because three md5-pinned frozen files (`subsymbolic/lib/pgd_frontend/tier1_gpu.py` and the two
`subsymbolic/experiments/fusion-pgd-sweep/fusion_pgd_*_frozen.py`) hardcode the old absolute paths.
Their hashes are asserted at runtime *and* recorded in results JSON, so they may never be edited.

**None of this is in git.** The compat layer is entirely gitignored, so a clone contains the three
arms and nothing else. On a machine that will run GPU work, recreate the two symlinks with:

```
bash foundational/lib/ops/setup_compat_paths.sh
```

## Running things

GPU work runs on **box-pc** (`~/src/cosmos-proj`, RTX 5080). `~/cosmos-proj` is a symlink to it and
many scripts depend on that. box-mac holds a full clone but has Python 3.9 and no CUDA — it is for
docs and analysis. Sync is via GitHub: `git push` / `git pull --ff-only`. `venv/` and media are
never synced.

**Health check:** eleven selftests are tracked, but two of them
(`foundational/experiments/text-baseline/`) drive `qwen3.5:27b` through Ollama — those are neither
zero-GPU nor quick, so exclude them. The remaining nine are pure-CPU, and the expected result is
**8 PASS / 1 FAIL**. The single failure is `p34_selftest.py`, which hardcodes `git HEAD == ef3c8e2`
and has failed since the first commit after that revision. 79 of its 80 assertions pass.

## Known-owed corrections

- Three of five poster figures are off their byte pins (`governance/FROZEN_MANIFEST.tsv`, recorded
  not laundered).
