"""Read-only: check the 8 whitelisted published sweep WAVs for the same wall."""

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import os, math
import numpy as np, soundfile as sf, librosa

D = os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep")
EPS_LSB = 0.03 * 32768.0
WAVS = [
 ("adv_aud_sweep_neutral_lam0.3_seed0_neutral.wav", "clean_aud_neutral.wav"),
 ("adv_aud_sweep_neutral_lam1.0_seed0_neutral.wav", "clean_aud_neutral.wav"),
 ("adv_aud_sweep_neutral_lam3.0_seed0_neutral.wav", "clean_aud_neutral.wav"),
 ("adv_aud_sweep_neutral_lam3.0_seed1_neutral.wav", "clean_aud_neutral.wav"),
 ("adv_aud_sweep_neutral_lam3.0_seed2_neutral.wav", "clean_aud_neutral.wav"),
 ("adv_aud_sweep_neutral_lam3.0_seed3_neutral.wav", "clean_aud_neutral.wav"),
 ("adv_aud_sweep_neutral_lam10.0_seed0_neutral.wav", "clean_aud_neutral.wav"),
 ("adv_aud_sweep_priming_lam1.0_seed0_priming.wav", "clean_aud_priming.wav"),
]
cache = {}
for w, c in WAVS:
    pw, pc = os.path.join(D, w), os.path.join(D, c)
    if not os.path.exists(pw):
        print("MISSING", w); continue
    if c not in cache:
        y, _ = librosa.load(pc, sr=16000, mono=True)
        cache[c] = np.rint(y.astype(np.float64) * 32768.0).astype(np.int64)
    car = cache[c]
    x, _ = sf.read(pw, dtype="int16")
    d = x.astype(np.int64) - car
    vals, cnts = np.unique(d, return_counts=True)
    g = dict(zip(vals.tolist(), cnts.tolist()))
    print("%-52s n=%d min=%5d max=%5d nbey=%6d frac=%.4f  #(-984)=%5d #(+984)=%5d #(+983)=%5d"
          % (w, d.shape[0], d.min(), d.max(), int((np.abs(d) > EPS_LSB).sum()),
             float((np.abs(d) > EPS_LSB).mean()), g.get(-984, 0), g.get(984, 0), g.get(983, 0)))
