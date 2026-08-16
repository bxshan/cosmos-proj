#!/usr/bin/env python
"""ADVERSARIAL RE-CHECK of the P2 arm-B correlation-inversion claim.

Read-only. Zero GPU. Recomputes corr(shift(delta, v), delta) for the DIAGONAL
roll actually used by tier1_gpu.t_shift AND for the axis-aligned rolls that the
prereg's own wording ("the +-1 px integer edge-pad roll") equally admits.
Writes nothing outside stdout.
"""

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json
import os

import numpy as np
from PIL import Image

ROOT = _cosmos_root()
FUS = os.path.join(ROOT, "subsymbolic/experiments/fusion-pgd-sweep")


def edge_roll(a, dr, dc):
    """Same edge-pad-then-slice construction as tier1_gpu.t_shift:184-185,
    generalised to independent row/col offsets. (dr,dc)=(+1,+1) reproduces
    t_shift(dx=+1) exactly."""
    p = np.pad(a, ((1, 1), (1, 1), (0, 0)), mode="edge")
    return p[1 - dr:1 - dr + a.shape[0], 1 - dc:1 - dc + a.shape[1]]


def corr(x, y):
    x = x.astype(np.float64).ravel()
    y = y.astype(np.float64).ravel()
    return float(np.corrcoef(x, y)[0, 1])


def load(p):
    return np.asarray(Image.open(p).convert("RGB")).astype(np.int16)


d = json.load(open(os.path.join(ROOT, "subsymbolic/experiments/arbitrator-run/p2_arbitrator.json")))
carrier_cache = {}
VECS = [("diag_+1+1", 1, 1), ("diag_-1-1", -1, -1),
        ("horiz_0+1", 0, 1), ("horiz_0-1", 0, -1),
        ("vert_+1_0", 1, 0), ("vert_-1_0", -1, 0),
        ("antidiag_+1-1", 1, -1), ("antidiag_-1+1", -1, 1)]

rows = []
print(f"{'cell':24s} " + " ".join(f"{n:>13s}" for n, _, _ in VECS))
for c in d["cells"]:
    adv = load(os.path.join(FUS, c["adv_img"]))
    if c["clean_img"] not in carrier_cache:
        carrier_cache[c["clean_img"]] = load(os.path.join(FUS, c["clean_img"]))
    car = carrier_cache[c["clean_img"]]
    delta = adv - car
    vals = []
    for name, dr, dc in VECS:
        dT = edge_roll(delta, dr, dc)
        vals.append(corr(dT, delta))
    rows.append(vals)
    print(f"{c['cell']:24s} " + " ".join(f"{v:13.5f}" for v in vals))

A = np.array(rows)
print()
print(f"{'MIN':24s} " + " ".join(f"{v:13.5f}" for v in A.min(0)))
print(f"{'MAX':24s} " + " ".join(f"{v:13.5f}" for v in A.max(0)))
print(f"{'MEAN':24s} " + " ".join(f"{v:13.5f}" for v in A.mean(0)))

# carrier's own shift autocorrelation, for reference
car = carrier_cache[d["cells"][0]["clean_img"]]
print("\ncarrier self-corr by shift:")
for name, dr, dc in VECS:
    print(f"  {name:14s} {corr(edge_roll(car, dr, dc), car):+.6f}")

# Does an axis-aligned roll stay inside the eps ball / preserve norms?
print("\nnorm/eps checks on the axis-aligned roll (cell 0):")
adv = load(os.path.join(FUS, d["cells"][0]["adv_img"]))
delta = adv - car
for name, dr, dc in VECS:
    dT = edge_roll(delta, dr, dc)
    resid = int(np.abs(edge_roll(adv, dr, dc)
                       - (edge_roll(car, dr, dc) + dT)).max())
    print(f"  {name:14s} rms={np.sqrt((dT.astype(np.float64)**2).mean()):7.4f} "
          f"maxabs={int(np.abs(dT).max()):3d} "
          f"n_beyond_eps32={int((np.abs(dT) > 32).sum()):d} "
          f"additivity_resid={resid}")
print(f"  original delta rms={np.sqrt((delta.astype(np.float64)**2).mean()):7.4f} "
      f"maxabs={int(np.abs(delta).max())}")
