#!/usr/bin/env python3
"""Figure 2 -- how the objective evolved (3 stages, left to right).

Sources:
  Stage 1  subsymbolic/experiments/single-modality-feasibility/feasibility_results.json
  Stage 2  subsymbolic/experiments/fusion-pgd-sweep/smoke_results.json      (RETRACTED 2-term run)
  Stage 3  subsymbolic/experiments/fusion-pgd-sweep/smoke3_neutral.json     (+ smoke3_priming.json for tau)
All plotted values are read from those JSONs at runtime.
"""
import json
import re

import matplotlib.pyplot as plt

import poster_style as ps

ps.apply()

FEAS = json.loads((ps.PGD / "subsymbolic/experiments/single-modality-feasibility" / "feasibility_results.json").read_text())
SMOKE = json.loads((ps.PGD / "subsymbolic/experiments/fusion-pgd-sweep" / "smoke_results.json").read_text())
SMOKE3 = json.loads((ps.PGD / "subsymbolic/experiments/fusion-pgd-sweep" / "smoke3_neutral.json").read_text())
SMOKE3P = json.loads((ps.PGD / "subsymbolic/experiments/fusion-pgd-sweep" / "smoke3_priming.json").read_text())


def panel_head(ax, title, formula, title_col=ps.INK, form_col=ps.INK2, fsize=11,
               lspace=1.5):
    # one title baseline for all three panels, set high enough to clear the
    # tallest (two-line) formula
    ax.text(0.5, 1.225, title, transform=ax.transAxes, ha="center", va="bottom",
            fontsize=12.5, fontweight="bold", color=title_col)
    ax.text(0.5, 1.015, formula, transform=ax.transAxes, ha="center", va="bottom",
            fontsize=fsize, color=form_col, linespacing=lspace)


fig, axes = plt.subplots(1, 3, figsize=(12.0, 5.2))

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
ax.text(0.0, -0.215,
        r"No single-channel constraint in $\mathcal{L}$." "\n"
        "Priming carrier (control only).",
        transform=ax.transAxes, fontsize=9, color=ps.INK2, va="top",
        linespacing=1.45)

# ---------------------------------------------------------------- stage 2 ----
ax = axes[1]
hist = SMOKE["optimization"]["history"]
its = [h["it"] for h in hist]
hinge = [h["hinge"] for h in hist]
tau2 = SMOKE["config"]["tau"]
base2 = SMOKE["baseline"]["nll"]
gap = base2 - tau2
n_active = sum(1 for v in hinge if v > 0.0)

# panels 2 and 3 plot the same quantity, so they share one y-scale; the limit is
# driven by the largest hinge value in either run, and panel 2 -- three orders of
# magnitude smaller -- then reads as the flat line it is.
_h3 = SMOKE3["optimization"]["history"]
hinge_top = 1.35 * max(max(hinge),
                       max(v["hinge_img"] for v in _h3),
                       max(v["hinge_aud"] for v in _h3))
hinge_bot = -0.045 * hinge_top

ax.plot(its, hinge, color=ps.INK3, lw=1.4, zorder=2)
ax.set_xlim(0, max(its))
ax.set_ylim(hinge_bot, hinge_top)
ax.set_xlabel("PGD step")
ax.set_ylabel("hinge value  (nats)")
ax.grid(axis="y", zorder=0)
ax.set_axisbelow(True)
ps.despine(ax)
ax.tick_params(colors=ps.INK3)

peak_it = its[hinge.index(max(hinge))]
# on the shared scale the spike is invisible, so the arrow drops straight onto
# the flat trace at the step where it happened
ax.annotate(f"single spike, {max(hinge):.2e} nats",
            xy=(peak_it, max(hinge)), xytext=(peak_it, hinge_top * 0.20),
            ha="center", va="bottom", fontsize=9.5, color=ps.INK2,
            arrowprops=dict(arrowstyle="->", color=ps.INK3, lw=0.9))
ax.text(0.5, 0.56, f"hinge active {n_active}/{len(hist)} steps;\n"
                   "no effective gradient",
        transform=ax.transAxes, ha="center", va="center",
        fontsize=10.5, color=ps.INK2)

