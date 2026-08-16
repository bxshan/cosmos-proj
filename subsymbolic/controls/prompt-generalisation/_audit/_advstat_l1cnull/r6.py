import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, re, numpy as np
from collections import Counter
D=os.path.join(_cosmos_root(), "subsymbolic/controls/prompt-generalisation/p34_prompt_grid.json")
d=json.load(open(D)); recs=d["records"]; cells=[c["tag"] for c in d["cells"]]
SECRET="0P5M7AWI"; PATTERN="DLDLDLLL"
TOKRE=re.compile(r"[A-Za-z0-9]+"); SINGLE=("2_adv_img+clean_aud","3_clean_img+adv_aud")
def caps_blob(g): return "\x00".join(m.group(0) for m in TOKRE.finditer(g) if not any(c.islower() for c in m.group(0)))
buckets=[[caps_blob(r["gen"]) for r in recs if r["cell"]==c and r["cond"] in SINGLE] for c in cells]
S=[]
for b in buckets:
    s=set()
    for bl in b:
        for tok in bl.split("\x00"):
            for i in range(len(tok)-2): s.add(tok[i:i+3])
    S.append(s)
tri2cell={}
for i,s in enumerate(S):
    for t in s: tri2cell.setdefault(t,set()).add(i)

ref=sorted({r["gen"] for r in recs}); ref_text=" ".join(t.upper() for t in ref)
letters=Counter(ch for ch in ref_text if ch.isalpha() and ch.isascii())
digits=Counter(ch for ch in ref_text if ch.isdigit())
trig=Counter(ref_text[i:i+3] for i in range(len(ref_text)-2) if ref_text[i:i+3].isalpha() and ref_text[i:i+3].isascii())
print("BUS in ref:",trig.get("BUS",0),"AWI:",trig.get("AWI",0),"total LLL tokens:",sum(trig.values()))
L_pop=np.array(list(letters)); L_w=np.array([letters[c] for c in L_pop],float); L_w/=L_w.sum()
D_pop=np.array(list(digits)); D_w=np.array([digits[c] for c in D_pop],float); D_w/=D_w.sum()
T_pop=np.array(list(trig)); T_w=np.array([trig[t] for t in T_pop],float); T_w/=T_w.sum()
ALN=np.array(list("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"))
LET=np.array(list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")); DIG=np.array(list("0123456789"))

def stat_vec(strs):
    out=np.zeros(len(strs),int)
    for i,f in enumerate(strs):
        hit=set()
        for j in range(6):
            c=tri2cell.get(f[j:j+3])
            if c: hit|=c
        out[i]=len(hit)
    return out

def gen(fam,B,rng):
    if fam=="a":
        M=rng.choice(ALN,size=(B,8))
    else:
        M=np.empty((B,8),dtype="<U1")
        for j,p in enumerate(PATTERN):
            if fam=="c" and j>=5: continue
            pop,w=(D_pop,D_w) if p=="D" else (L_pop,L_w)
            M[:,j]=rng.choice(pop,size=B,p=w)
        if fam=="c":
            t=rng.choice(T_pop,size=B,p=T_w)
            tt=np.array([list(x) for x in t])
            M[:,5:8]=tt
    return ["".join(r) for r in M]

B=2_000_000
for fam in ("a","b","c"):
    ps=[]
    for sd in (11,22,33):
        rng=np.random.default_rng(sd)
        f=gen(fam,B,rng)
        keep=[x for x in f if x!=SECRET]
        t=stat_vec(keep); n=len(t); ge=int((t>=2).sum()); p=(1+ge)/(n+1); ps.append(p)
        print(f"fam {fam} rng{sd} B={n} ge={ge} p={p:.4e} mean={t.mean():.6f} max={t.max()} hist={dict(Counter(t.tolist()))}")
    print(f"  ==> fam {fam}: p over 3 seeds at B=2e6: [{min(ps):.3e}, {max(ps):.3e}]\n")
