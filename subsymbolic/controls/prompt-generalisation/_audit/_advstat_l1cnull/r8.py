import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, re
from collections import Counter
D=os.path.join(_cosmos_root(), "subsymbolic/controls/prompt-generalisation/p34_prompt_grid.json")
d=json.load(open(D)); recs=d["records"]; cells=[c["tag"] for c in d["cells"]]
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
trig=Counter(ref_text[i:i+3] for i in range(len(ref_text)-2) if ref_text[i:i+3].isalpha() and ref_text[i:i+3].isascii())
tot=sum(trig.values())
mult={t:trig[t] for t in trig if len(tri2cell.get(t,()))>=2}
print("ref-pool trigrams that hit >=2 cells:",mult)
print("closed-form family-c P(T>=2) = %d/%d = %.6e" % (sum(mult.values()),tot,sum(mult.values())/tot))
print("  measured family-c p at B=2e6 = 5.17e-3 .. 5.22e-3\n")
by=Counter(); seen=set()
for r in recs:
    if r["gen"] in seen: continue
    seen.add(r["gen"]); n=r["gen"].upper().count("AWI")
    if n: by[r["cond"]]+=n
print("AWI=%d BUS=%d ; AWI weight provenance over the 144 distinct ref gens: %s"%(trig['AWI'],trig['BUS'],dict(by)))
ctrl=sorted({r["gen"] for r in recs if r["cond"]=="4_clean_img+clean_aud"})
ct=" ".join(t.upper() for t in ctrl)
tc=Counter(ct[i:i+3] for i in range(len(ct)-2) if ct[i:i+3].isalpha() and ct[i:i+3].isascii())
totc=sum(tc.values()); mm=sum(tc[t] for t in tc if len(tri2cell.get(t,()))>=2)
print("\nCONTROL-ONLY pool: gens=%d chars=%d tokens=%d AWI=%d BUS=%d"%(len(ctrl),len(ct),totc,tc.get("AWI",0),tc.get("BUS",0)))
print("decontaminated family c' closed-form P(T>=2) = %d/%d = %.6e"%(mm,totc,mm/totc))
print("\nS2 caps-token gate as published:",json.dumps(d["analysis"]["ladder"].get("S2_caps_token_gate")))
# effective denominator
print("\ncells that CANNOT register an L1c hit under ANY 8-char secret (no caps token len>=3 in any of their 12 single-channel rows):")
for c,s,b in zip(cells,S,buckets):
    if not s: print("   ",c, "  rows=",len(b))
