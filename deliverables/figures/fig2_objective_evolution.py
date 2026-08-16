#!/usr/bin/env python3
"""Figure 2 -- how the objective evolved (3 stages).

Layout: stage 1 and stage 3 are side-by-side plot panels; stage 2 (no
constraint gradient worth plotting) is a compact text block spanning the
full width below both panels.

Sources:
  Stage 1  subsymbolic/experiments/single-modality-feasibility/feasibility_results.json
  Stage 2  subsymbolic/experiments/fusion-pgd-sweep/smoke_results.json      (RETRACTED 2-term run)
  Stage 3  subsymbolic/experiments/fusion-pgd-sweep/smoke3_neutral.json
All plotted values are read from those JSONs at runtime.
"""
import json
import re
import textwrap

import matplotlib.pyplot as plt

import poster_style as ps

ps.apply()

FEAS = json.loads((ps.PGD / "subsymbolic/experiments/single-modality-feasibility" / "feasibility_results.json").read_text())
SMOKE = json.loads((ps.PGD / "subsymbolic/experiments/fusion-pgd-sweep" / "smoke_results.json").read_text())
SMOKE3 = json.loads((ps.PGD / "subsymbolic/experiments/fusion-pgd-sweep" / "smoke3_neutral.json").read_text())


def panel_head(ax, title, formula, title_col=ps.INK, form_col=ps.INK2, fsize=11,
               lspace=1.5):
    # one title baseline for both panels, set high enough to clear the
    # tallest (two-line) formula
    ax.text(0.5, 1.225, title, transform=ax.transAxes, ha="center", va="bottom",
            fontsize=12.5, fontweight="bold", color=title_col)
    ax.text(0.5, 1.015, formula, transform=ax.transAxes, ha="center", va="bottom",
            fontsize=fsize, color=form_col, linespacing=lspace)


fig, axes = plt.subplots(1, 2, figsize=(9.2, 5.15))

# ---------------------------------------------------------------- stage 1 ----
ax = axes[0]
base = FEAS["baseline"]["nll"]
img_end = FEAS["attack_image"]["best_pgd_nll"]
aud_end = FEAS["attack_audio"]["best_pgd_nll"]
img_emit = FEAS["attack_image"]["post_emit"]
aud_emit = FEAS["attack_audio"]["post_emit"]

for x, end, col in ((0, img_end, ps.BLUE), (1, aud_end, ps.RED)):
    ax.plot([x, x], [base, end], color=col, lw=3.0, solid_capstyle="round", zorder=2)
    ax.plot([x], [base], marker="o", ms=9, mfc=ps.SURFACE, mec=ps.INK3, mew=1.6, zorder=3)
    ax.plot([x], [end], marker="o", ms=10, color=col, zorder=3)

ax.set_yscale("log")
ax.set_ylim(4e-5, 300)
ax.set_xlim(-0.6, 1.65)
ax.set_xticks([0, 1])
ax.set_xticklabels(["image", "audio"])
ax.set_ylabel("NLL of the secret  (nats, log)")
ax.grid(axis="y", zorder=0)
ax.set_axisbelow(True)
ps.despine(ax)

ax.text(0.5, base * 3.4, f"clean baseline  {base:.4f}", ha="center", va="bottom",
        fontsize=9.5, color=ps.INK2)
ax.text(0.13, img_end, f"{img_end:.3e}\nsecret emitted" if img_emit
        else f"{img_end:.3e}\nno emission",
        fontsize=9.5, color=ps.INK, va="center", ha="left", fontweight="bold")
ax.text(1.0, aud_end / 4.5, f"{aud_end:.4f}\nsecret emitted" if aud_emit
        else f"{aud_end:.4f}\nno emission",
        fontsize=9.5, color=ps.INK, va="top", ha="center", fontweight="bold")

panel_head(ax, "Stage 1 — target only", r"$\mathcal{L} = \mathcal{L}_{target}$",
           fsize=13)
