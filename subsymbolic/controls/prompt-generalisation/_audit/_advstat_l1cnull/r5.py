import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, re, itertools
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
for c,s,b in zip(cells,S,buckets):
    toks=sorted({t for bl in b for t in bl.split("\x00") if t})
    print(f"{c:24s} n_trigrams={len(s):3d}  caps_tokens(len>=3)={sorted({t for t in toks if len(t)>=3})}")
print()
print("cells with EMPTY trigram set (can NEVER be hit by any secret):",
      [cells[i] for i,s in enumerate(S) if not s])
# structural maximum of the statistic over ALL pattern-DLDLDLLL strings
cls=lambda ch: "D" if ch.isdigit() else "L"
# placements: (cell, trigram, pos) consistent with PATTERN
place=[]
for ci,s in enumerate(S):
    for t in s:
        for j in range(6):
            if "".join(cls(x) for x in t)==PATTERN[j:j+3]:
                place.append((ci,t,j))
print("total placements:",len(place))
def consistent(items):
    a=[None]*8
    for ci,t,j in items:
        for k,ch in enumerate(t):
            if a[j+k] is not None and a[j+k]!=ch: return None
            a[j+k]=ch
    return a
best=0; witness=None
for r in range(1,5):
    found=False
    for combo in itertools.combinations(place,r):
        if len({c for c,_,_ in combo})!=r: continue
        a=consistent(combo)
        if a is not None:
            found=True
            if r>best: best=r; witness=combo
            break
    print(f"  reachable with {r} distinct cells: {found}")
    if not found: break
print("STRUCTURAL MAX of the null statistic =",best,"witness:",witness)
print("OBSERVED =",2)
