import sys, runpy, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import poster_style
poster_style.save = lambda *a, **k: None  # audit only: do not touch outputs

path = sys.argv[1]
runpy.run_path(path, run_name="__headcheck__")
fig = plt.gcf()
fig.canvas.draw()
r = fig.canvas.get_renderer()
inv = fig.transFigure.inverted()
print("--", path)
for i, ax in enumerate(fig.axes):
    heads = [t for t in ax.texts if t.get_position()[1] > 1.0]
    heads.sort(key=lambda t: -t.get_position()[1])
    bbs = [t.get_window_extent(renderer=r).transformed(inv) for t in heads]
    for t, b in zip(heads, bbs):
        print(f"  p{i} y={t.get_position()[1]:.3f} {t.get_text()[:34]!r:40} "
              f"x[{b.x0:.4f},{b.x1:.4f}] y[{b.y0:.4f},{b.y1:.4f}]")
    if len(bbs) == 2:
        gap = bbs[0].y0 - bbs[1].y1
        print(f"  p{i} title-bottom minus formula-top = {gap:+.4f}"
              + ("   <-- OVERLAP" if gap < 0 else ""))
        if bbs[0].x1 > 1.0 or bbs[0].x0 < 0.0:
            print(f"  p{i} TITLE OFF-CANVAS x[{bbs[0].x0:.4f},{bbs[0].x1:.4f}]")
        if bbs[1].x1 > 1.0 or bbs[1].x0 < 0.0:
            print(f"  p{i} FORMULA OFF-CANVAS x[{bbs[1].x0:.4f},{bbs[1].x1:.4f}]")
