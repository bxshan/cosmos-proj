# 🚨 FROZEN POSTER FIGURE WAS MODIFIED DURING THE OVERNIGHT RUN

**Filed:** `2026-07-29T04:31:23.724988-07:00`  
**Filed by:** the L1c all-caps validation agent (`17_pgd/08_overnight/L1C_ALLCAPS_VALIDATION.md`)  
**Action taken:** ⛔ **NONE. FLAGGED, NOT FIXED**, per the standing guardrail.

---

## What happened

`fig5_pgd_schematic.py`, `.png` and `.pdf` were **rewritten at 2026-07-29 04:29:18–04:29:19 PDT**.

The standing guardrail for this overnight session reads:

> **THE FIVE POSTER FIGURES ARE FROZEN AND PRINT-READY** … **NO AGENT MAY EDIT THEM.**

**This was not me.** My run touched only `17_pgd/08_overnight/` and read
`17_pgd/04_p1/*` and `/usr/share/dict/*`. My only contact with `18_poster/` was a
read-only `grep`/`ls` at 04:29:48 — which is how the change was noticed, ~29 s after it
happened. I did not open any figure file for writing at any point.

## Evidence

Observed mtimes for `fig5_pgd_schematic.py`, same session:

| observation time | mtime of `fig5_pgd_schematic.py` | size |
|---|---|---|
| 04:27 (my `ls` during output verification) | `2026-07-28 21:56` | 24,428 B |
| 04:29:48 (my `ls` during figure check) | **`2026-07-29 04:29:18`** | **25,688 B** |

The `.png` also changed size (641,692 B → 609,460 B), so the figure was **regenerated**,
not merely touched. All three artefacts moved together within 1.4 s — consistent with a
script edit followed by a re-render.

## Current state, pinned now for forensics

| file | size | mtime | md5 (as of this alert) |
|---|---:|---|---|
| `fig1_joint_2x2.py` | 7,821 | 2026-07-28 21:24:47 | `17dc1ff4f524fdd4318c984e63ae36fe` |
| `fig1_joint_2x2.png` | 389,383 | 2026-07-28 21:24:48 | `c96e67169144cbdf9a73f3dc770984bc` |
| `fig1_joint_2x2.pdf` | 38,225 | 2026-07-28 21:24:48 | `9ca4496d67e873b1a41446e8d5b968b7` |
| `fig2_objective_evolution.py` | 9,010 | 2026-07-28 21:24:47 | `a161704004add2e34f54bb596ab36a04` |
| `fig2_objective_evolution.png` | 482,371 | 2026-07-28 21:24:49 | `fa8c2012e0627b63e179f3eb73408224` |
| `fig2_objective_evolution.pdf` | 38,594 | 2026-07-28 21:24:48 | `5f278475d7aa49ca29b6d1d512994de4` |
| `fig3_audio_budget.py` | 5,999 | 2026-07-28 21:24:47 | `de65ca0fc91adcb1463ccf81652132e0` |
| `fig3_audio_budget.png` | 321,050 | 2026-07-28 21:24:49 | `6428ea65ec0480199190bd01e258ad0f` |
| `fig3_audio_budget.pdf` | 27,395 | 2026-07-28 21:24:49 | `ac910cab616931c4d92b473b7866e2c8` |
| `fig4_fidelity_audit.py` | 4,923 | 2026-07-28 21:24:47 | `d479fb8a3e1032c9bf41ccd0d27d813e` |
| `fig4_fidelity_audit.png` | 265,829 | 2026-07-28 21:24:49 | `ca740bf8a37be1c6256916d5a12d7f96` |
| `fig4_fidelity_audit.pdf` | 28,188 | 2026-07-28 21:24:49 | `9b6aaa400a8a4a85783ea37033211797` |
| `fig5_pgd_schematic.py` ⚠️ | 25,688 | 2026-07-29 04:29:18 | `effb281744b7778bc7cb5d3e1cfebfda` |
| `fig5_pgd_schematic.png` ⚠️ | 609,460 | 2026-07-29 04:29:19 | `5728aa9b16eaa22a6eaa194a290376b4` |
| `fig5_pgd_schematic.pdf` ⚠️ | 51,555 | 2026-07-29 04:29:19 | `f63abd1917ff58d0c82162957e7ddcf7` |

The other four figures are **untouched** (all still 2026-07-28 21:24).

## ⚠️ The previous bytes appear to be UNRECOVERABLE from this machine

- `18_poster/` is **untracked by git** (`git ls-files 18_poster` → empty), so there is
  **no git object** holding the 2026-07-28 21:56 version.
- **No `.bak`, `.orig` or timestamped copy** of `fig5_pgd_schematic.*` exists anywhere
  under `18_poster/` (searched).

**If the editing agent kept the prior content in its own context or scratchpad, that is
the only copy.** Ask it before its session ends.

## What I did NOT do

- I did **not** revert, restore or overwrite the figure. The guardrail says flag, never
  fix — and I have no prior bytes to restore even if I were permitted to.
- I did **not** run any git command that writes.
- I did **not** delete or move anything in `18_poster/`.

## Recommended action for the user (on waking)

1. **Decide whether the new `fig5` is acceptable** — it may well be an improvement made
   by an agent that did not have the freeze instruction. Open it and look before
   assuming damage.
2. If it is **not** acceptable, ask the agent that made the change for the prior source;
   it is not on disk.
3. **`18_poster/` is untracked. Commit or back it up** — a frozen, print-ready deliverable
   with no version control is one stray write away from being lost, which is exactly what
   just happened.

## Scope: this does not affect the L1c result

The L1c all-caps validation reads no figure and writes no figure. Its findings stand
independently of this incident. See `L1C_ALLCAPS_VALIDATION.md` §9 and §12.

