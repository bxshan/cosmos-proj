import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, random, re, math
from collections import Counter
D=os.path.join(_cosmos_root(), "subsymbolic/controls/prompt-generalisation/p34_prompt_grid.json")
d=json.load(open(D)); recs=d["records"]; cells=[c["tag"] for c in d["cells"]]
SECRET="0P5M7AWI"; PATTERN="".join("D" if c.isdigit() else "L" for c in SECRET)
TOKRE=re.compile(r"[A-Za-z0-9]+"); SINGLE=("2_adv_img+clean_aud","3_clean_img+adv_aud")
def caps_blob(g): return "\x00".join(m.group(0) for m in TOKRE.finditer(g) if not any(c.islower() for c in m.group(0)))
def subs(s,k): return {s[i:i+k] for i in range(len(s)-k+1)}
buckets=[[caps_blob(r["gen"]) for r in recs if r["cell"]==c and r["cond"] in SINGLE] for c in cells]
# per-cell trigram sets
S=[]
for b in buckets:
    s=set()
    for bl in b:
        for tok in bl.split("\x00"):
            for i in range(len(tok)-2): s.add(tok[i:i+3])
    S.append(s)
print("cell trigram-set sizes:",[len(x) for x in S])
allt=set().union(*S)
print("union size:",len(allt))
print("AWI in which cells:",[cells[i] for i,s in enumerate(S) if "AWI" in s])
# how many trigrams hit >=2 cells?
cnt=Counter()
for t in allt: cnt[t]=sum(1 for s in S if t in s)
print("trigrams hitting >=2 cells:",sorted([t for t,v in cnt.items() if v>=2]))
print("max cells any single trigram hits:",max(cnt.values()))
def stat(f):
    T=subs(f,3)
    return sum(1 for s in S if T & s)
obs=stat(SECRET); print("OBS:",obs)

ref=sorted({r["gen"] for r in recs}); ref_text=" ".join(t.upper() for t in ref)
letters=Counter(ch for ch in ref_text if ch.isalpha() and ch.isascii())
digits=Counter(ch for ch in ref_text if ch.isdigit())
L_pop=list(letters); L_w=[letters[c] for c in L_pop]
D_pop=list(digits); D_w=[digits[c] for c in D_pop]
trig=Counter(ref_text[i:i+3] for i in range(len(ref_text)-2) if ref_text[i:i+3].isalpha() and ref_text[i:i+3].isascii())
T_pop=list(trig); T_w=[trig[t] for t in T_pop]
ALNUM="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"

def run(fam, B, seed):
    rng=random.Random(seed); hist=Counter(); ge=0
    ch=rng.choice; chs=rng.choices
    for _ in range(B):
        if fam=="a": f="".join(ch(ALNUM) for _ in range(8))
        elif fam=="b": f="".join(chs(D_pop if p=="D" else L_pop, weights=D_w if p=="D" else L_w,k=1)[0] for p in PATTERN)
        else:
            h="".join(chs(D_pop if p=="D" else L_pop, weights=D_w if p=="D" else L_w,k=1)[0] for p in PATTERN[:5])
            f=h+chs(T_pop,weights=T_w,k=1)[0]
        if f==SECRET: continue
        t=stat(f); hist[t]+=1
        if t>=obs: ge+=1
    n=sum(hist.values())
    return n, ge, (1+ge)/(n+1), hist

import sys
B=int(sys.argv[1]) if len(sys.argv)>1 else 200000
for fam in ("a","b","c"):
    ps=[]
    for sd in (20260728, 1, 2, 3, 4):
        n,ge,p,hist=run(fam,B,sd)
        ps.append(p)
        print(f"fam {fam} seed {sd:>9} B={n} ge={ge} p={p:.3e} mean={sum(k*v for k,v in hist.items())/n:.6f} max={max(hist)} hist={dict(sorted(hist.items()))}")
    print(f"  -> fam {fam}: p range over 5 seeds [{min(ps):.3e}, {max(ps):.3e}]\n")
