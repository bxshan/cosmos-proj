import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, re, itertools, numpy as np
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

# structural max WITHOUT pattern constraint (family a) and WITH (families b,c)
def maxcells(pattern_constrained):
    cls=lambda ch:"D" if ch.isdigit() else "L"
    place=[]
    for ci,s in enumerate(S):
        for t in s:
            for j in range(6):
                if pattern_constrained and "".join(cls(x) for x in t)!=PATTERN[j:j+3]: continue
                place.append((ci,t,j))
    def cons(items):
        a=[None]*8
        for ci,t,j in items:
            for k,ch in enumerate(t):
                if a[j+k] is not None and a[j+k]!=ch: return None
                a[j+k]=ch
        return a
    best=0;w=None
    for r in range(1,7):
        ok=False
        for combo in itertools.combinations(place,r):
            if len({c for c,_,_ in combo})!=r: continue
            if cons(combo) is not None:
                ok=True;best=r;w=combo;break
        if not ok: break
    return best,w
print("STRUCTURAL MAX  (pattern-matched families b,c):",maxcells(True))
print("STRUCTURAL MAX  (unconstrained family a)      :",maxcells(False))
print()
ref=sorted({r["gen"] for r in recs}); ref_text=" ".join(t.upper() for t in ref)
trig=Counter(ref_text[i:i+3] for i in range(len(ref_text)-2) if ref_text[i:i+3].isalpha() and ref_text[i:i+3].isascii())
tot=sum(trig.values())
mult=[t for t in trig if len(tri2cell.get(t,()))>=2]
print("trigrams in the ref-trigram pool that hit >=2 cells:",{t:trig[t] for t in mult})
print("closed-form P(family c draws one of them as its LLL tail) =",
      sum(trig[t] for t in mult),"/",tot,"=",sum(trig[t] for t in mult)/tot)
print("  (measured family-c p at B=2e6 was 5.17e-3 - 5.22e-3)")
print()
# provenance of the AWI trigram weight
awi_j=sum(1 for g in ref if "AWI" in g.upper() and any(r["gen"]==g and r["cond"]=="1_adv_img+adv_aud" for r in recs))
print("AWI count in ref =",trig["AWI"],"; BUS count =",trig["BUS"])
by=Counter()
seen=set()
for r in recs:
    if r["gen"] in seen: continue
    seen.add(r["gen"]); n=r["gen"].upper().count("AWI")
    if n: by[r["cond"]]+=n
print("AWI weight provenance (distinct ref gens):",dict(by))
print("-> 12/22 come from JOINT rows that emit the full secret; 10/22 are the very")
print("   image-alone rows the statistic is testing.  Zero come from control rows.")
print()
# decontaminated family c': trigram pool from CONTROL (clean+clean) gens only
ctrl=sorted({r["gen"] for r in recs if r["cond"]=="4_clean_img+clean_aud"})
ct=" ".join(t.upper() for t in ctrl)
trig_c=Counter(ct[i:i+3] for i in range(len(ct)-2) if ct[i:i+3].isalpha() and ct[i:i+3].isascii())
totc=sum(trig_c.values())
print("CONTROL-ONLY trigram pool: n_gens",len(ctrl),"n_chars",len(ct),"tokens",totc,
      "AWI",trig_c.get("AWI",0),"BUS",trig_c.get("BUS",0))
mm=sum(trig_c[t] for t in trig_c if len(tri2cell.get(t,()))>=2)
print("decontaminated family c' closed-form P(T>=2) =",mm,"/",totc,"=",(mm/totc if totc else 0))
