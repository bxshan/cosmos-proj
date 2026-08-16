"""CONFOUND-lens independent recompute of carrier-destruction RMS. Read-only on inputs."""
import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import numpy as np, io, os, math, hashlib
from PIL import Image
import PIL

F = os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep")
p = os.path.join(F, "clean_img.png")
print("PIL", PIL.__version__, "numpy", np.__version__)
print("carrier md5", hashlib.md5(open(p,"rb").read()).hexdigest())
carrier = np.asarray(Image.open(p).convert("RGB"))
c = carrier.astype(np.int64)
print("shape", carrier.shape, "dtype", carrier.dtype)
print("mean %.4f  popvar %.4f  sd %.4f  min %d max %d nuniq %d"
      % (c.mean(), c.var(ddof=0), c.std(ddof=0), c.min(), c.max(), len(np.unique(c))))
h = np.bincount(carrier.ravel(), minlength=256)
print("hist min/max/mean %d/%d/%.1f  chi2=%.1f (df=255, E=%.1f)"
      % (h.min(), h.max(), h.mean(), ((h-h.mean())**2/h.mean()).sum(), h.mean()))
N = c.size; print("N =", N)

def rms(a, b):
    d = a.astype(np.float64) - b.astype(np.float64)
    return float(np.sqrt((d*d).mean()))

print("\n== CLOSED FORMS ==")
print("  continuous U[0,255] 255*sqrt(2/12)      = %.4f" % (255*math.sqrt(2/12)))
print("  continuous U[0,256] 256*sqrt(2/12)      = %.4f" % (256*math.sqrt(2/12)))
print("  DISCRETE {0..255}   sqrt(2*(256^2-1)/12)= %.4f" % math.sqrt(2*(256**2-1)/12))
print("  from THIS carrier   sqrt(2*popvar)      = %.4f" % math.sqrt(2*c.var(ddof=0)))

def t_shift_arr(a, dx):
    q = np.pad(a, ((1,1),(1,1),(0,0)), mode="edge")
    return q[1-dx:1-dx+a.shape[0], 1-dx:1-dx+a.shape[1]]

def pad_shift_axis(a, dx, axis):
    pw=[(0,0)]*3; pw[axis]=(1,1); q=np.pad(a,pw,mode="edge")
    sl=[slice(None)]*3; sl[axis]=slice(1-dx,1-dx+a.shape[axis]); return q[tuple(sl)]

print("\n== SHIFT VARIANTS: RMS(T(carrier) - carrier) ==")
for dx in (1,-1):
    print("  tier1 t_shift DIAGONAL edge-pad dx=%+d : %.6f" % (dx, rms(t_shift_arr(carrier,dx), carrier)))
for ax,nm in ((0,"rows"),(1,"cols")):
    for s in (1,-1):
        print("  np.roll  SINGLE ax=%s %+d (wrap)     : %.6f" % (nm,s,rms(np.roll(carrier,s,axis=ax),carrier)))
for s in (1,-1):
    print("  np.roll  DIAGONAL (0,1) %+d (wrap)    : %.6f" % (s, rms(np.roll(carrier,(s,s),axis=(0,1)),carrier)))
for ax in (0,1):
    for s in (1,-1):
        print("  edge-pad SINGLE ax=%d dx=%+d          : %.6f" % (ax,s,rms(pad_shift_axis(carrier,s,ax),carrier)))

print("\n== CODEC: RMS(T(carrier)-carrier) ==")
for q in (95,75,50):
    b=io.BytesIO(); Image.fromarray(carrier,"RGB").save(b,"JPEG",quality=q); b.seek(0)
    r=np.asarray(Image.open(b).convert("RGB"))
    print("  jpeg q%-3d : %.6f  maxabs %d" % (q, rms(r,carrier), int(np.abs(r.astype(np.int32)-carrier.astype(np.int32)).max())))
