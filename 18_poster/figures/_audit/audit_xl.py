import runpy, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

runpy.run_path("fig2_objective_evolution.py", run_name="__audit__")
fig = plt.gcf()
fig.canvas.draw()
r = fig.canvas.get_renderer()
inv = fig.transFigure.inverted()
for i, ax in enumerate(fig.axes):
    xl = ax.xaxis.label
    if not xl.get_text():
        continue
    b = xl.get_window_extent(renderer=r).transformed(inv)
    print(i, "xlabel", repr(xl.get_text()), round(b.x0, 4), round(b.x1, 4), round(b.y0, 4), round(b.y1, 4))
    for t in ax.texts:
        if t.get_position()[1] < -0.1:
            f = t.get_window_extent(renderer=r).transformed(inv)
            print("   footer x", round(f.x0, 4), round(f.x1, 4), "y", round(f.y0, 4), round(f.y1, 4),
                  "-> x-overlap", not (f.x1 < b.x0 or f.x0 > b.x1))
