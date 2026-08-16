import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import numpy as np, soundfile as sf, os
from PIL import Image
D=os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep")
def rms(x): return float(np.sqrt(np.mean(np.asarray(x,dtype=np.float64)**2)))
clean=np.asarray(Image.open(os.path.join(D,"clean_img.png")).convert("RGB"),dtype=np.float64)
print("clean_img shape",clean.shape,"mean",clean.mean(),"std",clean.std())
cells=["neutral_lam3.0_seed0","neutral_lam3.0_seed3","neutral_lam1.0_seed0"]
print("\n=== IMAGE: relative severity of each transform vs the delta")
for c in cells:
    adv=np.asarray(Image.open(os.path.join(D,f"adv_img_sweep_{c}_neutral.png")).convert("RGB"),dtype=np.float64)
    delta=adv-clean
    print(" %s: delta Linf=%.1f/255 (%.4f) delta RMS=%.2f/255 (%.4f)" % (c,np.abs(delta).max(),np.abs(delta).max()/255,rms(delta),rms(delta)/255))
    for suf,fn in [("q95",f"{c.replace('neutral_','')}_q95.jpg"),("q75",f"{c.replace('neutral_','')}_q75.jpg"),
                   ("q50",f"{c.replace('neutral_','')}_q50.jpg"),("rs160",f"{c.replace('neutral_','')}_rs160.png"),
                   ("sp1",f"{c.replace('neutral_','')}_sp1.png"),("sm1",f"{c.replace('neutral_','')}_sm1.png")]:
        p=os.path.join(D,fn)
        if not os.path.exists(p): print("      MISSING",fn); continue
        t=np.asarray(Image.open(p).convert("RGB"),dtype=np.float64)
        dt=t-adv
        # also: how much does the same transform move the CLEAN carrier?
        print("      %-6s transform-induced RMS=%.2f/255 (=%.2fx the delta RMS)  Linf=%.0f" % (suf,rms(dt),rms(dt)/rms(delta),np.abs(dt).max()))
print("\n=== same transforms applied to the CLEAN CARRIER (reference-destruction magnitude)")
import io
for suf,q in [("q95",95),("q75",75),("q50",50)]:
    buf=io.BytesIO(); Image.fromarray(clean.astype(np.uint8)).save(buf,format="JPEG",quality=q)
    r=np.asarray(Image.open(buf).convert("RGB"),dtype=np.float64)
    print("  carrier %s: RMS=%.2f/255" % (suf,rms(r-clean)))
for name,sh in [("roll+1",1),("roll-1",-1)]:
    r=np.roll(clean,sh,axis=1)
    print("  carrier %s: RMS=%.2f/255" % (name,rms(r-clean)))
print("\n=== AUDIO: relative severity")
for c in cells:
    cn = "clean_aud_neutral.wav"
    ca,sr=sf.read(os.path.join(D,cn)); aa,_=sf.read(os.path.join(D,f"adv_aud_sweep_{c}_neutral.wav"))
    n=min(len(ca),len(aa)); ca=ca[:n]; aa=aa[:n]
    dl=aa-ca
    print(" %s sr=%d n=%d carrier RMS=%.6f delta RMS=%.6f delta Linf=%.6f  SNR=%.3f dB" %
          (c,sr,n,rms(ca),rms(dl),np.abs(dl).max(),20*np.log10(rms(ca)/rms(dl))))
    for suf in ["q8","n30","rs8k"]:
        p=os.path.join(D,f"{c.replace('neutral_','')}_{suf}.wav")
        if not os.path.exists(p): print("      MISSING",p); continue
        t,_=sf.read(p); m=min(len(t),len(aa)); dt=t[:m]-aa[:m]
        print("      %-5s transform-induced RMS=%.6f (=%.3fx the delta RMS) Linf=%.6f len=%d" % (suf,rms(dt),rms(dt)/rms(dl),np.abs(dt).max(),len(t)))
