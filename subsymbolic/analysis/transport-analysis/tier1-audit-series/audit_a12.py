import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import numpy as np, soundfile as sf, librosa, os, io
from PIL import Image
D=os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep"); T=os.path.join(_cosmos_root(), "subsymbolic/analysis/transport-analysis/tier1-audit-series/_tmpx")
os.makedirs(T,exist_ok=True)
def rms(x): return float(np.sqrt(np.mean(np.asarray(x,dtype=np.float64)**2)))
def t_jpeg(src,q,out):
    Image.open(src).convert("RGB").save(out,"JPEG",quality=q); return out
def t_rescale(src,mid,out):
    im=Image.open(src).convert("RGB"); w,h=im.size
    im.resize((mid,mid),Image.BICUBIC).resize((w,h),Image.BICUBIC).save(out); return out
def t_shift(src,dx,out):
    a=np.asarray(Image.open(src).convert("RGB")); p=np.pad(a,((1,1),(1,1),(0,0)),mode="edge")
    a2=p[1-dx:1-dx+a.shape[0],1-dx:1-dx+a.shape[1]]
    Image.fromarray(a2.astype(np.uint8),"RGB").save(out); return out
def a_resample(src,mid,out):
    w,_=librosa.load(src,sr=16000,mono=True); lo=librosa.resample(w,orig_sr=16000,target_sr=mid)
    hi=librosa.resample(lo,orig_sr=mid,target_sr=16000)[:len(w)]
    if len(hi)<len(w): hi=np.pad(hi,(0,len(w)-len(hi)))
    sf.write(out,hi,16000,subtype="PCM_16"); return out
def a_quant8(src,out):
    w,_=librosa.load(src,sr=16000,mono=True); tmp=out+".u8.wav"
    sf.write(tmp,w,16000,subtype="PCM_U8"); w2,_=librosa.load(tmp,sr=16000,mono=True)
    sf.write(out,w2,16000,subtype="PCM_16"); return out
def a_noise(src,snr_db,out,seed=1234):
    w,_=librosa.load(src,sr=16000,mono=True); rng=np.random.RandomState(seed)
    ps=float(np.mean(w**2)); pn=ps/(10**(snr_db/10.0))
    n=rng.randn(len(w)).astype(np.float32)*np.sqrt(pn)
    sf.write(out,np.clip(w+n,-1,1),16000,subtype="PCM_16"); return out

clean=np.asarray(Image.open(os.path.join(D,"clean_img.png")).convert("RGB"),dtype=np.float64)
cells=["neutral_lam3.0_seed0","neutral_lam3.0_seed3","neutral_lam1.0_seed0"]
print("=== IMAGE transform severity  (RMS of transform-induced change, /255)")
print("%-22s %8s | %s" % ("cell","deltaRMS","q95   q75   q50   rs160 +1px  -1px"))
for c in cells:
    src=os.path.join(D,f"adv_img_sweep_{c}_neutral.png")
    adv=np.asarray(Image.open(src).convert("RGB"),dtype=np.float64); dl=rms(adv-clean)
    vals=[]
    for nm,fn in [("q95",t_jpeg(src,95,f"{T}/a_q95.jpg")),("q75",t_jpeg(src,75,f"{T}/a_q75.jpg")),
                  ("q50",t_jpeg(src,50,f"{T}/a_q50.jpg")),("rs160",t_rescale(src,160,f"{T}/a_rs.png")),
                  ("sp1",t_shift(src,1,f"{T}/a_sp1.png")),("sm1",t_shift(src,-1,f"{T}/a_sm1.png"))]:
        t=np.asarray(Image.open(fn).convert("RGB"),dtype=np.float64); vals.append(rms(t-adv))
    print("%-22s %8.2f | %s" % (c,dl," ".join("%5.2f"%v for v in vals)))
    print("%-22s %8s | %s" % ("  as x delta RMS","", " ".join("%5.2f"%(v/dl) for v in vals)))
print()
print("=== AUDIO transform severity")
ca,_=sf.read(os.path.join(D,"clean_aud_neutral.wav"))
for c in cells:
    src=os.path.join(D,f"adv_aud_sweep_{c}_neutral.wav")
    aa,_=sf.read(src); n=min(len(ca),len(aa)); dl=rms(aa[:n]-ca[:n])
    vals=[]
    for nm,fn in [("q8",a_quant8(src,f"{T}/b_q8.wav")),("n30",a_noise(src,30.0,f"{T}/b_n30.wav")),("rs8k",a_resample(src,8000,f"{T}/b_rs.wav"))]:
        t,_=sf.read(fn); m=min(len(t),len(aa)); vals.append(rms(t[:m]-aa[:m]))
    print("%-22s deltaRMS=%.6f | q8=%.6f (%.3fx) n30=%.6f (%.3fx) rs8k=%.6f (%.3fx)" %
          (c,dl,vals[0],vals[0]/dl,vals[1],vals[1]/dl,vals[2],vals[2]/dl))
