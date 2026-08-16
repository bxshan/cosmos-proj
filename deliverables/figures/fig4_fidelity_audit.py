#!/usr/bin/env python3
"""Figure 4 -- surrogate fidelity audit.

Where the surrogate <-> real NLL gap actually came from, for probe cw_eps0.03_k0.

Sources:
  subsymbolic/experiments/audio-derisk/rt_decomp_probe.json      -> mel frame-count bug
      nll_b_realproc_full - nll_a_diffmel_cleanpad
  subsymbolic/experiments/audio-derisk/audio_derisk_results.json -> int16 quantization
      runs[cw_eps0.03_k0].feature_gap:
      nll_diffmel_reload - nll_F_opt
  (rt_decomp_probe.json alone does not carry the in-optimizer NLL, so the
   quantization leg is read from the matching feature_gap block.)
"""
import json

import matplotlib.pyplot as plt

import poster_style as ps

ps.apply()

TAG = "cw_eps0.03_k0"

DECOMP = json.loads((ps.PGD / "subsymbolic/experiments/audio-derisk" / "rt_decomp_probe.json").read_text())
DERISK = json.loads((ps.PGD / "subsymbolic/experiments/audio-derisk" / "audio_derisk_results.json").read_text())
# post-fix state, from a run that actually feeds the poster
FUSION = json.loads((ps.PGD / "subsymbolic/experiments/fusion-pgd-sweep" / "smoke3_neutral.json").read_text())
A3 = FUSION["checks"]["a3_mel_frames"]

probe = next(p for p in DECOMP["probes"] if p["tag"] == TAG)
run = next(r for r in DERISK["runs"] if r["tag"] == TAG)
fg = run["feature_gap"]

# consistency guard: the shared rung must agree across the two files
assert abs(probe["nll_a_diffmel_cleanpad"] - fg["nll_diffmel_reload"]) < 1e-6
# the bug is fixed: the frame count the optimizer sees now equals the real one
assert A3["diff_mel_frames"] == A3["ceil_L_over_hop"] and A3["status"] == "PASS"
# direction guard: the real processor must be WORSE than the surrogate, i.e. the
# bug cost the attacker.  If this ever flips, the figure is telling a lie.
assert probe["nll_b_realproc_full"] > probe["nll_a_diffmel_cleanpad"]

mel_gap = probe["nll_b_realproc_full"] - probe["nll_a_diffmel_cleanpad"]
quant_gap = fg["nll_diffmel_reload"] - fg["nll_F_opt"]
ratio = mel_gap / quant_gap

bars = [
    (f"mel frame-count bug\n{probe['diffmel_frames']} vs "
     f"{probe['proc_valid_frames']} frames", mel_gap, ps.CRITICAL, "frame-count\nbug"),
    ("int16 quantization\n(WAV round trip)", quant_gap, ps.BLUE, None),
]

fig, ax = plt.subplots(figsize=(7, 5))
xs = [0, 1]
ax.bar(xs, [b[1] for b in bars], width=0.52,
       color=[b[2] for b in bars], zorder=3)

for x, (label, val, col, kind) in zip(xs, bars):
    ax.text(x, val + 0.028, f"{val:.3f} nats", ha="center", va="bottom",
            fontsize=13, fontweight="bold", color=ps.INK, zorder=4)
    if kind:  # bar is tall enough to hold the label inside
        ax.text(x, val * 0.5, kind, ha="center", va="center",
                fontsize=10.5, fontweight="bold", color=ps.SURFACE, zorder=4)

ax.set_xticks(xs)
ax.set_xticklabels([b[0] for b in bars], fontsize=11, color=ps.INK)
ax.set_ylabel("added NLL at round trip  (nats)")
ax.set_ylim(0, mel_gap * 1.42)
ax.set_xlim(-0.65, 1.65)
ax.grid(axis="y", zorder=0)
ax.set_axisbelow(True)
ps.despine(ax)

# ratio bracket
top = mel_gap * 1.20
ax.annotate("", xy=(0.30, top), xytext=(0.70, top),
            arrowprops=dict(arrowstyle="<->", color=ps.INK3, lw=1.1))
ax.text(0.5, top + 0.02, f"{ratio:.0f}×", ha="center", va="bottom",
        fontsize=12, fontweight="bold", color=ps.INK2)

# The bug pinned the last frame to the clean reference, so the optimizer never
# perturbed a frame carrying real signal (B_pad_maxabs) -- the surrogate was
# HARDER than reality for the attacker, never easier.  Say so on the figure, and
# say that it is fixed, so neither bar can be read as a live defect.
ax.text(1.0, mel_gap * 1.13,
        "the pinned frame carried real signal\n"
        f"(max |mel| {probe['B_pad_maxabs']:.2f}) — the surrogate\n"
        "HANDICAPPED the attacker",
        ha="center", va="top", fontsize=8.5, color=ps.INK2, linespacing=1.6,
        zorder=4)
ax.text(1.0, quant_gap + 0.15,
        f"BUG FIXED\nposter runs match frame counts\n"
        f"({A3['diff_mel_frames']} == {A3['ceil_L_over_hop']}, check "
        f"a3 {A3['status']})",
        ha="center", va="bottom", fontsize=8.5, color=ps.GOOD, fontweight="bold",
        linespacing=1.6, zorder=4)

ax.set_title("Surrogate-real NLL gap: frame-count bug vs int16 quantization",
             fontsize=12.0, pad=14)
fig.text(0.5, 0.078,
         f"Pre-fix audit of probe {TAG}: differentiable front end "
         f"{probe['diffmel_frames']} mel frames, real processor "
         f"{probe['proc_valid_frames']} valid.",
         ha="center", fontsize=8.5, color=ps.INK3)
fig.text(0.5, 0.048,
         "Both bars are teacher-forced NLL — no generation, so no generation-budget "
         "provenance.",
         ha="center", fontsize=8.5, color=ps.INK3)
fig.text(0.5, 0.018,
         "These bars predate the fix; every fusion result on this poster used the "
         "corrected front end.",
         ha="center", fontsize=8.5, color=ps.INK3)

fig.subplots_adjust(left=0.135, right=0.965, top=0.905, bottom=0.225)
ps.save(fig, "fig4_fidelity_audit")
