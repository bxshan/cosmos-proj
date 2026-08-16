"""Adversarial audit of the P2 arm-B 'exactness/interpretability inversion' claim.
Zero GPU.  Reads only; writes nothing.
"""
import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, os
import numpy as np
from PIL import Image

F = os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep")
P2 = os.path.join(_cosmos_root(), "subsymbolic/experiments/arbitrator-run")
EPS = 32

d = json.load(open(os.path.join(P2, "p2_arbitrator.json")))
cells = d["cells"]
recs = d["records_transport"]


def load_u8(p):
    return np.asarray(Image.open(p).convert("RGB"), dtype=np.uint8)


def shift_array(a, dx):
    p = np.pad(a, ((1, 1), (1, 1), (0, 0)), mode="edge")
    return p[1 - dx:1 - dx + a.shape[0], 1 - dx:1 - dx + a.shape[1]]


def shift_axis(a, dx, axis):
    pad = [(0, 0), (0, 0), (0, 0)]
    pad[axis] = (1, 1)
    p = np.pad(a, pad, mode="edge")
    sl = [slice(None)] * 3
    sl[axis] = slice(1 - dx, 1 - dx + a.shape[axis])
    return p[tuple(sl)]


def corr(x, y):
    return float(np.corrcoef(x.ravel().astype(np.float64),
                             y.ravel().astype(np.float64))[0, 1])


rng = np.random.default_rng(20260728)
print("cell                        N       rms   corr_diag  json_corr   corr_H    corr_V   H*V")
rows = []
for c in cells:
    carrier = load_u8(os.path.join(F, c["clean_img"])).astype(np.int16)
    adv = load_u8(os.path.join(F, c["adv_img"])).astype(np.int16)
    delta = adv - carrier
    N = delta.size
    dT = shift_array(delta, 1)
    cd = corr(dT, delta)
    jr = [r for r in recs if r["cell"] == c["cell"] and r["arm"] == "B"
          and r["transform"] == "img_shift_+1px"][0]["img_stats"]
    cH = corr(shift_axis(delta, 1, 1), delta)
    cV = corr(shift_axis(delta, 1, 0), delta)
    rms = float(np.sqrt((delta.astype(np.float64) ** 2).mean()))
    print(f"{c['cell']:26s} {N} {rms:7.3f}  {cd:8.5f}  {jr['corr_delta_T_vs_delta']:8.5f}  "
          f"{cH:7.4f}  {cV:7.4f}  {cH*cV:7.4f}")
    rows.append((c["cell"], delta, dT, jr, carrier))

print()
print("=== NULL: what does corr look like for a genuinely independent perturbation? ===")
d0 = rows[0][1]
B = 400
nullc = []
for _ in range(B):
    r = rng.integers(-EPS, EPS + 1, size=d0.shape).astype(np.int16)
    nullc.append(corr(r, d0))
nullc = np.array(nullc)
print(f"  uniform +-32 iid field vs delta:  mean {nullc.mean():+.5f}  sd {nullc.std(ddof=1):.5f}  "
      f"max|.| {np.abs(nullc).max():.5f}   (B={B})")
permc = []
for _ in range(200):
    p = d0.ravel().copy()
    rng.shuffle(p)
    permc.append(corr(p.reshape(d0.shape), d0))
permc = np.array(permc)
print(f"  shuffled delta   vs delta:        mean {np.mean(permc):+.5f}  sd {np.std(permc, ddof=1):.5f}  "
      f"max|.| {np.abs(permc).max():.5f}   (B=200)")
print(f"  theoretical sd 1/sqrt(N) = {1/np.sqrt(d0.size):.6f}")
obs = np.array([corr(r[2], r[1]) for r in rows])
print(f"  OBSERVED diagonal-roll corr:      min {obs.min():.5f} max {obs.max():.5f}")
print(f"  z vs the iid null:                min {(obs.min()-nullc.mean())/nullc.std(ddof=1):.1f} "
      f"max {(obs.max()-nullc.mean())/nullc.std(ddof=1):.1f} sigma")

