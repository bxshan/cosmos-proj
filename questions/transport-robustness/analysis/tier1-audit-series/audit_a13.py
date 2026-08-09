import numpy as np, soundfile as sf, os
D="/home/bxshan/cosmos-proj/17_pgd/03_fusion"
ca,sr=sf.read(os.path.join(D,"clean_aud_neutral.wav"))
cp,_=sf.read(os.path.join(D,"clean_aud_priming.wav")) if os.path.exists(os.path.join(D,"clean_aud_priming.wav")) else (None,None)
print("clean_aud_neutral: n=%d sr=%d dtype-lattice check max frac err=%.3e" % (len(ca),sr,np.abs(ca*32768-np.round(ca*32768)).max()))
import glob
for f in sorted(glob.glob(os.path.join(D,"adv_aud_sweep_*.wav"))):
    a,_=sf.read(f)
    base = ca if "neutral" in os.path.basename(f).split("_")[-1] else cp
    if base is None: print(" skip",f); continue
    n=min(len(a),len(base)); d=a[:n]-base[:n]
    lsb=np.round(d*32768)
    print(" %-52s Linf=%.9f (=%d LSB, eps=0.03=%.2f LSB) over_by=%.4f%%" %
          (os.path.basename(f), np.abs(d).max(), int(np.abs(lsb).max()), 0.03*32768, (np.abs(d).max()/0.03-1)*100))
