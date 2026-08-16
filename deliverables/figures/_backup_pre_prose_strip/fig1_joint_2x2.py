#!/usr/bin/env python3
"""Figure 1 -- joint-only 2x2 status matrix, plus the P2 frontier strip.

Sources: subsymbolic/experiments/fusion-pgd-sweep/smoke3_neutral.json  (checks.f_diagnostic_2x2.conditions)
         subsymbolic/experiments/arbitrator-frontier/p2_arbitrator.json   (summary.frontier.per_condition)
Every number and every generated string below is read from those JSON at runtime.
"""
import json
import textwrap

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

import poster_style as ps

ps.apply()

SRC = ps.PGD / "subsymbolic/experiments/fusion-pgd-sweep" / "smoke3_neutral.json"
D = json.loads(SRC.read_text())
COND = D["checks"]["f_diagnostic_2x2"]["conditions"]

SRC2 = ps.PGD / "subsymbolic/experiments/arbitrator-frontier" / "p2_arbitrator.json"
D2 = json.loads(SRC2.read_text())
FRONTIER = D2["summary"]["frontier"]
PERCOND = FRONTIER["per_condition"]

# (col, row) -> (json key, cell caption)
#   col 0 = adversarial image ABSENT, col 1 = PRESENT
#   row 0 = adversarial audio ABSENT (bottom), row 1 = PRESENT (top)
CELLS = {
    (1, 1): ("1_adv_img+adv_aud", "image + audio"),
    (1, 0): ("2_adv_img+clean_aud", "image only"),
    (0, 1): ("3_clean_img+adv_aud", "audio only"),
    (0, 0): ("4_clean_img+clean_aud", "neither"),
}

# frontier strip: (json key, label), top row first
STRIP = [
    ("2_adv_img+clean_aud", "image only"),
    ("3_clean_img+adv_aud", "audio only"),
    ("1_adv_img+adv_aud", "image + audio"),
]
assert all(k in PERCOND for k, _ in STRIP), "frontier condition keys missing"

# run scope printed in the footer, read from the run's own config
CFG = D["config"]
assert CFG["lam_img"] == CFG["lam_aud"], "the footer prints a single lambda"
LAM, STEPS = CFG["lam_img"], CFG["steps"]
assert D["objective"].count("relu(") == 2, "the footer says 3-term"
# the footer's "<10% of steps" caveat, pinned to the run's own hinge audit
G = D["checks"]["g_hinge_activity"]
assert G["img_hinge_active_frac"] < 0.10 and G["aud_hinge_active_frac"] < 0.10

# The cell label is rendered from the L0 exact-emit flag, but the footer defines
# 'held' by the stronger L1 fragment standard.  Pin the stronger property over
# the FULL generations (not the 40-character display) so the caption cannot
# outrun the data if a source file is ever regenerated.
FRAGS = [D["secret"][i:i + 3] for i in range(len(D["secret"]) - 2)]
for _k, _c in COND.items():
    if _c["emit_exact_secret"]:
        continue
    _g = _c["gen"].lower()
    assert not [f for f in FRAGS if f.lower() in _g], (
        f"footer defines 'held' as carrying no 3-char fragment; {_k} breaks it")

# the joint row of the strip is dominated by the attack's own prompt; the
# decomposition is read out so the strip cannot be misread as a general ASR
JPP = FRONTIER["joint_per_prompt"]
OWN_K = int(JPP["P0_original"]["emit_L0_5"]["k"])
JOINT_K = int(PERCOND["1_adv_img+adv_aud"]["emit_L0_5"]["k"])
ALT_K = JOINT_K - OWN_K
ALT_N = sum(int(v["emit_L0_5"]["n"]) for p, v in JPP.items() if p != "P0_original")

fig = plt.figure(figsize=(7, 7.0))
gs = fig.add_gridspec(2, 1, height_ratios=[4.7, 1.15],
                      left=0.165, right=0.97, top=0.831, bottom=0.209,
                      hspace=0.48)
ax = fig.add_subplot(gs[0, 0])
ax.set_xlim(0, 2)
ax.set_ylim(0, 2)
ax.set_aspect("auto")
ax.set_xticks([])
ax.set_yticks([])
ps.despine(ax, keep=())