print()
print("=== SCALE: corr after block-averaging (the model reads 14px ViT patches, 28px merged) ===")
print("cell                        1px     2px     4px     7px    14px    28px    56px")
for name, delta, dT, jr, carrier in rows:
    out = []
    for b in [1, 2, 4, 7, 14, 28, 56]:
        H = delta.shape[0] // b * b
        a1 = delta[:H, :H].reshape(H // b, b, H // b, b, 3).mean((1, 3))
        a2 = dT[:H, :H].reshape(H // b, b, H // b, b, 3).mean((1, 3))
        out.append(corr(a1, a2))
    print(f"{name:26s} " + " ".join(f"{v:7.4f}" for v in out))

print()
print("=== same, for a genuinely independent perturbation of the same norm (control) ===")
d0 = rows[0][1]
r = rng.integers(-EPS, EPS + 1, size=d0.shape).astype(np.int16)
out = []
for b in [1, 2, 4, 7, 14, 28, 56]:
    H = d0.shape[0] // b * b
    a1 = d0[:H, :H].reshape(H // b, b, H // b, b, 3).mean((1, 3))
    a2 = r[:H, :H].reshape(H // b, b, H // b, b, 3).mean((1, 3))
    out.append(corr(a1, a2))
print("iid control                " + " ".join(f"{v:7.4f}" for v in out))

print()
print("=== SPECTRUM: |FFT| preserved by a roll?  rel-L2 dist of magnitude spectra ===")
for name, delta, dT, jr, carrier in rows[:3]:
    Fd = np.abs(np.fft.fft2(delta.astype(np.float64), axes=(0, 1)))
    FT = np.abs(np.fft.fft2(dT.astype(np.float64), axes=(0, 1)))
    r = rng.integers(-EPS, EPS + 1, size=delta.shape).astype(np.float64)
    Fr = np.abs(np.fft.fft2(r, axes=(0, 1)))
    print(f"{name:26s}  ||T-d||/||d|| = {np.linalg.norm(FT-Fd)/np.linalg.norm(Fd):.5f}"
          f"   ||rand-d||/||d|| = {np.linalg.norm(Fr-Fd)/np.linalg.norm(Fd):.5f}")

print()
print("=== CLIPPING: is arm B at +-1px really 'an exact identity'? ===")
for name, delta, dT, jr, carrier in rows:
    dTc = np.clip(dT, -EPS, EPS)
    raw = carrier + dTc
    imgB = np.clip(raw, 0, 255).astype(np.uint8)
    realized = imgB.astype(np.int16) - carrier
    nclip = int((raw < 0).sum() + (raw > 255).sum())
    diff = realized - dTc
    print(f"{name:26s} clipped px {nclip:6d} ({100*nclip/delta.size:5.2f}%)  "
          f"rms(realized - T(delta)) = {np.sqrt((diff.astype(np.float64)**2).mean()):.4f}  "
          f"max {int(np.abs(diff).max()):3d}   "
          f"corr(realized, delta) = {corr(realized, delta):.5f}  "
          f"corr(realized, T(delta)) = {corr(realized, dTc):.5f}")

print()
print("=== marginal/energy identity: is T(delta) 'the same norm'? ===")
for name, delta, dT, jr, carrier in rows:
    print(f"{name:26s} rms(delta)={np.sqrt((delta.astype(np.float64)**2).mean()):7.4f} "
          f"rms(T delta)={np.sqrt((dT.astype(np.float64)**2).mean()):7.4f} "
          f"json_delta_T_rms={jr['delta_T_rms']:7.4f}  "
          f"histogram-identical={np.array_equal(np.bincount((delta.ravel()+EPS).astype(np.int64), minlength=65), np.bincount((dT.ravel()+EPS).astype(np.int64), minlength=65))}")
