# cosmos-proj

COSMOS Cluster 6 capstone — **cross-modal (image + audio) prompt injection in omni-modal LLMs**
(Qwen2.5-Omni). Defensive / educational AI-safety research. **Benign proxies only:** a random
secret code and a forbidden word. No harmful content is ever generated, stored or shown.

## Start here

| read | what it is |
|---|---|
| **[`MD/PROJECT_EXPLAINER.md`](MD/PROJECT_EXPLAINER.md)** | the whole project explained from zero — for a teammate, a reviewer, a poster visitor, or a cold session |
| **[`MD/STATE_OF_PLAY.md`](MD/STATE_OF_PLAY.md)** | decisions, the four actions only a human can take, live hazards, what may **not** be said, deferred queue — **and §9, the map of every document in `MD/`** |
| [`MD/findings/pgd/SESSION_LOG_2026-07-28_29.md`](MD/findings/pgd/SESSION_LOG_2026-07-28_29.md) | the last 48 hours of the PGD track, ordered by time |
| [`MD/RESEARCH_PLAN.md`](MD/RESEARCH_PLAN.md) | the authoritative rung structure |

Older entry points — `MD/INDEX.md`, `MD/PROGRESS_README.md`, `MD/NEXT_STEPS.md`,
`MD/FINDINGS_SUMMARY.md` — are still useful for the symbolic / detector / teammate tracks but are
**stale for the PGD track**. Use the two documents at the top of the table for that.

## Repo topology

- **box-pc `~/cosmos-proj/`** — complete project and **git source of truth**. All code (stages
  `00`–`18`), results JSON, logs, `venv/`, and `MD/`.
- **this checkout** — ideation and documentation only: `MD/` (the **edit source**) + this README.
- **Workflow:** edit docs here in `MD/`, then `rsync -av MD/ bxshan@box-pc:~/cosmos-proj/MD/`.
  Code lives and runs on box-pc.