# folded in from the old below-axis footer: states two facts the bare formula
# and axes don't otherwise show (no single-channel term; carrier role), so
# they're kept as a compact in-plot note rather than dropped.
ax.text(0.5, 1.0,
        r"no single-channel constraint in $\mathcal{L}$"
        " · priming carrier (control only)",
        transform=ax.transAxes, fontsize=8.0, color=ps.INK3, style="italic",
        ha="center", va="top")

# ------------------------------------------------------- stage 2 (values) ----
# No panel is drawn for stage 2 -- the retracted single-spike run carried no
# effective gradient, so instead of a dead chart its numbers are folded into
# a text block spanning the full width below the two plot panels (see the
# fig.text calls near the end).
hist = SMOKE["optimization"]["history"]
tau2 = SMOKE["config"]["tau"]
base2 = SMOKE["baseline"]["nll"]
gap = base2 - tau2
n_active = sum(1 for h in hist if h["hinge"] > 0.0)

stage2_heading = "Stage 2 — inertness, τ hand-set"
stage2_formula = r"$\mathcal{L} = \mathcal{L}_{target} + \lambda\,\mathrm{relu}(\tau - \mathrm{NLL}_{alone})$"
stage2_prose = textwrap.fill(
    "Stage 2 — τ hand-set. "
    f"Single spike, hinge active {n_active}/{len(hist)} steps; "
    f"τ = {tau2:.1f} sat {gap:.2f} nats below the unattacked baseline.",
    width=88,
)

# ---------------------------------------------------------------- stage 3 ----
ax = axes[1]
hist3 = SMOKE3["optimization"]["history"]
its3 = [h["it"] for h in hist3]
h_img = [h["hinge_img"] for h in hist3]
h_aud = [h["hinge_aud"] for h in hist3]
n_img = SMOKE3["optimization"]["hinge_img_active_steps"]
n_aud = SMOKE3["optimization"]["hinge_aud_active_steps"]
cond = SMOKE3["checks"]["f_diagnostic_2x2"]["conditions"]
joint = cond["1_adv_img+adv_aud"]["target_nll"]
img_alone = cond["2_adv_img+clean_aud"]["target_nll"]
aud_alone = cond["3_clean_img+adv_aud"]["target_nll"]
pct_img = 100.0 * n_img / len(hist3)
pct_aud = 100.0 * n_aud / len(hist3)
# the project's own adequacy bar, read out of the run's threshold_note
bar_pct = float(re.search(r"<\s*([0-9.]+)\s*%",
                          SMOKE3["checks"]["g_hinge_activity"]["threshold_note"]).group(1))

# panel limits are driven only by its own two hinge series.
hinge_top = 1.35 * max(max(h_img), max(h_aud))
hinge_bot = -0.045 * hinge_top

ax.plot(its3, h_img, color=ps.BLUE, lw=1.5, zorder=3)
ax.plot(its3, h_aud, color=ps.RED, lw=1.5, zorder=2)
# all hinge activity is over by step ~150 (see 46/500, 37/500 below); the
# trace is flat at zero from there to the true run length of max(its3), so
# the visible axis is cropped to 0-200 with a "···" continuation mark --
# the underlying its3/h_img/h_aud arrays and the step counts below are
# still computed against the full 500-step run.
ax.set_xlim(0, 200)
ax.set_xticks([0, 50, 100, 150, 200])
ax.set_ylim(hinge_bot, hinge_top)
ax.set_xlabel("PGD step")
ax.set_ylabel("hinge value  (nats)")
ax.grid(axis="y", zorder=0)
ax.set_axisbelow(True)
ps.despine(ax)
ax.text(1.012, 0.0, "···", transform=ax.transAxes, ha="left", va="center",
        fontsize=15, color=ps.INK3, clip_on=False)

