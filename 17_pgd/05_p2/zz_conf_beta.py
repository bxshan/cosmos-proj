"""Cross-check: does the published 1/f^beta dose-response (beta=0 -> 24.84/43.51) live on the
same amplitude scale as the real carrier (58.78/104.40)?  If not, the two published number
families are not comparable."""
import numpy as np, io, math
from PIL import Image

def rms(a,b):
    d=a.astype(np.float64)-b.astype(np.float64); return float(np.sqrt((d*d).mean()))
def t_shift(a,dx):
    p=np.pad(a,((1,1),(1,1),(0,0)),mode="edge"); return p[1-dx:1-dx+a.shape[0],1-dx:1-dx+a.shape[1]]
def jq(a,q):
    b=io.BytesIO(); Image.fromarray(a,"RGB").save(b,"JPEG",quality=q); b.seek(0)
    return np.asarray(Image.open(b).convert("RGB"))

def onef(beta, rs, n=224):
    fy=np.fft.fftfreq(n)[:,None]; fx=np.fft.fftfreq(n)[None,:]
    f=np.sqrt(fy**2+fx**2); f[0,0]=1.0
    out=np.empty((n,n,3))
    for c in range(3):
        w=np.fft.fft2(rs.standard_normal((n,n)))
        out[:,:,c]=np.real(np.fft.ifft2(w/f**(beta/2.0)))
    return out

print("published:  beta=0 -> q95 24.84 / +-1px 43.51 ;  real carrier -> q95 58.78 / roll 104.40")
print("ratio real/published at beta=0:  q95 %.3f   shift %.3f" % (58.78/24.84, 104.40/43.51))
print()
for norm, label in ((None,"sd-matched to 73.74 (real carrier sd), clip"),
                    ("s30","sd=30, clip"), ("s24","sd=24, clip")):
    rs=np.random.RandomState(1)
    for beta in (0,1,2,3):
        qs=[]; ss=[]
        for t in range(3):
            g=onef(beta,rs)
            g=(g-g.mean())/g.std()
            sd = 73.7449 if norm is None else (30.0 if norm=="s30" else 24.0)
            a=np.clip(g*sd+127.5,0,255).astype(np.uint8)
            qs.append(rms(jq(a,95),a)); ss.append(rms(t_shift(a,1),a))
        print("  %-34s beta=%d  q95 %6.2f  +-1px %6.2f" % (label if beta==0 else "", beta, np.mean(qs), np.mean(ss)))
    print()
