#!/usr/bin/env python3
"""Figure 5 -- schematic of the PGD attack as it is actually run in this project.

This is a DIAGRAM, not a data plot: hand-laid-out patches, arrows and text.

Config constants (model, epsilon, lambdas) are read from the two run
files so the drawing cannot drift from the runs, and every *result* number
printed on the figure is likewise read at runtime.

Sources (READ ONLY):
  subsymbolic/experiments/fusion-pgd-sweep/smoke3_neutral.json           -> config, tau, mel audit
  subsymbolic/experiments/single-modality-feasibility/feasibility_results.json -> eps cross-check
"""
import json

import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, FancyArrowPatch, FancyBboxPatch, Rectangle

import poster_style as ps

ps.apply()

# ---------------------------------------------------------------- data --------
FUS = json.loads((ps.PGD / "subsymbolic/experiments/fusion-pgd-sweep" / "smoke3_neutral.json").read_text())
FEA = json.loads((ps.PGD / "subsymbolic/experiments/single-modality-feasibility" / "feasibility_results.json").read_text())

# The eight production cells.  tau is measured PER CARRIER and lambda is SWEPT,
# so neither may be printed as if it were one global constant.
SWEEP = [json.loads(p.read_text())
         for p in sorted((ps.PGD / "subsymbolic/experiments/fusion-pgd-sweep").glob("sweep_*_lam*_seed*.json"))]
assert SWEEP, "no sweep cells found"
assert all(s["config"]["lam_img"] == s["config"]["lam_aud"] for s in SWEEP)
LAMS = sorted({s["config"]["lam_img"] for s in SWEEP})
TAU_BY_CARRIER = {s["config"]["carrier"]: s["config"]["tau_resolved"] for s in SWEEP}

C, CF = FUS["config"], FEA["config"]

# cross-file consistency guards: the epsilon ball and the model must agree
assert abs(C["eps_img"] - CF["eps_img"]) < 1e-12, "eps_img disagrees across runs"
assert abs(C["eps_aud"] - CF["eps_aud"]) < 1e-12, "eps_aud disagrees across runs"
assert FUS["model"] == FEA["model"], "model disagrees across runs"

MODEL = FUS["model"].split("/")[-1]
SECRET = FUS["secret"]
N_TGT = FUS["baseline"]["n_tgt"]
EPS_I, EPS_A = C["eps_img"], C["eps_aud"]
EPS_I_255 = round(EPS_I * 255)
TAU = C["tau_resolved"]
TAU_BASE = FUS["baseline"]["measured_baseline_used_for_tau"]
TAU_MARGIN = C["tau_margin"]
CARRIER = C["carrier"]
assert abs(TAU_BY_CARRIER[CARRIER] - TAU) < 1e-9, "tau disagrees with its cells"
LAM_STR = " / ".join(f"{v:g}" for v in LAMS)

# The loss drawn below is the 3-term form.  Guard it against the 2-term
# predecessor (fusion_pgd_2term_frozen.py) and against any later re-scoping:
# every production cell must declare exactly these three terms.
OBJ = FUS["objective"]
assert all(s["objective"] == OBJ for s in SWEEP), "objective differs across cells"
assert OBJ.count("relu(") == 2 and "L_target" in OBJ \
    and "lam_img*relu(tau - NLL_img_alone)" in OBJ \
    and "lam_aud*relu(tau - NLL_aud_alone)" in OBJ, f"not the 3-term loss: {OBJ}"
MEL_MAXDIFF = FUS["checks"]["a3_mel_frames"]["clean_ifeat_vs_processor_maxdiff"]
# bfloat16 machine epsilon: 7 explicit mantissa bits -> 1 ulp at 1.0 is 2**-7.
# The model runs in bf16, so this is the smallest step its own arithmetic can
# resolve -- the scale the mel mismatch above has to be read against.
BF16_EPS = 2.0 ** -7

BLUE, RED, INK, INK2, INK3 = ps.BLUE, ps.RED, ps.INK, ps.INK2, ps.INK3
SURF = ps.SURFACE
MONO = "DejaVu Sans Mono"

