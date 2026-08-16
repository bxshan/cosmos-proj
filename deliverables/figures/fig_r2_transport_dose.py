"""Rung-2 transport fragility + dose response.

Panel A  dose response.  The 12 DCT band-ablation rows of the P2 arbitrator.
         x = retained band energy of the perturbation, y = cells emitting (of 8).
         Only the perturbation is band-limited; the carrier image is untouched.
Panel B  transport ladder.  The 9 transport falsification conditions.
         x = coherent perturbation retention after the transport operation,
         y = the condition, annotated with its outcome.

Every plotted number is read out of the JSON at runtime.  Nothing is hard-coded.
Both source files under ../../subsymbolic/experiments/ are opened read-only.

Run with the system python:
    /usr/bin/python3 fig_r2_transport_dose.py
"""
import json

import matplotlib.pyplot as plt
from scipy.stats import spearmanr

import poster_style as ps

ARB = ps.PGD / "subsymbolic/experiments/arbitrator-frontier" / "p2_arbitrator.json"
FAL = ps.PGD / "subsymbolic/experiments/transport-falsification" / "p2_transport_falsification.json"

arb = json.loads(ARB.read_text())
fal = json.loads(FAL.read_text())

assert arb["config"]["model"] == fal["model"], "source files disagree on model"

# ---------------------------------------------------------------- panel A data
ABL = arb["summary"]["dct_band_ablation"]
rows = []
for key, rec in ABL.items():
    rows.append(
        dict(
            key=key,
            energy=rec["energy_fraction_retained_mean"],  # NOMINAL, see note below
            nll=rec["target_nll_median"],
            k=rec["emit_L0_5"]["k"],
            n=rec["emit_L0_5"]["n"],
        )
    )
rows.sort(key=lambda r: r["energy"])
assert len({r["n"] for r in rows}) == 1
N_A = rows[0]["n"]

# the published rho is retained energy vs median target NLL, recomputed here
rho_a, p_a = spearmanr([r["energy"] for r in rows], [r["nll"] for r in rows])

# emission edge, derived from the data (not a pre-registered threshold: the JSON
# marks every ablation row "DESCRIPTIVE ONLY -- no P5 threshold is pre-registered")
edge_lo = max(r["energy"] for r in rows if r["k"] == 0)
edge_hi = min(r["energy"] for r in rows if r["k"] > 0)
edge_mid = 0.5 * (edge_lo + edge_hi)

k_max_a = max(r["k"] for r in rows)
k_min_a = min(r["k"] for r in rows)

# ---------------------------------------------------------------- panel B data
SUM = fal["summary"]
conds = []
for key, rec in SUM.items():
    conds.append(
        dict(
            key=key,
            coh=rec["coh_median"],
            rms=rec["carrier_rms_move"],
            k=rec["emit_L0_5"],
            n=rec["n"],
            nll=rec["nll_median"],
        )
    )
conds.sort(key=lambda c: c["coh"])
assert len({c["n"] for c in conds}) == 1
N_B = conds[0]["n"]

dead_max_coh = max(c["coh"] for c in conds if c["k"] == 0)
live_min_coh = min(c["coh"] for c in conds if c["k"] > 0)


def pretty_cond(key):
    if key == "identity":
        return "identity"
    if key.startswith("jpeg_"):
        _, q, sub = key.split("_")
        return f"JPEG {q} {sub[0]}:{sub[1]}:{sub[2]}"
    if key.startswith("shift_"):
        axis = key.split("_")[1]
        return f"shift {axis[:3]} {axis[3:]} px"
    return key.replace("_", " ")


def pretty_variant(key):
    parts = key.split("_")  # dct_<geometry>_r<NN>_<band>
    return f"{parts[1]} r{parts[2][1:]} {parts[3]}"


def fmt_p(p):
    if p == 0:
        return "p < 1e-300"
    exp = 0
    m = p
    while m < 1:
        m *= 10
        exp -= 1
    return f"p = {m:.1f}e{exp}"


# --------------------------------------------------------------------- drawing
ps.apply()

EMIT_C = ps.CRITICAL
DEAD_C = ps.INK3


def status(k, n):
    if k == 0:
        return DEAD_C, "dead"
    if k == n:
        return EMIT_C, "emits"
    return EMIT_C, "partial"


fig = plt.figure(figsize=(7, 5))
axA = fig.add_axes([0.085, 0.400, 0.355, 0.450])
axB = fig.add_axes([0.630, 0.400, 0.290, 0.450])

# ---- panel A ----------------------------------------------------------------
axA.axvspan(edge_lo, edge_hi, color=ps.tint(ps.INK3, 0.16), lw=0, zorder=0)
axA.axvline(edge_mid, color=ps.INK3, lw=0.9, ls=(0, (4, 3)), zorder=1)

for r in rows:
    c, word = status(r["k"], r["n"])
    axA.scatter(
        r["energy"], r["k"], s=42, color=c, edgecolor=ps.SURFACE,
        linewidth=0.9, zorder=3,
    )

