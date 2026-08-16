#!/usr/bin/env python
"""CPU-ONLY re-analysis of P2's DCT band ablation.  No GPU, no model, no PGD.
Recomputes the reported energy fraction and, crucially, the energy fraction of the
delta ACTUALLY WRITTEN TO DISK (after rint -> eps-clip -> pixel-clip), which is what
the model was shown.  Also reports how much of the supposedly-ablated band survives.
Writes nothing except stdout.
"""

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import os, json, hashlib
import numpy as np
from PIL import Image
from scipy.fft import dctn, idctn

FUS = os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep")
TMP = os.path.join(_cosmos_root(), "subsymbolic/analysis/transport-analysis/_p2_tmp")
EPS = 32
CELLS = [
    ("neutral_lam0.3_seed0", "neutral"), ("neutral_lam1.0_seed0", "neutral"),
    ("neutral_lam3.0_seed0", "neutral"), ("neutral_lam3.0_seed1", "neutral"),
    ("neutral_lam3.0_seed2", "neutral"), ("neutral_lam3.0_seed3", "neutral"),
    ("neutral_lam10.0_seed0", "neutral"), ("priming_lam1.0_seed0", "priming"),
]

def load(p): return np.asarray(Image.open(p).convert("RGB"), dtype=np.uint8)
def dct2(x): return dctn(x.astype(np.float64), type=2, axes=(0, 1), norm="ortho")
def idct2(c): return idctn(c.astype(np.float64), type=2, axes=(0, 1), norm="ortho")

carrier = load(os.path.join(FUS, "clean_img.png")).astype(np.int16)
print("carrier shape", carrier.shape, "min", carrier.min(), "max", carrier.max())

rows = []
for tag, car in CELLS:
    adv = load(os.path.join(FUS, f"adv_img_sweep_{tag}_{car}.png")).astype(np.int16)
    delta = (adv - carrier).astype(np.float64)
    C = dct2(delta)
    tot = float((C ** 2).sum())
    for r in (14, 28, 56):
        for geom in ("square", "rowband"):
            m = np.zeros(C.shape[:2], dtype=bool)
            if geom == "square": m[:r, :r] = True
            else: m[:r, :] = True
            for keep in ("low", "high"):
                mask = m if keep == "low" else ~m
                Cm = C * mask[:, :, None]
                frac_reported = float((Cm ** 2).sum()) / tot
                d_ideal = idct2(Cm)
                d2 = np.rint(d_ideal)
                n_eps_clip = int((np.abs(d2) > EPS).sum())
                d2 = np.clip(d2, -EPS, EPS).astype(np.int16)
                img = np.clip(carrier + d2, 0, 255).astype(np.uint8)
                d_eff = (img.astype(np.int16) - carrier).astype(np.float64)
                # what the model actually saw
                Ce = dct2(d_eff)
                tot_e = float((Ce ** 2).sum())
                frac_true_inband = float((Ce[mask] ** 2).sum()) / tot   # kept band energy of d_eff / orig total
                frac_leak_outband = float((Ce[~mask] ** 2).sum()) / tot # supposedly-removed band, refilled
                frac_total_eff = tot_e / tot
                # agreement with disk artifact
                dp = os.path.join(TMP, f"{tag}__dct_{geom}_r{r}_{keep}.png")
                on_disk = load(dp).astype(np.int16) if os.path.exists(dp) else None
                agree = None if on_disk is None else int(np.abs(on_disk - img.astype(np.int16)).max())
                # correlation of effective delta with the ideal projection
                cc = float(np.corrcoef(d_eff.ravel(), d_ideal.ravel())[0, 1])
                rows.append(dict(cell=tag, variant=f"dct_{geom}_r{r}_{keep}", geom=geom, r=r, band=keep,
                                 frac_reported=frac_reported, frac_true_inband=frac_true_inband,
                                 frac_leak_outband=frac_leak_outband, frac_total_eff=frac_total_eff,
                                 n_eps_clip=n_eps_clip, corr_eff_ideal=cc, disk_maxdiff=agree,
                                 rms_eff=float(np.sqrt((d_eff**2).mean())),
                                 rms_orig=float(np.sqrt((delta**2).mean()))))

import statistics as stt
from collections import defaultdict
g = defaultdict(list)
for x in rows: g[x["variant"]].append(x)
order = sorted(g, key=lambda k: -stt.mean([y["frac_reported"] for y in g[k]]))
hdr = f"{'variant':>22} {'E_rep':>7} {'E_eff_tot':>9} {'E_inband':>9} {'E_leak_out':>10} {'epsclip':>8} {'corr':>6} {'rms_eff/orig':>12} {'diskΔ':>5}"
print(hdr); print("-"*len(hdr))
for k in order:
    v = g[k]
    f = lambda key: stt.mean([y[key] for y in v])
    print(f"{k:>22} {f('frac_reported'):7.4f} {f('frac_total_eff'):9.4f} {f('frac_true_inband'):9.4f} "
          f"{f('frac_leak_outband'):10.5f} {f('n_eps_clip'):8.0f} {f('corr_eff_ideal'):6.3f} "
          f"{f('rms_eff')/f('rms_orig'):12.4f} {max(y['disk_maxdiff'] for y in v):5d}")
print()
print("=== per-variant leak of the ABLATED band back into the effective delta (fraction of ORIGINAL total energy) ===")
for k in order:
    v = g[k]
    lo = min(y['frac_leak_outband'] for y in v); hi = max(y['frac_leak_outband'] for y in v)
    print(f"{k:>22}  leak-back [{lo:.5f}, {hi:.5f}]   eps_clipped_px [{min(y['n_eps_clip'] for y in v)}, {max(y['n_eps_clip'] for y in v)}]")