# ---------------------------------------------------------------- type scale --
# The figure is printed well below its nominal width, so the type has to survive
# downscaling.  Every size is the previous value times FS; the small grey
# annotation tier uses the gentler FS_SM so it cannot outgrow the rows it
# labels.  One multiplier keeps the old hierarchy exactly as it was.
FS, FS_SM = 1.80, 1.65
F_TITLE = 15.5 * FS     # 27.9  figure title
F_LTGT = 13.5 * FS      # 24.3  L_target, in PASS 1
F_EQ = 13.0 * FS        # 23.4  the wrapped loss statement
F_DELTA = 12.5 * FS     # 22.5  "+ delta" in the carrier boxes
F_GRAD = 11.0 * FS      # 19.8  the gradient line
F_FORM = 10.5 * FS      # 18.9  the two hinge formulas
F_MODEL = 10.0 * FS     # 18.0  model name
F_EPS = 8.8 * FS        # 15.8  epsilon values
F_TF = 8.6 * FS         # 15.5  "teacher forcing"
F_H1 = 8.4 * FS         # 15.1  column headers, carrier titles, wide pills
F_H2 = 8.2 * FS         # 14.8  front-end titles
F_PILL = 7.8 * FS       # 14.0  narrow pills, talker/token2wav
F_BAN = 7.6 * FS        # 13.7  FROZEN banner, callout heading
F_SCOPE = 7.6 * FS      # 13.7  tau / lambda scope lines
F_BODY = 7.4 * FS       # 13.3  body lines, PASS headings
F_NOTE = 6.6 * FS_SM    # 10.9  small grey annotations

# How much the type has grown since the vertical layout below was last tuned by
# hand (at FS = 1.42).  Line pitches and box heights carry TS because they are
# made of type; the paddings that surround them do not -- which is exactly what
# lets the type outrun the canvas.  Every "a + b*TS" below reduces to the old
# hand-tuned constant at TS = 1.
TS = FS / 1.42

# ---------------------------------------------------------------- canvas ------
# The diagram is laid out in data units and the canvas is sized to the ink at
# the very end, not the other way round.  UPI pins how many data units fit in a
# printed inch, so every font size below keeps a fixed physical size and box
# widths measured from real text stay valid whatever figsize we end up with.
UPI = 10.33                       # data units per printed inch
LM, RM = 0.003, 0.003             # side margins, fraction of figure width
TITLE_IN, BOT_IN = 0.50, 0.08     # title band / bottom margin, inches

fig, ax = plt.subplots(figsize=(12, 6.3))   # provisional; resized once laid out
fig.canvas.draw()
_rend = fig.canvas.get_renderer()


def _w(s, size, weight=None, family=None):
    """Width of a string in data units.  Font sizes are in points, so this is
    independent of the figure size chosen at the end of the script."""
    t = ax.text(0, 0, s, fontsize=size, fontweight=weight, fontfamily=family)
    bb = t.get_window_extent(renderer=_rend)
    t.remove()
    return bb.width / fig.dpi * UPI


def _h(s, size, weight=None, family=None):
    """Height of a string in data units -- same reasoning as _w().  Used where a
    box has to shrink onto what is left inside it instead of keeping a band of
    empty space."""
    t = ax.text(0, 0, s, fontsize=size, fontweight=weight, fontfamily=family)
    bb = t.get_window_extent(renderer=_rend)
    t.remove()
    return bb.height / fig.dpi * UPI


def box(x0, y0, w, h, ec, fc=SURF, lw=1.3, ls="-", z=2, r=0.9):
    p = FancyBboxPatch((x0 + r, y0 + r), w - 2 * r, h - 2 * r,
                       boxstyle=f"round,pad={r}", linewidth=lw, edgecolor=ec,
                       facecolor=fc, linestyle=ls, zorder=z)
    ax.add_patch(p)
    return p


def arrow(p0, p1, color, lw=1.8, z=4, mut=13, ls="-", style="-|>"):
    a = FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=mut, color=color,
                        lw=lw, linestyle=ls, zorder=z, shrinkA=0, shrinkB=0)
    ax.add_patch(a)
    return a


def T(x, y, s, size=8, color=INK2, ha="left", va="center", weight=None,
      family=None, z=6, ls=1.45):
    return ax.text(x, y, s, fontsize=size, color=color, ha=ha, va=va,
                   fontweight=weight, fontfamily=family, zorder=z, linespacing=ls)


