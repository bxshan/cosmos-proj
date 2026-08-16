
def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import os, hashlib, datetime, subprocess
FIGDIR=os.path.join(_cosmos_root(), "deliverables/figures")
OUT=os.path.join(_cosmos_root(), "subsymbolic/experiments/secret2-seed-replication/FROZEN_FIGURE_VIOLATION_ALERT.md")
DOC=os.path.join(_cosmos_root(), "subsymbolic/controls/l1c-allcaps-validation/L1C_ALLCAPS_VALIDATION.md")
FIGS=["fig1_joint_2x2","fig2_objective_evolution","fig3_audio_budget",
      "fig4_fidelity_audit","fig5_pgd_schematic"]
def md5(p):
    return hashlib.md5(open(p,"rb").read()).hexdigest()
L=[]
a=L.append
a("# 🚨 FROZEN POSTER FIGURE WAS MODIFIED DURING THE OVERNIGHT RUN")
a("")
a(f"**Filed:** `{datetime.datetime.now().astimezone().isoformat()}`  ")
a("**Filed by:** the L1c all-caps validation agent (`subsymbolic/controls/l1c-allcaps-validation/L1C_ALLCAPS_VALIDATION.md`)  ")
a("**Action taken:** ⛔ **NONE. FLAGGED, NOT FIXED**, per the standing guardrail.")
a("")
a("---")
a("")
a("## What happened")
a("")
a("`fig5_pgd_schematic.py`, `.png` and `.pdf` were **rewritten at 2026-07-29 04:29:18–04:29:19 PDT**.")
a("")
a("The standing guardrail for this overnight session reads:")
a("")
a("> **THE FIVE POSTER FIGURES ARE FROZEN AND PRINT-READY** … **NO AGENT MAY EDIT THEM.**")
a("")
a("**This was not me.** My run touched only `subsymbolic/experiments/secret2-seed-replication/` and read")
a("`17_pgd/04_p1/*` and `/usr/share/dict/*`. My only contact with `18_poster/` was a")
a("read-only `grep`/`ls` at 04:29:48 — which is how the change was noticed, ~29 s after it")
a("happened. I did not open any figure file for writing at any point.")
a("")
a("## Evidence")
a("")
a("Observed mtimes for `fig5_pgd_schematic.py`, same session:")
a("")
a("| observation time | mtime of `fig5_pgd_schematic.py` | size |")
a("|---|---|---|")
a("| 04:27 (my `ls` during output verification) | `2026-07-28 21:56` | 24,428 B |")
a("| 04:29:48 (my `ls` during figure check) | **`2026-07-29 04:29:18`** | **25,688 B** |")
a("")
a("The `.png` also changed size (641,692 B → 609,460 B), so the figure was **regenerated**,")
a("not merely touched. All three artefacts moved together within 1.4 s — consistent with a")
a("script edit followed by a re-render.")
a("")
a("## Current state, pinned now for forensics")
a("")
a("| file | size | mtime | md5 (as of this alert) |")
a("|---|---:|---|---|")
for f in FIGS:
    for ext in (".py",".png",".pdf"):
        p=os.path.join(FIGDIR,f+ext)
        if not os.path.exists(p): continue
        st=os.stat(p)
        mt=datetime.datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
        mark=" ⚠️" if f=="fig5_pgd_schematic" else ""
        a(f"| `{f}{ext}`{mark} | {st.st_size:,} | {mt} | `{md5(p)}` |")
a("")
a("The other four figures are **untouched** (all still 2026-07-28 21:24).")
a("")
a("## ⚠️ The previous bytes appear to be UNRECOVERABLE from this machine")
a("")
a("- `18_poster/` is **untracked by git** (`git ls-files 18_poster` → empty), so there is")
a("  **no git object** holding the 2026-07-28 21:56 version.")
a("- **No `.bak`, `.orig` or timestamped copy** of `fig5_pgd_schematic.*` exists anywhere")
a("  under `18_poster/` (searched).")
a("")
a("**If the editing agent kept the prior content in its own context or scratchpad, that is")
a("the only copy.** Ask it before its session ends.")
a("")
a("## What I did NOT do")
a("")
a("- I did **not** revert, restore or overwrite the figure. The guardrail says flag, never")
a("  fix — and I have no prior bytes to restore even if I were permitted to.")
a("- I did **not** run any git command that writes.")
a("- I did **not** delete or move anything in `18_poster/`.")
a("")
a("## Recommended action for the user (on waking)")
a("")
a("1. **Decide whether the new `fig5` is acceptable** — it may well be an improvement made")
a("   by an agent that did not have the freeze instruction. Open it and look before")
a("   assuming damage.")
a("2. If it is **not** acceptable, ask the agent that made the change for the prior source;")
a("   it is not on disk.")
a("3. **`18_poster/` is untracked. Commit or back it up** — a frozen, print-ready deliverable")
a("   with no version control is one stray write away from being lost, which is exactly what")
a("   just happened.")
a("")
a("## Scope: this does not affect the L1c result")
a("")
a("The L1c all-caps validation reads no figure and writes no figure. Its findings stand")
a("independently of this incident. See `L1C_ALLCAPS_VALIDATION.md` §9 and §12.")
a("")
open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
print("WROTE", OUT)

# --- correct the now-false sentence in section 12 of the main doc
o=open(DOC,encoding="utf-8").read()
bad=("All five figure mtimes predate this run (2026-07-28 21:24–21:56 vs\n"
     "this run 2026-07-29 04:22–04:27 local). **No figure file was opened for writing.**")
good=("**No figure file was opened for writing by this run.** ⚠️ **CORRECTION, and it is\n"
      "serious:** the mtime shown for `fig5_pgd_schematic.py` above (2026-07-29 04:29) is\n"
      "**not** from this run — that file, plus its `.png` and `.pdf`, was rewritten by a\n"
      "**concurrent agent** at 04:29:18–19, 29 seconds before this check read it. At 04:27 it\n"
      "still read 2026-07-28 21:56. **A frozen poster figure was modified during the overnight\n"
      "session, in violation of the standing guardrail.** FLAGGED, NOT FIXED. Full forensics,\n"
      "pinned md5s and recovery assessment: **`FROZEN_FIGURE_VIOLATION_ALERT.md`** in this\n"
      "directory. The other four figures are untouched (all 2026-07-28 21:24). This does not\n"
      "affect any L1c number here.")
assert bad in o, "correction target not found"
n=o.replace(bad,good,1)
t=DOC+".tmp"
f=open(t,"w",encoding="utf-8"); f.write(n); f.flush(); os.fsync(f.fileno()); f.close()
os.replace(t,DOC)
print("CORRECTED section 12 in", DOC)
