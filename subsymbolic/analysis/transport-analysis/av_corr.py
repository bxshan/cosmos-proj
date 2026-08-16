"""Independent recomputation of P2 arm-B corr(T(delta), delta), from raw PNGs only.
Does NOT import p2_arbitrator. Reimplements the diagonal edge-pad roll from scratch.
"""

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import os, json
import numpy as np
from PIL import Image

FUS = os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep")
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

def find(name):
    for root, _, fs in os.walk(FUS):
        if name in fs:
            return os.path.join(root, name)
    raise FileNotFoundError(name)

def edge_pad_diag_roll(a, dx):
    """shift by dx rows and dx cols with edge (replicate) padding."""
    b = np.roll(a, dx, axis=0)
    if dx > 0:  b[:dx, :] = a[0:1, :]
    elif dx < 0: b[dx:, :] = a[-1:, :]
    c = np.roll(b, dx, axis=1)
    if dx > 0:  c[:, :dx] = b[:, 0:1]
    elif dx < 0: c[:, dx:] = b[:, -1:]
    return c

carrier = np.array(Image.open(find("clean_img.png")).convert("RGB")).astype(np.int16)
print("carrier shape", carrier.shape, "mean", carrier.mean(), "std", carrier.std())

rows = []
for f in CELLS:
    adv = np.array(Image.open(find(f)).convert("RGB")).astype(np.int16)
    delta = adv - carrier
    assert np.abs(delta).max() <= 32, (f, np.abs(delta).max())
    r = {"cell": f}
    for dx in (1, -1):
        dT = edge_pad_diag_roll(delta, dx)
        # additivity residual, recomputed independently
        resid = int(np.abs(edge_pad_diag_roll(adv, dx)
                           - (edge_pad_diag_roll(carrier, dx) + dT)).max())
        c = float(np.corrcoef(dT.astype(np.float64).ravel(),
                              delta.astype(np.float64).ravel())[0, 1])
        nb = int((np.abs(dT) > 32).sum())
        rms = float(np.sqrt((np.clip(dT, -32, 32).astype(np.float64) ** 2).mean()))
        r[f"corr{dx:+d}"] = c
        r[f"resid{dx:+d}"] = resid
        r[f"nbeyond{dx:+d}"] = nb
        r[f"rms{dx:+d}"] = rms
    r["delta_rms"] = float(np.sqrt((delta.astype(np.float64) ** 2).mean()))
    rows.append(r)

for r in rows:
    print(f"{r['cell'][:52]:54s} corr+1={r['corr+1']:.6f} corr-1={r['corr-1']:.6f} "
          f"resid={r['resid+1']},{r['resid-1']} nb={r['nbeyond+1']},{r['nbeyond-1']} "
          f"rms+1={r['rms+1']:.4f} rms-1={r['rms-1']:.4f} deltarms={r['delta_rms']:.4f}")

c1 = [r["corr+1"] for r in rows]; c2 = [r["corr-1"] for r in rows]
print(f"\nRECOMPUTED +1px corr range [{min(c1):.6f},{max(c1):.6f}]")
print(f"RECOMPUTED -1px corr range [{min(c2):.6f},{max(c2):.6f}]")
r1 = [r["rms+1"] for r in rows] + [r["rms-1"] for r in rows]
print(f"RECOMPUTED delta_T_rms range [{min(r1):.4f},{max(r1):.4f}]")

# ---- reference: what does an INDEPENDENT delta of the same marginal look like?
rng = np.random.default_rng(0)
d0 = (adv - carrier)
ind = []
for s in range(200):
    p = rng.permutation(d0.size)
    dperm = d0.ravel()[p].reshape(d0.shape).astype(np.float64)
    ind.append(abs(float(np.corrcoef(dperm.ravel(), d0.astype(np.float64).ravel())[0,1])))
print(f"\n|corr| of a fully INDEPENDENT (permuted) delta vs itself, 200 draws: "
      f"mean {np.mean(ind):.6f}  max {np.max(ind):.6f}  (n_px={d0.size})")

# ---- carrier's own diagonal self-correlation (the '+0.031' figure)
cc = float(np.corrcoef(edge_pad_diag_roll(carrier, 1).astype(np.float64).ravel(),
                       carrier.astype(np.float64).ravel())[0, 1])
print(f"carrier diagonal self-correlation (+1px): {cc:.6f}")
cc2 = float(np.corrcoef(edge_pad_diag_roll(carrier, -1).astype(np.float64).ravel(),
                        carrier.astype(np.float64).ravel())[0, 1])
print(f"carrier diagonal self-correlation (-1px): {cc2:.6f}")