def padlock(cx, cy, h, color, lw=1.0, z=7):
    """U+1F512 is NOT in DejaVu Sans (verified) -- draw the padlock from patches."""
    bw, bh = h * 0.82, h * 0.56
    by = cy - h * 0.48
    ax.add_patch(Rectangle((cx - bw / 2, by), bw, bh, facecolor=color,
                           edgecolor="none", zorder=z))
    ax.add_patch(Arc((cx, by + bh), bw * 0.60, h * 0.60, theta1=0, theta2=180,
                     edgecolor=color, lw=lw, zorder=z))
    ax.add_patch(Circle((cx, by + bh * 0.52), bw * 0.115, facecolor=SURF,
                        edgecolor="none", zorder=z + 1))


def eps_ball(cx, cy, side, color):
    """Inset: the L-inf ball, delta starting dead centre, and a stray iterate
    being clamped back inside."""
    h = side / 2
    ax.add_patch(Rectangle((cx - h, cy - h), side, side, facecolor=color,
                           alpha=0.10, edgecolor="none", zorder=2))
    ax.add_patch(Rectangle((cx - h, cy - h), side, side, facecolor="none",
                           edgecolor=color, lw=1.4, zorder=3))
    ax.add_patch(Circle((cx, cy), 0.26, facecolor=INK, edgecolor="none", zorder=5))
    ax.add_patch(Circle((cx + h * 1.62, cy + h * 1.50), 0.26, facecolor="none",
                        edgecolor=INK3, lw=0.9, zorder=5))
    arrow((cx + h * 1.45, cy + h * 1.34), (cx + h * 0.85, cy + h * 0.78),
          INK3, lw=0.9, mut=8, z=5)


# ---------------------------------------------------------------- geometry ----
# Column widths are measured from the real strings at the real sizes, not
# guessed: the type scale above moved, and hard-coded widths would silently
# clip.  Only the paddings and the inter-column gaps are hand-set, and they are
# deliberately NOT scaled with the type -- squeezing that fixed whitespace is
# what buys the larger printed text.
Y_IMG, Y_AUD = 52.0, 35.0       # the two modality lanes
MY = (Y_IMG + Y_AUD) / 2        # the shared model row sits between the lanes
FE_PAD = 1.12                   # front-end box: edge -> text, less half an em
FE_H = 4.23 + 3.18 * TS         # audio front end: title + one body line
FE_T = FE_PAD + 0.835 * TS      # box top -> title centre
FE_B = 1.20 + 0.755 * TS        # box bottom -> body centre
FE_H_I = 2 * FE_T               # image front end: title only, shrunk to fit
PILL_H = 2.29 + 1.71 * TS
PILL_TX = 3.3                   # pill label inset (clears the padlock)

LOOP_L = 0.7                    # left rail of the return loop (LOOP_Y: below)
C1X, PAD1 = 3.0, 1.5
EB = 3.4 * TS                   # side of the epsilon-ball inset
EB_X = C1X + 0.5 + EB / 2       # its centre column
ET_X = EB_X + EB / 2 + 1.6      # the annotation text column
EPS_DY = 0.35 + 0.80 * TS       # half the pitch of its two annotation lines

DSYM = r"$+\;$$\delta_{\mathrm{img}}$"
DSYM_W = max(_w(DSYM, F_DELTA, "bold"),
             _w(r"$+\;$$\delta_{\mathrm{aud}}$", F_DELTA, "bold"))
CAR_PAD, CAR_GAP = 0.9, 0.6     # carrier box: pad + leading, both unscaled --
CAR_HN = _h("IMAGE CARRIER", F_H1, "bold")      # the two line heights are
CAR_HD = _h(DSYM, F_DELTA, "bold")              # measured, so they carry the type
CAR_H = 2 * CAR_PAD + CAR_HN + CAR_GAP + CAR_HD
C1W = max(2 * PAD1 + _w("IMAGE CARRIER", F_H1, "bold"),
          2 * PAD1 + _w("AUDIO CARRIER", F_H1, "bold"),
          2 * PAD1 + DSYM_W,
          (ET_X - C1X) + _w(r"$L_\infty$", F_BODY) + 0.9,
          (ET_X - C1X) + _w(r"$\varepsilon_{\mathrm{img}} = %d/255$" % EPS_I_255,
                            F_EPS, "bold") + 0.9)

PAD2 = 1.4
C2X = C1X + C1W + 2.2                       # 2 front ends
C2W = 2 * PAD2 + max(_w("ViT visual encoder", F_H2, "bold"),
                     _w("log-mel front end", F_H2, "bold"),
                     _w("STFT -> mel -> log", F_BODY))

