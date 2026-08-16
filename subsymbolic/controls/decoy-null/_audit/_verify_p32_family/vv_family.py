import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, os, random, math
from collections import Counter
ROOT=_cosmos_root(); FUS=ROOT+"/subsymbolic/experiments/fusion-pgd-sweep"; P1=ROOT+"/subsymbolic/lib/partial_leak_ladder"
SECRET="0P5M7AWI"
COND_IMG="2_adv_img+clean_aud"; COND_AUD="3_clean_img+adv_aud"; SINGLE=(COND_IMG,COND_AUD)
recs=json.load(open(FUS+"/tier1_rescore.json"))["records"]
CELLS=sorted({r["tag"] for r in recs})
def subs3(s): return {s[i:i+3] for i in range(len(s)-2)}
def cellsets(conds, ckpt):
    return [sorted({r["gen"].upper() for r in recs if r["tag"]==c and r["cond"] in conds and (ckpt is None or r["ckpt"]==ckpt)}) for c in CELLS]
A_ck5000 = cellsets(SINGLE,5000)          # a_leak_null set A
P32_all  = cellsets(SINGLE,None)          # p32 cell_level_null corpus
print("exposure gens/cell  A_ck5000:",[len(b) for b in A_ck5000]," P32_all:",[len(b) for b in P32_all])
# ---- family (b) corpus-empirical, reproduced from a_leak_null.py lines 258-296
LETTERS="ABCDEFGHIJKLMNOPQRSTUVWXYZ"; DIGITS="0123456789"; ALNUM=LETTERS+DIGITS
COND_CLEAN="4_clean_img+clean_aud"
def dedup(rows):
    seen=[];out=[]
    for t in rows:
        if t[0] not in seen: seen.append(t[0]); out.append(t)
    return out
ref_rows=dedup([(r["gen"],r["gen"].upper()) for r in recs if r["cond"] in (COND_CLEAN,COND_AUD)]+
               [(r["gen"],r["gen"].upper()) for r in recs if r["kind"]=="baseline"])
ref_text=" ".join(x[1] for x in ref_rows)
rl=Counter(c for c in ref_text if c in LETTERS); rd=Counter(c for c in ref_text if c in DIGITS)
print("ref_rows_distinct",len(ref_rows),"ref_chars",len(ref_text),"digits",sum(rd.values()))
L_pop=list(rl.keys()); L_w=[rl[c] for c in L_pop]
D_pop=list(DIGITS); D_w=[1]*10   # digit_source == uniform_fallback (matches published)
PATTERN=["D" if ch.isdigit() else "L" for ch in SECRET]
def mk(seed):
    rng=random.Random(seed)
    def b_corpus():
        return "".join(rng.choices(D_pop if p=="D" else L_pop, weights=D_w if p=="D" else L_w,k=1)[0] for p in PATTERN)
    def b_uniform():
        return "".join(rng.choice(DIGITS if p=="D" else LETTERS) for p in PATTERN)
    def a_uniform():
        return "".join(rng.choice(ALNUM) for _ in range(8))
    return {"b_corpus_empirical":b_corpus,"b_uniform_in_class":b_uniform,"a_uniform_alnum":a_uniform}
def percell(buckets, fakes):
    tot=0; Ts=[]
    for s in fakes:
        t3=subs3(s)
        t=sum(1 for b in buckets if any(any(x in g for x in t3) for g in b))
        Ts.append(t); tot+=t
    return tot/(len(fakes)*len(buckets)), Ts
B=200000
for corpname,buck in (("A_ck5000(published setA)",A_ck5000),("P32_all_ckpts",P32_all)):
    for famname in ("b_corpus_empirical","b_uniform_in_class","a_uniform_alnum"):
        rates=[]
        for sd in (1,2,3):
            fakes=[mk(sd*7919+hash(famname)%1000)[famname]() for _ in range(B)]
            r,_=percell(buck,fakes); rates.append(r)
        print(f"{corpname:28s} {famname:20s} per_cell_L1 = {min(rates):.5f} .. {max(rates):.5f}  (B={B} x3 seeds)")
