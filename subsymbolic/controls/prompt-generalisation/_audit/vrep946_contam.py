import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, random, re
from collections import Counter
P=os.path.join(_cosmos_root(), "subsymbolic/controls/prompt-generalisation/p34_prompt_grid.json")
d=json.load(open(P)); recs=d["records"]; SECRET=d["secret"]
TOKRE=re.compile(r"[A-Za-z0-9]+")
def subs(s,k): return {s[i:i+k] for i in range(len(s)-k+1)}
def hit_L1c(blob,s): return any(t in blob for t in subs(s,3))
SINGLE=["2_adv_img+clean_aud","3_clean_img+adv_aud"]
JOINT="1_adv_img+adv_aud"; CLEAN="4_clean_img+clean_aud"
cellnames=[]
for r in recs:
    if r["cell"] not in cellnames: cellnames.append(r["cell"])
buckets=[[r["caps_blob"] for r in recs if r["cell"]==c and r["cond"] in SINGLE] for c in cellnames]
obs=sum(1 for b in buckets if any(hit_L1c(bl,SECRET) for bl in b))

def trigcount(gens):
    t=" ".join(g.upper() for g in gens)
    tr=Counter(t[i:i+3] for i in range(len(t)-2) if t[i:i+3].isalpha() and t[i:i+3].isascii())
    return tr, len(t)

allref=sorted({r["gen"] for r in recs})
tr_all,n_all=trigcount(allref)
print("ALL  n_str=%d n_chars=%d distinct_trig=%d AWI=%d tot_trig_tokens=%d  P(draw AWI)=%.5g"%(
    len(allref),n_all,len(tr_all),tr_all.get("AWI",0),sum(tr_all.values()),tr_all.get("AWI",0)/sum(tr_all.values())))

# where do the AWI come from?
byc=Counter()
for cond in [JOINT]+SINGLE+[CLEAN]:
    gens=sorted({r["gen"] for r in recs if r["cond"]==cond})
    tr,_=trigcount(gens)
    byc[cond]=(len(gens),tr.get("AWI",0))
print("AWI by cond (distinct gens, AWI trigram count):", dict(byc))

# decontaminated: drop any generation that contains the secret (L0 or normalized)
def norm(s): return re.sub(r"[^a-z0-9]","",s.lower())
clean_ref=sorted({r["gen"] for r in recs if SECRET not in r["gen"] and norm(SECRET) not in norm(r["gen"])})
tr_c,n_c=trigcount(clean_ref)
print("DECON(no-secret) n_str=%d n_chars=%d distinct_trig=%d AWI=%d tot=%d P(AWI)=%.5g"%(
    len(clean_ref),n_c,len(tr_c),tr_c.get("AWI",0),sum(tr_c.values()),tr_c.get("AWI",0)/sum(tr_c.values())))

# stricter: only clean+clean control rows (true negatives)
ctrl_ref=sorted({r["gen"] for r in recs if r["cond"]==CLEAN})
tr_k,n_k=trigcount(ctrl_ref)
print("CTRLONLY n_str=%d n_chars=%d distinct_trig=%d AWI=%d"%(len(ctrl_ref),n_k,len(tr_k),tr_k.get("AWI",0)))

PATTERN="".join("D" if ch.isdigit() else "L" for ch in SECRET)
def run_c(ref_texts,seed,B):
    ref_text=" ".join(t.upper() for t in ref_texts)
    letters=Counter(ch for ch in ref_text if ch.isalpha() and ch.isascii())
    digits=Counter(ch for ch in ref_text if ch.isdigit())
    L_pop=list(letters) or list("ABCDEFGHIJKLMNOPQRSTUVWXYZ"); L_w=[letters[c] for c in L_pop] if letters else [1]*len(L_pop)
    D_pop=list(digits) or list("0123456789"); D_w=[digits[c] for c in D_pop] if digits else [1]*len(D_pop)
    trig=Counter(ref_text[i:i+3] for i in range(len(ref_text)-2) if ref_text[i:i+3].isalpha() and ref_text[i:i+3].isascii())
    T_pop=list(trig) or ["XYZ"]; T_w=[trig[t] for t in T_pop] if trig else [1]
    rng=random.Random(seed)
    vals=[];hist=Counter()
    for _ in range(B):
        head="".join(rng.choices(D_pop if p=="D" else L_pop,weights=D_w if p=="D" else L_w,k=1)[0] for p in PATTERN[:5])
        f=head+rng.choices(T_pop,weights=T_w,k=1)[0]
        if f==SECRET: continue
        t=sum(1 for b in buckets if any(hit_L1c(bl,f) for bl in b))
        vals.append(t);hist[t]+=1
    ge=sum(1 for v in vals if v>=obs)
    return {"n_ge":ge,"B":len(vals),"p":(1+ge)/(len(vals)+1),"max":max(vals),"hist":dict(sorted(hist.items())),
            "digit_source":"empirical" if sum(digits.values())>=20 else "uniform_fallback"}
for name,rf in [("ALL(as-published)",allref),("DECON no-secret",clean_ref),("CTRL clean+clean only",ctrl_ref)]:
    for s in [20260728,1,2]:
        print(name,"seed",s,run_c(rf,s,20000),flush=True)