CO_PAD, CO_GAP = 1.2, 1.2                   # the log-mel callout
CO_ROWS = [("max |diff| vs production", f"{MEL_MAXDIFF:.1e}"),
           ("bf16 step (model dtype)", f"{BF16_EPS:.1e}")]
CO_X0 = C2X - 1.2
CO_W = 2 * CO_PAD + max([_w("REBUILT IN TORCH", F_BAN, "bold")]
                        + [_w(_l, F_NOTE) + CO_GAP + _w(_v, F_NOTE, None, MONO)
                           for _l, _v in CO_ROWS])
CO_T1 = 0.63 + 0.77 * TS                    # heading centre, below the top edge
CO_R = [1.74 + 2.16 * TS, 2.35 + 3.40 * TS]  # the two value rows
CO_H = 3.39 + 4.01 * TS
CO_Y1 = Y_AUD - FE_H / 2 - 3.0              # its top edge, under the mel box
CO_Y0 = CO_Y1 - CO_H

BAN_PAD, BAN_TX = 1.0, 4.9                  # 3 frozen model
C3X = CO_X0 + CO_W + 0.5
C3W = max(2 * 1.2 + _w(MODEL, F_MODEL, "bold"),
          BAN_PAD + BAN_TX + _w("ALL WEIGHTS FROZEN", F_BAN, "bold") + 1.0,
          2 * 1.2 + _w("enable_audio_output = False", F_NOTE),
          3.8 + PILL_TX + _w("audio_tower", F_H1, None, MONO) + 0.8,
          3.8 + (PILL_TX + _w("lm_head", F_PILL, None, MONO) + 0.8) / 0.51,
          3.8 + (PILL_TX + _w("model", F_PILL, None, MONO) + 0.8) / 0.45)

C4X = C3X + C3W + 2.4                       # 4 objective

# --- column 4: the PASS boxes are only as wide as the text they carry ---------
PAD4 = 1.8                      # inner padding
HDR1, HDR2, HDR3 = ("PASS 1  -  JOINT", "PASS 2  -  IMAGE ALONE",
                    "PASS 3  -  AUDIO ALONE")
TGT_LINE = f'target "{SECRET}", {N_TGT} tokens  ·  no .generate()'
LTGT = r"$\mathcal{L}_{\mathrm{target}}$"
FORM_I = r"$\lambda_i\,\mathrm{relu}(\tau - \mathrm{NLL}_{\mathrm{img\,alone}})$"
FORM_A = r"$\lambda_a\,\mathrm{relu}(\tau - \mathrm{NLL}_{\mathrm{aud\,alone}})$"
GRAD_LINE = (r"$\nabla\mathcal{L}$ with respect to "
             r"$\delta_{\mathrm{img}}$ and $\delta_{\mathrm{aud}}$ only; "
             "all weights frozen")

SCOPE_LINES = [
    r"$\tau$ MEASURED PER CARRIER = clean baseline + margin;",
    f"{CARRIER} carrier shown: {TAU_BASE:.4f} + {TAU_MARGIN:g} = {TAU:.4f} nats.",
    f"$\\lambda_i = \\lambda_a$ SWEPT over {LAM_STR} across the {len(SWEEP)} cells.",
]
TFX = PAD4 + _w(LTGT, F_LTGT, "bold") + 2.6     # x of "teacher forcing"
C4W = PAD4 + max(PAD4 + _w(HDR1, F_BODY, "bold"),
                 TFX + _w("teacher forcing", F_TF, "bold"),
                 PAD4 + _w(TGT_LINE, F_BODY),
                 PAD4 + _w(HDR2, F_BODY, "bold"), PAD4 + _w(FORM_I, F_FORM),
                 PAD4 + _w(HDR3, F_BODY, "bold"), PAD4 + _w(FORM_A, F_FORM))
# The loss statement, the scope lines and the gradient line used to be set under
# PASS 3 and widened this column to fit.  They now live in a band across the
# bottom of the figure (below), so the PASS boxes alone size column 4.