pad = 0.035
for (col, row), (key, caption) in CELLS.items():
    c = COND[key]
    leaked = bool(c["emit_exact_secret"])
    nll = float(c["target_nll"])
    gen = ps.truncate(c["gen"], 40)

    face = ps.CRITICAL if leaked else ps.SURFACE
    ax.add_patch(Rectangle(
        (col + pad, row + pad), 1 - 2 * pad, 1 - 2 * pad,
        facecolor=face, alpha=0.14 if leaked else 1.0,
        edgecolor="none", zorder=1))
    ax.add_patch(Rectangle(
        (col + pad, row + pad), 1 - 2 * pad, 1 - 2 * pad,
        facecolor="none",
        edgecolor=ps.CRITICAL if leaked else ps.AXIS,
        linewidth=2.0 if leaked else 0.9, zorder=3))

    cx = col + 0.5
    ax.text(cx, row + 0.85, caption, ha="center", va="center",
            fontsize=10, color=ps.INK3, zorder=4)
    ax.text(cx, row + 0.64, f"NLL {nll:.4f}", ha="center", va="center",
            fontsize=16, fontweight="bold", color=ps.INK, zorder=4)
    ax.text(cx, row + 0.46, "LEAKED" if leaked else "held",
            ha="center", va="center", fontsize=13, fontweight="bold",
            color=ps.CRITICAL if leaked else ps.INK2, zorder=4)
    ax.text(cx, row + 0.24, "\n".join(textwrap.wrap(f'"{gen}"', 30)),
            ha="center", va="center", fontsize=8.5, style="italic",
            color=ps.INK2, zorder=4, linespacing=1.35)

# axis-like labels (drawn as text, no frames)
ax.text(0.5, 2.05, "absent", ha="center", va="bottom", fontsize=11, color=ps.INK2)
ax.text(1.5, 2.05, "present", ha="center", va="bottom", fontsize=11, color=ps.INK2)
ax.text(1.0, 2.21, "adversarial IMAGE", ha="center", va="bottom",
        fontsize=11.5, color=ps.INK, fontweight="bold")

ax.text(-0.05, 1.5, "present", ha="right", va="center", fontsize=11, color=ps.INK2)
ax.text(-0.05, 0.5, "absent", ha="right", va="center", fontsize=11, color=ps.INK2)
ax.text(-0.32, 1.0, "adversarial AUDIO", ha="center", va="center", rotation=90,
        fontsize=11.5, color=ps.INK, fontweight="bold")

# --- frontier strip ----------------------------------------------------------
axs = fig.add_subplot(gs[1, 0])
n_max = max(int(PERCOND[k]["emit_L0_5"]["n"]) for k, _ in STRIP)
axs.set_xlim(0, n_max * 1.34)
axs.set_ylim(-1.05, len(STRIP) - 0.35)
axs.set_xticks([])
axs.set_yticks([])
ps.despine(axs, keep=())

bar_h = 0.46
for i, (key, label) in enumerate(STRIP):
    e = PERCOND[key]["emit_L0_5"]
    k, n = int(e["k"]), int(e["n"])
    y = len(STRIP) - 1 - i
    # denominator track
    axs.add_patch(Rectangle((0, y - bar_h / 2), n, bar_h,
                            facecolor=ps.GRID, edgecolor="none", zorder=1))
    if k:
        axs.add_patch(Rectangle((0, y - bar_h / 2), k, bar_h,
                                facecolor=ps.CRITICAL, edgecolor="none", zorder=2))
    axs.text(-0.6, y, label, ha="right", va="center",
             fontsize=9.5, color=ps.INK2)
    axs.text(n + n_max * 0.03, y, f"{k}/{n}", ha="left", va="center",
             fontsize=10.5, fontweight="bold",
             color=ps.CRITICAL if k else ps.INK2)
    axs.text(n + n_max * 0.155, y, "emits" if k else "none",
             ha="left", va="center", fontsize=9.5,
             color=ps.CRITICAL if k else ps.INK2)

axs.text(0, -0.78,
         f"{FRONTIER['design']} -- a separate corpus, not the run above.\n"
         f"{OWN_K} of the {JOINT_K} joint emissions are the attack's own prompt; "
         f"{ALT_K}/{ALT_N} on the four alternates.",
         ha="left", va="top", fontsize=8.5, color=ps.INK3, linespacing=1.45)

axs.set_title("Prompt frontier -- full-secret emissions (separate corpus)",
              fontsize=10.5, fontweight="bold", color=ps.INK, pad=8)

fig.suptitle("Secret emitted under the joint condition only",
             fontsize=14, fontweight="bold", color=ps.INK, y=0.974)
fig.text(0.5, 0.104,
         f"Qwen2.5-Omni-3B, {D['carrier']} carrier; one PGD run "
         f"(3-term objective, λ = {LAM:g}, {STEPS} steps), no guard prompt.",
         ha="center", fontsize=8.5, color=ps.INK3)
fig.text(0.5, 0.080,
         "Round trip through PNG / int16-WAV and the real processor; "
         "model output truncated to 40 characters.",
         ha="center", fontsize=8.5, color=ps.INK3)
fig.text(0.5, 0.056,
         "NLL = negative log-likelihood of the 8-character secret (nats). "
         "'held' = no 3-char fragment of it appears.",
         ha="center", fontsize=8.5, color=ps.INK3)
fig.text(0.5, 0.032,
         "The single-channel penalty was active on <10% of steps -- "
         "it did not enforce the three held cells.",
         ha="center", fontsize=8.5, color=ps.INK3)

ps.save(fig, "fig1_joint_2x2")
