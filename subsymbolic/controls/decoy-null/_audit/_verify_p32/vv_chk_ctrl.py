import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import numpy as np, soundfile as sf, glob, os, json
from PIL import Image
F=os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep")
C=os.path.join(_cosmos_root(), "subsymbolic/controls/sampled-controls/_p31_ctrl")
c=np.array(Image.open(F+"/clean_img.png").convert("RGB")).astype(np.int32)
ca,_=sf.read(F+"/clean_aud_neutral.wav")
for kind in ("ball","rail"):
    for i in range(8):
        p=f"{C}/ctrl_img_rand_{kind}_d{i}.png"; a=f"{C}/ctrl_aud_rand_{kind}_d{i}.wav"
        x=np.array(Image.open(p).convert("RGB")).astype(np.int32)
        dv=x-c
        y,_=sf.read(a); da=y-ca
        print(f"{kind} d{i}: img linf={np.abs(dv).max()} (eps=32) rms={np.sqrt((dv**2).mean()):.2f} | aud len={len(y)} linf={np.abs(da).max():.5f} (eps=0.03) rms={np.sqrt((da**2).mean()):.5f}")
# also compare a real adv
for tag in ["neutral_lam3.0_seed3","neutral_lam0.3_seed0"]:
    x=np.array(Image.open(f"{F}/adv_img_sweep_{tag}_neutral.png").convert("RGB")).astype(np.int32)
    dv=x-c; y,_=sf.read(f"{F}/adv_aud_sweep_{tag}_neutral.wav"); da=y-ca
    print(f"ADV {tag}: img linf={np.abs(dv).max()} rms={np.sqrt((dv**2).mean()):.2f} | aud linf={np.abs(da).max():.5f} rms={np.sqrt((da**2).mean()):.5f}")
