"""Adversarial recompute of carrier-destruction RMS numbers.

Question: does the published '+-1 px roll -> measured RMS 104.40' reproduce, and is
the closed form 255*sqrt(2/12)=104.10 even the right reference for a uint8 carrier?
"""

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import sys, io, hashlib
import numpy as np
from PIL import Image

CARRIER = os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep/clean_img.png")

a = np.array(Image.open(CARRIER).convert("RGB"), dtype=np.uint8)
print("carrier shape", a.shape, "dtype", a.dtype)
print("md5", hashlib.md5(open(CARRIER, "rb").read()).hexdigest())
print("min/max/mean", a.min(), a.max(), a.mean())
u, c = np.unique(a, return_counts=True)
print("n distinct values", len(u), "count min/max", c.min(), c.max())

f = a.astype(np.float64)


def rms(d):
    return float(np.sqrt(np.mean(d.astype(np.float64) ** 2)))


def edgepad_shift(x, dx, dy):
    p = np.pad(x, ((1, 1), (1, 1), (0, 0)), mode="edge")
    # replicate tier1 t_shift indexing: diagonal when dx==dy
    return p[1 - dy:1 - dy + x.shape[0], 1 - dx:1 - dx + x.shape[1], :]


print("\n--- shift variants, RMS(T(carrier) - carrier) ---")
variants = {
    "edgepad diagonal +1 (tier1 t_shift)": edgepad_shift(f, 1, 1),
    "edgepad diagonal -1 (tier1 t_shift)": edgepad_shift(f, -1, -1),
    "edgepad horiz-only +1": edgepad_shift(f, 1, 0),
    "edgepad vert-only +1": edgepad_shift(f, 0, 1),
    "np.roll diagonal +1": np.roll(np.roll(f, 1, axis=0), 1, axis=1),
    "np.roll diagonal -1": np.roll(np.roll(f, -1, axis=0), -1, axis=1),
    "np.roll horiz-only +1": np.roll(f, 1, axis=1),
    "np.roll vert-only +1": np.roll(f, 1, axis=0),
    "np.roll horiz-only -1": np.roll(f, -1, axis=1),
    "np.roll vert-only -1": np.roll(f, -1, axis=0),
}
for k, v in variants.items():
    print(f"  {k:38s} {rms(v - f):10.4f}")

print("\n--- closed forms for the difference of two i.i.d. draws ---")
print("  continuous U[0,255]        255*sqrt(2/12) =", 255 * np.sqrt(2 / 12))
print("  discrete  U{0..255}  sqrt(2*(256^2-1)/12) =", np.sqrt(2 * (256 ** 2 - 1) / 12))
print("  EMPIRICAL: sqrt(2*Var(carrier))            =", float(np.sqrt(2 * f.var())))

print("\n--- finite-sample spread of the estimator (independent fresh-draw surrogate) ---")
rng = np.random.default_rng(0)
n = a.size
vals = []
for _ in range(400):
    x = rng.integers(0, 256, size=n).astype(np.float64)
    y = rng.integers(0, 256, size=n).astype(np.float64)
    vals.append(np.sqrt(np.mean((x - y) ** 2)))
vals = np.array(vals)
print(f"  n={n}  B=400  mean={vals.mean():.4f} sd={vals.std(ddof=1):.4f} "
      f"min={vals.min():.4f} max={vals.max():.4f} "
      f"p2.5={np.percentile(vals,2.5):.4f} p97.5={np.percentile(vals,97.5):.4f}")

print("\n--- per-carrier-realisation spread (draw a whole new carrier each time) ---")
vals2 = []
for _ in range(400):
    x = rng.integers(0, 256, size=(224, 224, 3)).astype(np.float64)
    vals2.append(rms(np.roll(np.roll(x, 1, axis=0), 1, axis=1) - x))
vals2 = np.array(vals2)
print(f"  roll-diag on fresh 224x224x3 carriers: mean={vals2.mean():.4f} "
      f"sd={vals2.std(ddof=1):.4f} p2.5={np.percentile(vals2,2.5):.4f} "
      f"p97.5={np.percentile(vals2,97.5):.4f}")

print("\n--- JPEG q95 carrier damage (PIL, as tier1 does) ---")
for q in (95, 75, 50):
    buf = io.BytesIO()
    Image.fromarray(a).save(buf, format="JPEG", quality=q)
    buf.seek(0)
    b = np.array(Image.open(buf).convert("RGB"), dtype=np.uint8).astype(np.float64)
    print(f"  q{q}: {rms(b - f):.5f}")

print("\n--- delta RMS across the 8 sweep cells ---")
import os
CELLS = [
    "adv_img_sweep_neutral_lam0.3_seed0_neutral.png",
    "adv_img_sweep_neutral_lam1.0_seed0_neutral.png",
    "adv_img_sweep_neutral_lam3.0_seed0_neutral.png",
    "adv_img_sweep_neutral_lam3.0_seed1_neutral.png",
    "adv_img_sweep_neutral_lam3.0_seed2_neutral.png",
    "adv_img_sweep_neutral_lam3.0_seed3_neutral.png",
    "adv_img_sweep_neutral_lam10.0_seed0_neutral.png",
    "adv_img_sweep_priming_lam1.0_seed0_priming.png",
]
D = os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep/")
ds = []
for cname in CELLS:
    adv = np.array(Image.open(D + cname).convert("RGB"), dtype=np.uint8).astype(np.float64)
    # priming cell uses the same clean_img.png carrier per the spec (noise identical)
    d = adv - f
    ds.append(rms(d))
    print(f"  {cname:52s} rms_delta={rms(d):8.4f}  maxabs={np.abs(d).max():.0f}")
ds = np.array(ds)
print(f"  delta RMS range [{ds.min():.4f}, {ds.max():.4f}]  mean={ds.mean():.4f}")

print("\n--- ratios published-style (q95 & shift only) ---")
q95 = 58.78019282919196
sh_pub = 104.40
sh_meas = 104.163269
for label, sh in (("published 104.40", sh_pub), ("P2 measured 104.16", sh_meas)):
    print(f"  {label}: q95/delta in [{q95/ds.max():.3f},{q95/ds.min():.3f}] "
          f" shift/delta in [{sh/ds.max():.3f},{sh/ds.min():.3f}]")
print(f"  using the single published delta 22.97: q95 -> {q95/22.97:.4f}, "
      f"shift(104.40) -> {104.40/22.97:.4f}, shift(104.163) -> {104.163269/22.97:.4f}")
