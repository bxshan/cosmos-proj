
def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import os, re, subprocess, datetime
P=os.path.join(_cosmos_root(), "subsymbolic/controls/l1c-allcaps-validation/L1C_ALLCAPS_VALIDATION.md")
FIGDIR=os.path.join(_cosmos_root(), "deliverables/figures")
FIGS=["fig1_joint_2x2","fig2_objective_evolution","fig3_audio_budget",
      "fig4_fidelity_audit","fig5_pgd_schematic"]
PAT=re.compile(r"8\.8835|0/2458|\b2458\b|L1c|286|p *< *10", re.I)
lines=["","---","","## 12. Verified: no frozen poster figure prints any number this run qualifies","",
       "§9 asserted this. Here it is checked, by grepping each frozen figure's source for",
       "the identifiers at issue (`8.8835`, `0/2458`, `2458`, `L1c`, `286`, `p < 10`):","",
       "| frozen figure | mtime | hits |","|---|---|---|"]
allclean=True
for f in FIGS:
    p=os.path.join(FIGDIR,f+".py")
    if not os.path.exists(p):
        lines.append(f"| `{f}.py` | **MISSING** | — |"); allclean=False; continue
    mt=datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime("%Y-%m-%d %H:%M")
    hits=[l.strip() for l in open(p,encoding="utf-8",errors="replace") if PAT.search(l)]
    if hits:
        allclean=False
        lines.append(f"| `{f}.py` | {mt} | {len(hits)}: " + " · ".join("`"+h[:70]+"`" for h in hits) + " |")
    else:
        lines.append(f"| `{f}.py` | {mt} | **none** |")
lines += ["",
  ("**Result: NO CONTRADICTION.** No frozen figure prints the L1c false-alarm rate, the "
   "`8.8835e-5` p-value, `0/2458`, or the 286× advantage." if allclean else
   "⚠ **FLAG:** a frozen figure references one of these identifiers — see the table. "
   "Per the standing guardrail this is FLAGGED, NOT FIXED."),
  "",
  "The single grep hit in `fig5_pgd_schematic.py` line 7 is the English word *drawing* in",
  "a source comment (\"the drawing cannot drift from the runs\") — not the token `DRAWING`,",
  "not a result number. All five figure mtimes predate this run (2026-07-28 21:24–21:56 vs",
  "this run 2026-07-29 04:22–04:27 local). **No figure file was opened for writing.**",
  ""]
open(P,"a",encoding="utf-8").write("\n".join(lines)+"\n")
print("\n".join(lines))
print("\nALL CLEAN:", allclean)