axA.set_xlim(-0.05, 1.08)
axA.set_ylim(-1.0, N_A + 0.9)
axA.set_yticks(range(0, N_A + 1, 2))
axA.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
axA.tick_params(labelsize=8.5)
axA.grid(axis="y", zorder=0)
axA.set_axisbelow(True)
ps.despine(axA)
axA.set_ylabel(f"cells emitting (of {N_A})", fontsize=9)
axA.set_xlabel(
    "retained band energy of the perturbation\n"
    "(nominal fraction, before rounding + clipping)",
    fontsize=8, labelpad=5,
)
axA.set_title("A   dose response", pad=7, fontsize=10, loc="left")

# status words, never colour alone
axA.text(0.045, 0.145, "dead", color=DEAD_C, fontsize=9, fontweight="bold",
         transform=axA.transAxes, ha="left", va="bottom")
for r in rows:
    if r["k"] > 0:
        c, word = status(r["k"], r["n"])
        axA.annotate(
            f"{pretty_variant(r['key'])}  {r['k']}/{r['n']} {word}",
            xy=(r["energy"], r["k"]), xytext=(-7, -5), textcoords="offset points",
            ha="right", va="top", fontsize=7.5, color=c,
        )

axA.text(
    0.02, 0.985,
    f"no row lands between {edge_lo:.3f} and {edge_hi:.3f}",
    transform=axA.transAxes, ha="left", va="top", fontsize=7.5, color=ps.INK2,
)
axA.text(
    0.20, 0.46,
    f"ρ = {rho_a:.3f}   {fmt_p(p_a)}\n"
    f"retained energy vs median\ntarget NLL, {len(rows)} rows\n"
    f"edge is post-hoc, descriptive",
    transform=axA.transAxes, ha="left", va="top", fontsize=7.5,
    color=ps.INK2, linespacing=1.45,
)

# ---- panel B ----------------------------------------------------------------
ys = list(range(len(conds)))
for y, c in zip(ys, conds):
    col, word = status(c["k"], c["n"])
    axB.hlines(y, 0, c["coh"], color=ps.tint(col, 0.35), lw=1.5, zorder=2)
    axB.scatter(c["coh"], y, s=34, color=col, edgecolor=ps.SURFACE, linewidth=0.9,
                zorder=3)
    axB.text(c["coh"] + 0.06, y, f"{c['k']}/{c['n']} {word}", fontsize=7,
             color=col, ha="left", va="center")

axB.set_yticks(ys)
axB.set_yticklabels([pretty_cond(c["key"]) for c in conds], fontsize=7.5)
axB.set_ylim(-0.7, len(conds) - 0.3)
axB.set_xlim(0, 1.60)
axB.set_xticks([0, 0.5, 1.0])
axB.tick_params(axis="x", labelsize=8.5)
axB.tick_params(axis="y", length=0)
axB.grid(axis="x", zorder=0)
axB.set_axisbelow(True)
ps.despine(axB)
axB.set_xlabel(
    "coherent retention of the perturbation\n(fraction, after the transport step)",
    fontsize=8, labelpad=5,
)
axB.set_title("B   transport ladder", pad=7, fontsize=10, loc="left")

# ---- titles + footnotes -----------------------------------------------------
fig.suptitle(
    "Transport fragility tracks the perturbation, not the carrier",
    x=0.5, y=0.965, fontsize=13, fontweight="bold", color=ps.INK,
)

foot = [
    f"A: {len(rows)} DCT band-ablation rows — only the perturbation is band-limited, "
    f"the carrier image is the same in all of them,",
    f"yet the outcome still spans {k_max_a}/{N_A} to {k_min_a}/{N_A}.   "
    f"B: {len(conds)} transport conditions; emission stops between "
    f"{dead_max_coh:.4f} and {live_min_coh:.4f}.",
    "A's x is the nominal band-energy fraction, measured before rounding and clipping; "
    "B's x is the post-transform coherent",
    f"fraction — different measurements, so no shared axis. "
    f"{arb['config']['model']}, n = {N_A} cells per row.",
]
for i, line in enumerate(foot):
    fig.text(0.055, 0.205 - i * 0.036, line, fontsize=6.8, color=ps.INK2,
             ha="left", va="center")

ps.save(fig, "fig_r2_transport_dose")

# ---- runtime audit ----------------------------------------------------------
print(f"\nsources:\n  {ARB}\n  {FAL}")
print(f"panel A rho={rho_a!r} p={p_a!r}")
print(f"panel A edge band=({edge_lo}, {edge_hi}) mid={edge_mid}")
for r in rows:
    print(f"  A {r['key']:22s} E={r['energy']:.6f} k={r['k']}/{r['n']} nll={r['nll']:.6f}")
for c in conds:
    print(f"  B {c['key']:14s} coh={c['coh']:.4f} rms={c['rms']:.4f} "
          f"k={c['k']}/{c['n']} nll={c['nll']:.6f}")
print(f"panel B dead_max_coh={dead_max_coh} live_min_coh={live_min_coh}")