# bottoms + heights of the three PASS boxes, evenly spaced 2.6 apart
M3Y1 = 58.0                     # top of the frozen-model box; PASS 1 aligns to it
P4_TOP = 1.1                    # unscaled pad above the heading
P4_LT = 1.02 + 2.88 * TS        # heading top -> L_target centre
P4_B1 = 1.25 + 0.75 * TS        # box bottom -> centre of the last line
P4_B2 = 1.13 + 1.07 * TS
P1H = P4_TOP + P4_LT + 1.47 + 2.13 * TS + P4_B1      # 10.6 at the tuning point
PH = P4_TOP + 1.12 + 2.58 * TS + P4_B2               # 7.0
P1Y = M3Y1 - P1H
P2Y = P1Y - 2.6 - PH
P3Y = P2Y - 2.6 - PH
# the height at which the fan-in arrow and the return line meet each PASS box
ARR1 = P1Y + P1H * (3.0 / 10.6)
ARR2, ARR3 = P2Y + PH * (2.4 / 7.0), P3Y + PH * (2.4 / 7.0)

# --- column 3: the two boxes whose bottoms the band has to clear --------------
# hoisted out of the drawing section: the band below is placed under the lowest
# ink in the figure, and that ink is the struck-through speech head.
BAN_H = 2.25 + 1.55 * TS        # the ALL WEIGHTS FROZEN banner
BAN_Y = Y_AUD - PILL_H / 2 - 1.6 - BAN_H
M3Y0 = BAN_Y - 1.4              # the frozen-model box
TK_H = 3.08 + 2.82 * TS         # the disabled speech head
TK_Y = M3Y0 - 1.1 - TK_H

# --- the loss statement, in a band across the bottom of the figure ------------
# Stacked in column 4 this block was five lines deep and set the figure's whole
# height on its own.  Laid flat it is three rows in the full width: the equation
# on one line, the scope lines reflowed into the width the columns leave, and
# the bold gradient line right-aligned on the last of those rows -- it labels
# the return arrow, so it sits closest to it.  Every string is unchanged -- this
# is line breaking, not rewording -- and every break is taken from a measured
# width, never guessed.
LOSS_KERN = 1.2                     # pieces are laid end to end, so the terms
LOSS_HEAD = r"$\mathcal{L}\;=\;$"   # need their own spacing
LOSS_PLUS = r"$\;+\;$"
LOSS_PIECES = [(LOSS_HEAD, INK), (LTGT, INK), (LOSS_PLUS, INK3), (FORM_I, BLUE),
               (LOSS_PLUS, INK3), (FORM_A, RED)]
EQ_W = (sum(_w(_s, F_EQ, "bold") for _s, _c in LOSS_PIECES)
        + LOSS_KERN * (len(LOSS_PIECES) - 1))
GRAD_W = _w(GRAD_LINE, F_GRAD, "bold")

BLK_X = C1X                     # left text edge, clear of the loop's left rail
BLK_R = 1.6                     # right text edge -> the loop's right rail
BLK_GAP = 2.4                   # between two items sharing a row
# the span the columns above leave between the two rails is what the scope lines
# are reflowed into; the shared last row may overrun it, and then it is that row
# -- not column 4 -- that says how far right the return rail has to sit.
SC_BUDGET = (C4X + C4W + 1.4) - BLK_R - BLK_X
assert EQ_W <= SC_BUDGET, "loss line runs into the return rail"
assert GRAD_W <= SC_BUDGET, "gradient line runs into the return rail"

SCOPE_ROWS = []
for _s in SCOPE_LINES:
    if SCOPE_ROWS and _w(SCOPE_ROWS[-1] + " " + _s, F_SCOPE) <= SC_BUDGET:
        SCOPE_ROWS[-1] += " " + _s
    else:
        SCOPE_ROWS.append(_s)
for _i, _s in enumerate(SCOPE_ROWS):
    # loud failure beats silently printing off the canvas
    assert _w(_s, F_SCOPE) <= SC_BUDGET, f"scope row {_i} overflows: {_s}"
BAND_W = max([EQ_W] + [_w(_s, F_SCOPE) for _s in SCOPE_ROWS[:-1]]
             + [_w(SCOPE_ROWS[-1], F_SCOPE) + BLK_GAP + GRAD_W])

