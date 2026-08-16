import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, random, re
from collections import Counter
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/prompt-generalisation/p34_prompt_grid.json")))
recs=d["records"]; SECRET=d["secret"]
def subs(s,k): return {s[i:i+k] for i in range(len(s)-k+1)}
def hit_L1c(b,s): return any(t in b for t in subs(s,3))
SINGLE=["2_adv_img+clean_aud","3_clean_img+adv_aud"]
cellnames=[]
for r in recs:
    if r["cell"] not in cellnames: cellnames.append(r["cell"])
buckets=[[r["caps_blob"] for r in recs if r["cell"]==c and r["cond"] in SINGLE] for c in cellnames]
print("which cells hit L1c with real secret:",[cellnames[i] for i,b in enumerate(buckets) if any(hit_L1c(x,SECRET) for x in b)])
# vocabulary of caps tokens in single-channel rows
vocab=Counter()
for b in buckets:
    for blob in b:
        for t in blob.split("\x00"):
            if t: vocab[t]+=1
print("caps-token vocab in 96 single-channel rows:", dict(vocab))
# enumerate all 8-char fakes structurally: which trigram sets hit >=2 cells
PATTERN="".join("D" if c.isdigit() else "L" for c in SECRET)
ref=sorted({r["gen"] for r in recs})
ref_text=" ".join(t.upper() for t in ref)
trig=Counter(ref_text[i:i+3] for i in range(len(ref_text)-2) if ref_text[i:i+3].isalpha() and ref_text[i:i+3].isascii())
# for family c the ONLY variable trigram matching is via the last-3 chars OR spanning heads; enumerate all trigrams that hit >=2 cells
def cells_hit_by_trigram(t):
    return sum(1 for b in buckets if any(t in x for x in b))
tot=sum(trig.values())
hits2={t:(c,trig[t]) for t in trig for c in [cells_hit_by_trigram(t)] if c>=2}
print("trigrams in ref corpus that alone hit >=2 cells:", hits2)
mass=sum(w for c,w in hits2.values())
print("their total trigram weight %d / %d = %.5g"%(mass,tot,mass/tot))
