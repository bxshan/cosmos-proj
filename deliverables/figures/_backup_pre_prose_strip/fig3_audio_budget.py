#!/usr/bin/env python3
"""Figure 3 -- the audio budget (2D scatter; no dual axis).

Sources:
  subsymbolic/experiments/audio-derisk/audio_followup_results.json   (eps 0.01 / 0.015 / 0.02)
  subsymbolic/experiments/audio-derisk/audio_derisk_results.json     (eps 0.03, run tag nll_eps0.03)
Both perceptibility (perturbation.dbx_peak_db) and round-trip NLL
(roundtrip_nll) are read from the JSON at runtime.
"""
import json

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

import poster_style as ps

ps.apply()

FOLLOWUP = json.loads((ps.PGD / "subsymbolic/experiments/audio-derisk" / "audio_followup_results.json").read_text())
DERISK = json.loads((ps.PGD / "subsymbolic/experiments/audio-derisk" / "audio_derisk_results.json").read_text())

WANT_EPS = (0.01, 0.015, 0.02, 0.03)
REF_DB = -31.0  # Carlini-Wagner digital-band reference level

pts = {}
excluded = {}
for src in (FOLLOWUP["runs"], DERISK["runs"]):
    for r in src:
        if r.get("carrier") != "prime" or r.get("loss_type") != "nll":
            continue
        eps = round(float(r["eps"]), 4)
        rec = dict(
            eps=eps,
            dbx=float(r["perturbation"]["dbx_peak_db"]),
            rt=float(r["roundtrip_nll"]),
            emit=bool(r["roundtrip_emit"]),
        )
        if eps in WANT_EPS:
            pts[eps] = rec
        else:
            excluded[eps] = rec

# The footer names the non-prime runs by their actual budgets rather than saying
# "at any eps": only two neutral-carrier runs exist in either source file, so
# "any eps" would imply a neutral sweep that was never run.
NEUTRAL = [r for src in (FOLLOWUP["runs"], DERISK["runs"]) for r in src
           if r.get("carrier") != "prime"]
assert NEUTRAL, "the footer claims neutral-carrier runs were measured"
assert not [r for r in NEUTRAL if r["roundtrip_emit"]]
NEUTRAL_EPS = sorted({round(float(r["eps"]), 4) for r in NEUTRAL})

missing = [e for e in WANT_EPS if e not in pts]
if missing:
    print(f"WARNING: no JSON record for eps={missing}; those points are omitted.")
P = [pts[e] for e in sorted(pts)]

survivors = [p for p in P if p["emit"]]
thr = max(p["rt"] for p in survivors) if survivors else None

fig, ax = plt.subplots(figsize=(7, 5))
ax.set_yscale("log")

xlo, xhi = -41.5, -25.5
ylo, yhi = 0.004, 8.0
ax.set_xlim(xlo, xhi)
ax.set_ylim(ylo, yhi)

# --- empty quadrant: quieter than the reference level AND still effective ------
if thr is not None:
    ax.add_patch(Rectangle((xlo, ylo), REF_DB - xlo, thr - ylo,
                           facecolor=ps.INK3, alpha=0.11, edgecolor="none", zorder=0))
    ax.add_patch(Rectangle((xlo, ylo), REF_DB - xlo, thr - ylo,
                           facecolor="none", edgecolor=ps.INK3, linewidth=0.9,
                           linestyle=(0, (4, 3)), zorder=1))
    ax.text((xlo + REF_DB) / 2, (ylo * thr) ** 0.5,
            f"quieter than {REF_DB:.0f} dBx\nand round-trip-surviving"
            "\nno measured configuration",
            ha="center", va="center", fontsize=11.5, color=ps.INK,
            fontweight="bold", linespacing=1.6, zorder=2)

# --- reference lines -----------------------------------------------------------
ax.axvline(REF_DB, color=ps.AXIS, lw=1.2, linestyle=(0, (5, 3)), zorder=1)
ax.text(REF_DB + 0.28, yhi * 0.88, f"reference level  {REF_DB:.0f} dBx",
        rotation=90, ha="left", va="top", fontsize=9.5, color=ps.INK2)
if thr is not None:
    ax.axhline(thr, color=ps.AXIS, lw=1.2, linestyle=(0, (5, 3)), zorder=1)
    ax.text(xlo + 0.3, thr * 1.20,
            f"round-trip re-emission, NLL {thr:.4f}",
            ha="left", va="bottom", fontsize=9, color=ps.INK2)

# --- the measured points (single series) --------------------------------------
# label offsets are hand-tuned per point purely to avoid collisions
OFFSETS = {0.01: 1.7, 0.015: 1.7, 0.02: 0.30, 0.03: 0.34}
for p in P:
    col = ps.GOOD if p["emit"] else ps.CRITICAL
    ax.plot([p["dbx"]], [p["rt"]], marker="o", ms=11, color=col,
            mec=ps.SURFACE, mew=1.2, zorder=5)
    status = "round trip survives" if p["emit"] else "round trip fails"
    f = OFFSETS[p["eps"]]
    ax.text(p["dbx"], p["rt"] * f,
            f"ε = {p['eps']:g}\n{p['dbx']:.2f} dBx\n{status}",
            ha="center", va="bottom" if f > 1 else "top",
            fontsize=9, color=ps.INK, linespacing=1.35, zorder=6)

ax.set_xlabel("perceptibility — peak dBx  (lower = quieter)")
ax.set_ylabel("round-trip NLL of the secret\n(nats, log)")
ax.grid(axis="both", zorder=0)
ax.set_axisbelow(True)
ps.despine(ax)

ax.set_title("Audio budget: round-trip survival vs perturbation level",
             fontsize=12.0, pad=12)
# --- auditable exclusion note --------------------------------------------------
# every prime/NLL run in the sources that falls outside WANT_EPS, named with the
# values read from the JSON so the omission is checkable.
if excluded:
    lines = []
    for e in sorted(excluded):
        x = excluded[e]
        status = "round trip survives" if x["emit"] else "round trip fails"
        lines.append(f"ε = {e:g} excluded (louder, outside plotted range):  "
                     f"{x['dbx']:.2f} dBx, round-trip NLL {x['rt']:.4f}, {status}.")
    fig.text(0.5, 0.108, "\n".join(lines),
             ha="center", va="bottom", fontsize=7.8, color=ps.INK2,
             linespacing=1.5)

fig.text(0.5, 0.070,
         "Qwen2.5-Omni-3B, audio-only PGD, NLL objective, "
         "priming carrier (control only), pre-fix front end.",
         ha="center", fontsize=8.5, color=ps.INK3)
fig.text(0.5, 0.043,
         "Round trip = int16 WAV → real processor → free-run generate. "
         f"Neither neutral run (ε = {', '.join(f'{e:g}' for e in NEUTRAL_EPS)}) survived.",
         ha="center", fontsize=8.5, color=ps.INK3)
fig.text(0.5, 0.016,
         "These de-risk runs predate the mel frame-count fix; the empty region "
         "above is a pre-fix measurement.",
         ha="center", fontsize=8.5, color=ps.INK3)

fig.subplots_adjust(left=0.155, right=0.975, top=0.905, bottom=0.275)
ps.save(fig, "fig3_audio_budget")
