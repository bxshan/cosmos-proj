
def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import os, numpy as np
from PIL import Image
FUS = os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep")
def find(n):
    for r,_,fs in os.walk(FUS):
        if n in fs: return os.path.join(r,n)
    raise FileNotFoundError(n)
a = np.array(Image.open(find("clean_img.png")).convert("RGB")).astype(np.float64)
def tshift(x, dx):
    p = np.pad(x, ((1,1),(1,1),(0,0)), mode="edge")
    return p[1-dx:1-dx+x.shape[0], 1-dx:1-dx+x.shape[1]]
for dx in (1,-1):
    d = tshift(a,dx)-a
    print(f"diag edge-pad dx={dx:+d}: RMS {np.sqrt((d**2).mean()):.4f}  corr {np.corrcoef(tshift(a,dx).ravel(),a.ravel())[0,1]:.6f}")
# axis-only variants
def roll_pad(x, dr, dc):
    p = np.pad(x, ((1,1),(1,1),(0,0)), mode="edge")
    return p[1-dr:1-dr+x.shape[0], 1-dc:1-dc+x.shape[1]]
for (dr,dc) in [(1,0),(0,1),(1,1),(1,-1)]:
    d = roll_pad(a,dr,dc)-a
    print(f"({dr:+d},{dc:+d}): carrier RMS {np.sqrt((d**2).mean()):.4f} corr {np.corrcoef(roll_pad(a,dr,dc).ravel(),a.ravel())[0,1]:.6f}")
print("closed form 255*sqrt(2/12) =", 255*np.sqrt(2/12))
# delta shift-correlations, all 8 neighbours, lam3.0 seed0
adv = np.array(Image.open(find("adv_img_sweep_neutral_lam3.0_seed0_neutral.png")).convert("RGB")).astype(np.float64)
dl = adv - a
print("\ndelta lam3.0_seed0 shift self-correlation (edge-pad):")
rs=[]
for dr in (-1,0,1):
    for dc in (-1,0,1):
        if dr==0 and dc==0: continue
        r=np.corrcoef(roll_pad(dl,dr,dc).ravel(), dl.ravel())[0,1]; rs.append(r)
        print(f"  ({dr:+d},{dc:+d}) {r:+.4f}")
print("  mean over 8 =", np.mean(rs))