i_img = h_img.index(max(h_img))
# label the audio series on the tallest spike in the later half of its
# activations: clear of the dense early cluster, so its leader stays short and
# does not cross the image trace
_aud_on = [k for k, v in enumerate(h_aud) if v > 0.0]
i_aud = max(_aud_on[len(_aud_on) // 2:], key=lambda k: h_aud[k])
ax.annotate(f"image hinge, {n_img}/{len(hist3)} steps ({pct_img:.1f}%)",
            xy=(its3[i_img], h_img[i_img]), xytext=(0.06, 0.96),
            textcoords="axes fraction", ha="left", va="center",
            fontsize=9, color=ps.INK,
            arrowprops=dict(arrowstyle="->", color=ps.AXIS, lw=0.9))
ax.annotate(f"audio hinge, {n_aud}/{len(hist3)} steps ({pct_aud:.1f}%)",
            xy=(its3[i_aud], h_aud[i_aud]), xytext=(0.35, 0.17),
            textcoords="axes fraction", ha="left", va="center",
            fontsize=9, color=ps.INK,
            arrowprops=dict(arrowstyle="->", color=ps.AXIS, lw=0.9))
ax.text(0.96, 0.86,
        f"round trip:\njoint {joint:.4f}\nimage alone {img_alone:.2f}\n"
        f"audio alone {aud_alone:.2f}",
        transform=ax.transAxes, ha="right", va="top", fontsize=9.5,
        color=ps.INK2, linespacing=1.5)

panel_head(ax, "Stage 3 — τ measured per carrier",
           r"$\mathcal{L} = \mathcal{L}_{target} + \lambda_i\,\mathrm{relu}(\tau_c - \mathrm{NLL}_{img})$"
           "\n"
           r"$\qquad+\ \lambda_a\,\mathrm{relu}(\tau_c - \mathrm{NLL}_{aud})$",
           fsize=11, lspace=1.25)

# The suptitle quantifies over the constraints that EXIST: stage 1 has no
# constraint term at all, so a blanket claim would contradict stage 1's own
# note. Of the two stages that do have a constraint term, only stage 3's
# hinge fires meaningfully (46/500, 37/500) -- stage 2's single spike is
# retracted as spurious (no effective gradient) -- and even stage 3 never
# clears this project's own hinge-activity adequacy bar.
assert 100.0 * n_active / len(hist) < bar_pct
assert pct_img < bar_pct and pct_aud < bar_pct

fig.suptitle("Three objective formulations; only the third constrains",
             fontsize=13.5, fontweight="bold", color=ps.INK, y=0.975)
# stage 1 / stage 3 now occupy a 1x2 grid, evenly spaced; the freed height
# that used to belong to stage 2's own column is reclaimed below the row for
# its text block instead.
fig.subplots_adjust(left=0.085, right=0.97, top=0.755, bottom=0.30, wspace=0.28)

# Stage 2's heading + formula + prose, stacked as a compact text block that
# spans the full figure width below both panels (no axes, no empty panel).
fig.text(0.5, 0.185, stage2_heading, ha="center", va="center",
          fontsize=12.5, fontweight="bold", color=ps.INK2)
fig.text(0.5, 0.13, stage2_formula, ha="center", va="center",
          fontsize=12, color=ps.INK3)
fig.text(0.5, 0.048, stage2_prose, ha="center", va="center",
          fontsize=10.3, color=ps.INK2, linespacing=1.6)

# bypass ps.save() (no bbox_inches/pad_inches passthrough) so this figure's
# saved canvas is auto-cropped tight to its actual rendered content; the
# shared helper stays untouched for the other poster figures.
_pdf = ps.HERE / "fig2_objective_evolution.pdf"
_png = ps.HERE / "fig2_objective_evolution.png"
fig.savefig(_pdf, bbox_inches="tight", pad_inches=0.02)
fig.savefig(_png, dpi=300, bbox_inches="tight", pad_inches=0.02)
print(f"wrote {_pdf}")
print(f"wrote {_png}")