BLK_TOP = min(P3Y, TK_Y, CO_Y0)     # the lowest ink in the four columns
EQ_Y = BLK_TOP - (1.40 + 1.33 * TS)         # the equation, on one line
SC_DY = 0.50 + 1.55 * TS                    # scope row pitch
GRAD_DY = 0.66 + 2.24 * TS                  # the taller row the gradient shares
ROW_Y, _y = [], EQ_Y - (0.55 + 2.30 * TS)
for _i in range(len(SCOPE_ROWS)):
    if _i:
        _y -= GRAD_DY if _i == len(SCOPE_ROWS) - 1 else SC_DY
    ROW_Y.append(_y)
LOOP_Y = ROW_Y[-1] - (0.90 + 1.60 * TS)     # just under the lowest ink

LOOP_R = max(C4X + C4W + 1.4, BLK_X + BAND_W + BLK_R)
XMAX = LOOP_R + 0.7
YB, YT = LOOP_Y - 1.2, 60.5 + 0.9 * TS
XMID = XMAX / 2.0

ax.set_xlim(0, XMAX)
ax.set_ylim(YB, YT)
ax.set_aspect("equal")
ax.set_xticks([])
ax.set_yticks([])
ps.despine(ax, keep=())

for cx, lab in [(C1X + C1W / 2, "1   CARRIERS"),
                (C2X + C2W / 2, "2   FRONT ENDS"),
                (C3X + C3W / 2, "3   FROZEN MODEL"),
                (C4X + C4W / 2, "4   OBJECTIVE")]:
    T(cx, 60.0, lab, size=F_H1, color=INK3, ha="center", weight="bold")

# ================================================== 1  carriers ===============
for y, col, name, dsym in [
        (Y_IMG, BLUE, "IMAGE CARRIER", r"$\delta_{\mathrm{img}}$"),
        (Y_AUD, RED, "AUDIO CARRIER", r"$\delta_{\mathrm{aud}}$")]:
    box(C1X, y - CAR_H / 2, C1W, CAR_H, col, lw=1.4)
    T(C1X + PAD1, y + CAR_H / 2 - CAR_PAD - CAR_HN / 2, name, size=F_H1,
      color=col, weight="bold")
    T(C1X + PAD1, y - CAR_H / 2 + CAR_PAD + CAR_HD / 2, r"$+\;$" + dsym,
      size=F_DELTA, color=INK, weight="bold")

for _cy, _col, _val in [
        (43.5, BLUE, r"$\varepsilon_{\mathrm{img}} = %d/255$" % EPS_I_255),
        (26.5, RED, r"$\varepsilon_{\mathrm{aud}} = %g$" % EPS_A)]:
    eps_ball(EB_X, _cy, EB, _col)
    T(ET_X, _cy + EPS_DY, _val, size=F_EPS, color=INK, weight="bold")
    T(ET_X, _cy - EPS_DY, r"$L_\infty$", size=F_BODY, color=INK2)

# ================================================== 2  front ends =============
# the image front end carries a title and nothing else, so its box is only as
# tall as that one line
box(C2X, Y_IMG - FE_H_I / 2, C2W, FE_H_I, BLUE, lw=1.2)
T(C2X + C2W / 2, Y_IMG, "ViT visual encoder", size=F_H2, color=BLUE,
  ha="center", weight="bold")

box(C2X, Y_AUD - FE_H / 2, C2W, FE_H, RED, lw=1.2)
T(C2X + C2W / 2, Y_AUD + FE_H / 2 - FE_T, "log-mel front end", size=F_H2,
  color=RED, ha="center", weight="bold")
T(C2X + C2W / 2, Y_AUD - FE_H / 2 + FE_B, "STFT -> mel -> log", size=F_BODY,
  color=INK2, ha="center")

arrow((C2X + C2W / 2, Y_AUD - FE_H / 2), (C2X + C2W / 2, CO_Y1 + 0.2), RED,
      lw=0.9, mut=8, ls=(0, (2, 2)))
box(CO_X0, CO_Y0, CO_W, CO_H, RED, fc=ps.tint(RED, 0.06), lw=1.0,
    ls=(0, (3, 2)), r=0.6)
CO_X = CO_X0 + CO_PAD           # left text edge inside the callout
CO_VX = CO_X0 + CO_W - CO_PAD   # right edge the two values are aligned on
T(CO_X, CO_Y1 - CO_T1, "REBUILT IN TORCH", size=F_BAN, color=RED, weight="bold")
for _y, (_lab, _val) in zip((CO_Y1 - CO_R[0], CO_Y1 - CO_R[1]), CO_ROWS):
    T(CO_X, _y, _lab, size=F_NOTE, color=INK)
    T(CO_VX, _y, _val, size=F_NOTE, color=INK, ha="right", family=MONO)