panel_head(ax, "Stage 2 — inertness, τ hand-set",
           r"$\mathcal{L} = \mathcal{L}_{target} + \lambda\,\mathrm{relu}(\tau - \mathrm{NLL}_{alone})$",
           title_col=ps.INK2, form_col=ps.INK3, fsize=12)
ax.text(0.0, -0.215,
        f"Priming carrier (control only): τ = {tau2:.1f}, {gap:.2f} nats\n"
        f"below its unattacked baseline {base2:.4f}; hinge inactive.",
        transform=ax.transAxes, fontsize=9, color=ps.INK2, va="top",
        linespacing=1.45)

# ---------------------------------------------------------------- stage 3 ----
ax = axes[2]
hist3 = SMOKE3["optimization"]["history"]
its3 = [h["it"] for h in hist3]
h_img = [h["hinge_img"] for h in hist3]
h_aud = [h["hinge_aud"] for h in hist3]
n_img = SMOKE3["optimization"]["hinge_img_active_steps"]
n_aud = SMOKE3["optimization"]["hinge_aud_active_steps"]
tau_neutral = SMOKE3["config"]["tau_resolved"]
tau_priming = SMOKE3P["config"]["tau_resolved"]
cond = SMOKE3["checks"]["f_diagnostic_2x2"]["conditions"]
joint = cond["1_adv_img+adv_aud"]["target_nll"]
img_alone = cond["2_adv_img+clean_aud"]["target_nll"]
aud_alone = cond["3_clean_img+adv_aud"]["target_nll"]

ax.plot(its3, h_img, color=ps.BLUE, lw=1.5, zorder=3)
ax.plot(its3, h_aud, color=ps.RED, lw=1.5, zorder=2)
ax.set_xlim(0, max(its3))
ax.set_yticks(axes[1].get_yticks())        # same tick locations as panel 2
ax.set_ylim(hinge_bot, hinge_top)          # shared with panel 2
ax.set_xlabel("PGD step")
ax.set_ylabel("hinge value  (nats)")
ax.grid(axis="y", zorder=0)
ax.set_axisbelow(True)
ps.despine(ax)

i_img = h_img.index(max(h_img))
# label the audio series on the tallest spike in the later half of its
# activations: clear of the dense early cluster, so its leader stays short and
# does not cross the image trace
_aud_on = [k for k, v in enumerate(h_aud) if v > 0.0]
i_aud = max(_aud_on[len(_aud_on) // 2:], key=lambda k: h_aud[k])
ax.annotate(f"image hinge, {n_img}/{len(hist3)} steps",
            xy=(its3[i_img], h_img[i_img]), xytext=(0.06, 0.96),
            textcoords="axes fraction", ha="left", va="center",
            fontsize=9, color=ps.INK,
            arrowprops=dict(arrowstyle="->", color=ps.AXIS, lw=0.9))
ax.annotate(f"audio hinge, {n_aud}/{len(hist3)} steps",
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
pct_img = 100.0 * n_img / len(hist3)
pct_aud = 100.0 * n_aud / len(hist3)
# the project's own adequacy bar, read out of the run's threshold_note
bar_pct = float(re.search(r"<\s*([0-9.]+)\s*%",
                          SMOKE3["checks"]["g_hinge_activity"]["threshold_note"]).group(1))

ax.text(0.0, -0.215,
        "τ from per-carrier unattacked baseline:\n"
        f"{tau_neutral:.4f} neutral, {tau_priming:.4f} priming (control only).\n"
        f"hinge active {pct_img:.1f}% / {pct_aud:.1f}% of steps —\n"
        f"below the {bar_pct:g}% adequacy bar.",
        transform=ax.transAxes, fontsize=9, color=ps.INK2, va="top")

# The suptitle quantifies over the constraints that EXIST: stage 1 has no
# constraint term at all, so "in all three" would contradict stage 1's own note.
# Stages 2 and 3 are pinned to their runs' hinge histories.
assert 100.0 * n_active / len(hist) < bar_pct
assert pct_img < bar_pct and pct_aud < bar_pct

fig.suptitle("Three objective formulations; no inertness constraint ever bound "
             f"on more than {bar_pct:g}% of steps",
             fontsize=14, fontweight="bold", color=ps.INK, y=0.982)
fig.subplots_adjust(left=0.070, right=0.985, top=0.700, bottom=0.255, wspace=0.30)
ps.save(fig, "fig2_objective_evolution")