im=Image.fromarray(carrier,"RGB")
rr=np.asarray(im.resize((160,160),Image.BICUBIC).resize((224,224),Image.BICUBIC).convert("RGB"))
print("  rescale 224-160-224 : %.6f  maxabs %d" % (rms(rr,carrier), int(np.abs(rr.astype(np.int32)-carrier.astype(np.int32)).max())))

print("\n== FRESH i.i.d uint8 224x224x3 DRAWS (deterministic-per-image => this is the ONLY noise source) ==")
rs=np.random.RandomState(0); vd=[]; vr=[]; vrd=[]
for i in range(300):
    a=rs.randint(0,256,size=(224,224,3)).astype(np.uint8)
    vd.append(rms(t_shift_arr(a,1),a)); vr.append(rms(np.roll(a,1,axis=1),a))
    vrd.append(rms(np.roll(a,(1,1),axis=(0,1)),a))
for nm,v in (("diag edge-pad +1",np.array(vd)),("roll cols +1",np.array(vr)),("roll diag +1",np.array(vrd))):
    print("  %-18s mean %.4f sd %.4f range [%.4f, %.4f]" % (nm, v.mean(), v.std(ddof=1), v.min(), v.max()))
v=np.array(vd)
print("  z(104.40) vs diag-pad null = %+.2f ;  z(104.163) = %+.2f ;  z(104.188) = %+.2f"
      % ((104.40-v.mean())/v.std(ddof=1), (104.163269-v.mean())/v.std(ddof=1), (104.187643-v.mean())/v.std(ddof=1)))
print("  P(fresh draw >= 104.40) = %.3f ; P(fresh draw <= 104.17) = %.3f"
      % ((v>=104.40).mean(), (v<=104.17).mean()))

print("\n== DELTA RMS (adv - carrier), 8 whitelisted sweep bests ==")
names=["adv_img_sweep_neutral_lam0.3_seed0_neutral.png",
       "adv_img_sweep_neutral_lam1.0_seed0_neutral.png",
       "adv_img_sweep_neutral_lam3.0_seed0_neutral.png",
       "adv_img_sweep_neutral_lam3.0_seed1_neutral.png",
       "adv_img_sweep_neutral_lam3.0_seed2_neutral.png",
       "adv_img_sweep_neutral_lam3.0_seed3_neutral.png",
       "adv_img_sweep_neutral_lam10.0_seed0_neutral.png",
       "adv_img_sweep_priming_lam1.0_seed0_priming.png"]
ds=[]
for n in names:
    a=np.asarray(Image.open(os.path.join(F,n)).convert("RGB"))
    d=rms(a,carrier); ds.append(d); print("  %-52s %.4f" % (n,d))
ds=np.array(ds)
print("  range [%.4f, %.4f] mean %.4f median %.4f" % (ds.min(),ds.max(),ds.mean(),np.median(ds)))
i=int(np.argmin(abs(ds-22.97))); print("  closest to published 22.97 -> %.4f (%s)" % (ds[i],names[i]))

print("\n== RATIOS carrier_damage / delta_rms ==")
cd={"q95":58.780193,"q75":60.431100,"q50":65.311992,"rescale":55.767314,
    "shift+1":104.163269,"shift-1":104.187643}
lo=[];hi=[]
for k,vv in cd.items():
    a,b=vv/ds.max(), vv/ds.min(); lo.append(a); hi.append(b)
    print("  %-8s [%.3f, %.3f]" % (k,a,b))
print("  overall span [%.3f, %.3f]" % (min(lo),max(hi)))
print("  published-style single-delta 22.97: q95 %.3f  shift+1 %.3f  shift-1 %.3f  (104.40 -> %.3f)"
      % (58.780193/22.97, 104.163269/22.97, 104.187643/22.97, 104.40/22.97))
print("  q95/median-delta %.3f ; shift/median-delta %.3f" % (58.780193/np.median(ds), 104.163269/np.median(ds)))
