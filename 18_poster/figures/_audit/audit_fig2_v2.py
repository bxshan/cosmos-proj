import runpy, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

runpy.run_path("fig2_objective_evolution.py", run_name="__audit__")
fig = plt.gcf()
fig.canvas.draw()
r = fig.canvas.get_renderer()
W, H = fig.get_size_inches()
print("figsize", W, H, "dpi", fig.dpi)
bad = []
for ax in fig.axes:
    for t in ax.texts + [ax.xaxis.label, ax.yaxis.label]:
        if not t.get_text():
            continue
        bb = t.get_window_extent(renderer=r).transformed(fig.transFigure.inverted())
        if bb.x0 < -0.002 or bb.x1 > 1.002 or bb.y0 < -0.002 or bb.y1 > 1.002:
            bad.append(("OUT", t.get_text()[:60].replace("\n", " | "),
                        round(bb.x0, 4), round(bb.x1, 4), round(bb.y0, 4), round(bb.y1, 4)))
for t in fig.texts:
    bb = t.get_window_extent(renderer=r).transformed(fig.transFigure.inverted())
    print("suptitle", repr(t.get_text()), round(bb.x0, 4), round(bb.x1, 4), round(bb.y0, 4), round(bb.y1, 4))

# footer vs xlabel collision, per panel
for i, ax in enumerate(fig.axes):
    xl = ax.xaxis.label
    xbb = xl.get_window_extent(renderer=r).transformed(fig.transFigure.inverted()) if xl.get_text() else None
    foot = [t for t in ax.texts if t.get_position()[1] < -0.1]
    for t in foot:
        bb = t.get_window_extent(renderer=r).transformed(fig.transFigure.inverted())
        print(f"panel{i} footer y0={bb.y0:.4f} y1={bb.y1:.4f} x0={bb.x0:.4f} x1={bb.x1:.4f} | "
              f"xlabel y0={xbb.y0:.4f} y1={xbb.y1:.4f}" if xbb else
              f"panel{i} footer y0={bb.y0:.4f} y1={bb.y1:.4f} x0={bb.x0:.4f} x1={bb.x1:.4f} | no xlabel")
        if xbb and bb.y1 > xbb.y0:
            bad.append(("COLLIDE-XLABEL", t.get_text()[:40]))
print("PROBLEMS:", bad if bad else "none")
