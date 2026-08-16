"""Independent recompute of P3.1 control realized audio deltas from RAW files on disk.
Read-only. Writes nothing."""
import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import glob, os, math, json
import numpy as np
import soundfile as sf
import librosa
from PIL import Image

CTRL = os.path.join(_cosmos_root(), "subsymbolic/controls/sampled-controls/_p31_ctrl")
CLEAN_AUD = os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep/clean_aud_neutral.wav")
CLEAN_IMG = os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep/clean_img.png")
EPS_LSB = 0.03 * 32768.0

wav, sr = librosa.load(CLEAN_AUD, sr=16000, mono=True)
car = np.rint(wav.astype(np.float64) * 32768.0).astype(np.int64)
print("carrier n=%d sr=%d  on-lattice check max|wav*32768 - rint| = %.3e"
      % (car.shape[0], sr, np.abs(wav.astype(np.float64)*32768.0 - car).max()))
img_u8 = np.array(Image.open(CLEAN_IMG).convert("RGB"), dtype=np.uint8)

files = sorted(glob.glob(os.path.join(CTRL, "ctrl_aud_rand_*.wav")))
print("n wav files:", len(files))
imgs = sorted(glob.glob(os.path.join(CTRL, "ctrl_img_rand_*.png")))
print("n png files:", len(imgs))

rows = []
for f in files:
    x, _ = sf.read(f, dtype="int16")
    d = x.astype(np.int64) - car
    n_beyond = int((np.abs(d) > EPS_LSB).sum())
    vals, cnts = np.unique(d, return_counts=True)
    # distribution at the extremes
    n_m984 = int(cnts[vals == -984].sum()) if (-984 in vals) else 0
    n_p984 = int(cnts[vals == 984].sum()) if (984 in vals) else 0
    n_m983 = int(cnts[vals == -983].sum()) if (-983 in vals) else 0
    n_p983 = int(cnts[vals == 983].sum()) if (983 in vals) else 0
    rows.append((os.path.basename(f), d))
    print("%-28s n=%d min=%5d max=%5d maxabs=%4d rms=%9.4f meanabs=%9.4f "
          "nbey=%6d | #(-984)=%6d #(+984)=%6d #(-983)=%6d #(+983)=%6d"
          % (os.path.basename(f), d.shape[0], d.min(), d.max(), np.abs(d).max(),
             math.sqrt((d.astype(float)**2).mean()), np.abs(d).mean(),
             n_beyond, n_m984, n_p984, n_m983, n_p983))

print()
print("=== RAIL arm: is n_beyond == count of negative-sign coordinates? ===")
tot = []
for name, d in rows:
    if "rail" not in name:
        continue
    n_neg = int((d < 0).sum())
    n_bey = int((np.abs(d) > EPS_LSB).sum())
    tot.append(n_bey)
    print("%-28s n_neg=%6d n_beyond=%6d  equal=%s   frac_neg=%.5f"
          % (name, n_neg, n_bey, n_neg == n_bey, n_neg / float(d.shape[0])))
tot = np.array(tot, dtype=float)
N = 40900
print("rail n_beyond: min=%d max=%d mean=%.1f  | Binom(40900,0.5): mean=%.1f sd=%.1f"
      % (tot.min(), tot.max(), tot.mean(), N*0.5, math.sqrt(N*0.25)))
z = (tot.mean() - N*0.5) / (math.sqrt(N*0.25)/math.sqrt(len(tot)))
print("  z of arm mean vs 0.5 = %.3f (n=%d files)" % (z, len(tot)))

print()
print("=== BALL arm: does the floor predict the observed n_beyond? ===")
# a uniform delta in (-983.04,+983.04) LSB lands beyond nominal eps only if it
# falls in [-983.04, -983) -> width 0.04 of a 1966.08-wide support
p = 0.04 / (2 * EPS_LSB)
print("predicted P(sample beyond eps) = 0.04/%.2f = %.4e ; expected per file = %.3f"
      % (2 * EPS_LSB, p, p * N))
obs = [int((np.abs(d) > EPS_LSB).sum()) for name, d in rows if "ball" in name]
print("observed per file:", obs, " total=%d over %d files; expected total=%.2f"
      % (sum(obs), len(obs), p * N * len(obs)))
# Poisson two-sided-ish check
lam = p * N * len(obs)
from math import exp, factorial
k = sum(obs)
cdf = sum(exp(-lam) * lam**i / factorial(i) for i in range(0, k + 1))
print("  Poisson(lam=%.3f) P(X<=%d) = %.4f" % (lam, k, cdf))

print()
print("=== IMAGE controls ===")
for f in imgs:
    b = np.array(Image.open(f).convert("RGB"), dtype=np.uint8)
    d = b.astype(np.int32) - img_u8.astype(np.int32)
    print("%-28s min=%4d max=%4d maxabs=%3d within32=%s rms=%.4f frac_at_32=%.5f"
          % (os.path.basename(f), d.min(), d.max(), np.abs(d).max(),
             bool(np.abs(d).max() <= 32), math.sqrt((d.astype(float)**2).mean()),
             float((np.abs(d) == 32).mean())))