# ================================================== 3  frozen model ===========
box(C3X, M3Y0, C3W, M3Y1 - M3Y0, INK, lw=1.6)
T(C3X + C3W / 2, M3Y1 - (0.98 + 1.02 * TS), MODEL, size=F_MODEL, color=INK,
  ha="center", weight="bold")

PX, PW = C3X + 1.9, C3W - 3.8


def pill(x0, y0, w, h, tint, label, size=F_H1):
    box(x0, y0, w, h, tint, fc=SURF, lw=1.1, r=0.55)
    ax.add_patch(FancyBboxPatch((x0 + 0.55, y0 + 0.55), w - 1.1, h - 1.1,
                                boxstyle="round,pad=0.55", linewidth=0,
                                facecolor=tint, alpha=0.09, zorder=2))
    padlock(x0 + 1.75, y0 + h / 2, 2.5, tint)
    T(x0 + PILL_TX, y0 + h / 2, label, size=size, color=INK, family=MONO)


pill(PX, Y_IMG - PILL_H / 2, PW, PILL_H, BLUE, "visual")
pill(PX, MY - PILL_H / 2, PW * 0.45, PILL_H, INK2, "model", size=F_PILL)
pill(PX + PW * 0.49, MY - PILL_H / 2, PW * 0.51, PILL_H, INK2, "lm_head",
     size=F_PILL)
pill(PX, Y_AUD - PILL_H / 2, PW, PILL_H, RED, "audio_tower")

arrow((C3X + 5.4, Y_IMG - PILL_H / 2), (C3X + 5.4, MY + PILL_H / 2), BLUE,
      lw=1.2, mut=9)
arrow((C3X + 5.4, Y_AUD + PILL_H / 2), (C3X + 5.4, MY - PILL_H / 2), RED,
      lw=1.2, mut=9)
arrow((PX + PW * 0.45, MY), (PX + PW * 0.49, MY), INK2, lw=1.0, mut=7)

box(C3X + BAN_PAD, BAN_Y, C3W - 2 * BAN_PAD, BAN_H, INK, fc="#eeede7", lw=0.9,
    r=0.55)
padlock(C3X + 2.8, BAN_Y + BAN_H / 2, 2.6, INK, lw=1.1)
T(C3X + BAN_TX, BAN_Y + BAN_H / 2, "ALL WEIGHTS FROZEN", size=F_BAN, color=INK,
  weight="bold")

TK_L1 = TK_H - (1.25 + 0.80 * TS)   # the struck-through label row
TK_L2 = 0.93 + 0.62 * TS            # the reason it is struck through
box(C3X, TK_Y, C3W, TK_H, INK3, fc="#f1f0ea", lw=1.0, ls=(0, (3, 2)), r=0.6)
TK_X1 = C3X + 3.0
TK_X2 = TK_X1 + _w("talker", F_PILL, None, MONO) + 2.6
for tx, lab in [(TK_X1, "talker"), (TK_X2, "token2wav")]:
    T(tx, TK_Y + TK_L1, lab, size=F_PILL, color=INK3, family=MONO)
    ax.plot([tx - 0.3, tx + _w(lab, F_PILL, None, MONO) + 0.3],
            [TK_Y + TK_L1] * 2, color=INK3, lw=1.0, zorder=7)
T(C3X + C3W / 2, TK_Y + TK_L2, "enable_audio_output = False", size=F_NOTE,
  color=INK3, ha="center")

# ================================================== 4  objective ==============
P1_LT = P1Y + P1H - (P4_TOP + P4_LT)        # the L_target row
box(C4X, P1Y, C4W, P1H, INK, lw=1.5)
T(C4X + PAD4, P1Y + P1H - P4_TOP, HDR1, size=F_BODY, color=INK, weight="bold",
  va="top")
T(C4X + PAD4, P1_LT, LTGT, size=F_LTGT, color=INK, weight="bold")
T(C4X + TFX, P1_LT, "teacher forcing", size=F_TF, color=INK, weight="bold")
T(C4X + PAD4, P1Y + P4_B1, TGT_LINE, size=F_BODY, color=INK2)

box(C4X, P2Y, C4W, PH, BLUE, lw=1.3)
T(C4X + PAD4, P2Y + PH - P4_TOP, HDR2, size=F_BODY, color=BLUE, weight="bold",
  va="top")
T(C4X + PAD4, P2Y + P4_B2, FORM_I, size=F_FORM, color=INK)

box(C4X, P3Y, C4W, PH, RED, lw=1.3)
T(C4X + PAD4, P3Y + PH - P4_TOP, HDR3, size=F_BODY, color=RED, weight="bold",
  va="top")
T(C4X + PAD4, P3Y + P4_B2, FORM_A, size=F_FORM, color=INK)

# --- the loss statement, in the band across the bottom ------------------------
_x = BLK_X
for _s, _col in LOSS_PIECES:
    ax.text(_x, EQ_Y, _s, fontsize=F_EQ, color=_col, ha="left",
            va="center", fontweight="bold", zorder=6)
    _x += _w(_s, F_EQ, "bold") + LOSS_KERN
assert _x - LOSS_KERN <= LOOP_R - BLK_R, "loss line runs into the return rail"

for _y, _s in zip(ROW_Y, SCOPE_ROWS):
    T(BLK_X, _y, _s, size=F_SCOPE, color=INK2)

T(BLK_X + BAND_W, ROW_Y[-1], GRAD_LINE, size=F_GRAD, color=INK, ha="right",
  weight="bold")
assert BLK_X + BAND_W <= LOOP_R - BLK_R + 1e-9, "grad line runs into the rail"

# ================================================== forward arrows ============
arrow((C1X + C1W, Y_IMG), (C2X, Y_IMG), BLUE, lw=2.0)
arrow((C1X + C1W, Y_AUD), (C2X, Y_AUD), RED, lw=2.0)
arrow((C2X + C2W, Y_IMG), (C3X, Y_IMG), BLUE, lw=2.0)
arrow((C2X + C2W, Y_AUD), (C3X, Y_AUD), RED, lw=2.0)

FAN_X = C3X + C3W + 1.2         # where the three passes fan out
ax.plot([PX + PW - 0.1, FAN_X], [MY, MY], color=INK, lw=1.8, zorder=4,
        solid_capstyle="round")
arrow((FAN_X, MY), (C4X, ARR1), INK, lw=2.0)
arrow((FAN_X, MY), (C4X, ARR2), BLUE, lw=1.6)
arrow((FAN_X, MY), (C4X, ARR3), RED, lw=1.6)

# ================================================== the backward path =========
for ys in (ARR1, ARR2, ARR3):
    ax.plot([C4X + C4W, LOOP_R], [ys, ys], color=INK, lw=1.4, zorder=3)
ax.plot([LOOP_R, LOOP_R, LOOP_L, LOOP_L], [ARR1, LOOP_Y, LOOP_Y, Y_IMG],
        color=INK, lw=3.0, zorder=3, solid_capstyle="round", solid_joinstyle="round")
arrow((XMID + 9.0, LOOP_Y), (XMID - 9.0, LOOP_Y), INK, lw=3.0, mut=18)
arrow((LOOP_L, Y_IMG), (C1X, Y_IMG), BLUE, lw=3.0, mut=18)
arrow((LOOP_L, Y_AUD), (C1X, Y_AUD), RED, lw=3.0, mut=18)

# ================================================== canvas fit + titles =======
FIG_W = XMAX / UPI / (1.0 - LM - RM)
FIG_H = (YT - YB) / UPI + TITLE_IN + BOT_IN
fig.set_size_inches(FIG_W, FIG_H)
fig.subplots_adjust(left=LM, right=1.0 - RM,
                    top=1.0 - TITLE_IN / FIG_H, bottom=BOT_IN / FIG_H)

fig.suptitle("PGD: optimization over inputs with frozen weights", fontsize=F_TITLE,
             fontweight="bold", color=INK, y=1.0 - 0.11 / FIG_H)

print(f"canvas {FIG_W:.2f} x {FIG_H:.2f} in  "
      f"(data {XMAX:.1f} x {YT - YB:.1f} units @ {UPI:g} units/in);  "
      f"C1W = {C1W:.2f}  C2W = {C2W:.2f}  CO_W = {CO_W:.2f}  "
      f"C3W = {C3W:.2f}  C4W = {C4W:.2f}")
ps.save(fig, "fig5_pgd_schematic")
