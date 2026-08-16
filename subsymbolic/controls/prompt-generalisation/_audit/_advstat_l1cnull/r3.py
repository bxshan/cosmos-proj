import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, random, re, math
from collections import Counter
D = os.path.join(_cosmos_root(), "subsymbolic/controls/prompt-generalisation/p34_prompt_grid.json")
d = json.load(open(D)); recs=d["records"]; cells=[c["tag"] for c in d["cells"]]
SECRET="0P5M7AWI"; PATTERN="".join("D" if c.isdigit() else "L" for c in SECRET)
TOKRE=re.compile(r"[A-Za-z0-9]+"); SINGLE=("2_adv_img+clean_aud","3_clean_img+adv_aud")
def caps_blob(g): return "\x00".join(m.group(0) for m in TOKRE.finditer(g) if not any(c.islower() for c in m.group(0)))
def subs(s,k): return {s[i:i+k] for i in range(len(s)-k+1)}
def hit_L1c(b,s): return any(t in b for t in subs(s,3))
buckets=[[caps_blob(r["gen"]) for r in recs if r["cell"]==c and r["cond"] in SINGLE] for c in cells]
ref=sorted({r["gen"] for r in recs})

# ---- verbatim replication of build_null_families ----
def build(ref_texts, seed):
    ref_text=" ".join(t.upper() for t in ref_texts)
    letters=Counter(ch for ch in ref_text if ch.isalpha() and ch.isascii())
    digits=Counter(ch for ch in ref_text if ch.isdigit())
    L_pop=list(letters) or list("ABCDEFGHIJKLMNOPQRSTUVWXYZ"); L_w=[letters[c] for c in L_pop]
    D_pop=list(digits) or list("0123456789"); D_w=[digits[c] for c in D_pop]
    trig=Counter(ref_text[i:i+3] for i in range(len(ref_text)-2)
                 if ref_text[i:i+3].isalpha() and ref_text[i:i+3].isascii())
    T_pop=list(trig); T_w=[trig[t] for t in T_pop]
    rng=random.Random(seed); ALNUM="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    def a(): return "".join(rng.choice(ALNUM) for _ in range(len(SECRET)))
    def b(): return "".join(rng.choices(D_pop if p=="D" else L_pop, weights=D_w if p=="D" else L_w,k=1)[0] for p in PATTERN)
    def c():
        h="".join(rng.choices(D_pop if p=="D" else L_pop, weights=D_w if p=="D" else L_w,k=1)[0] for p in PATTERN[:5])
        return h+rng.choices(T_pop,weights=T_w,k=1)[0]
    return {"a_uniform_A-Z0-9":a,"b_composition_matched":b,"c_empirical_trigram_matched":c}

obs=sum(1 for b in buckets if any(hit_L1c(bl,SECRET) for bl in b))
fams=build(ref,20260728)
print("=== VERBATIM REPLICATION, seed 20260728, B=20000 ===")
pub=d["analysis"]["l1c_substitution_null_single_channel"]["families"]
for fam,draw in fams.items():
    vals=[];hist=Counter()
    for _ in range(20000):
        f=draw()
        if f==SECRET: continue
        t=sum(1 for b in buckets if any(hit_L1c(bl,f) for bl in b)); vals.append(t); hist[t]+=1
    ge=sum(1 for v in vals if v>=obs); p=round((1+ge)/(len(vals)+1),8)
    P=pub[fam]
    print(f"{fam:32s} p={p} (pub {P['p']}) ge={ge} (pub {P['n_ge_obs']}) mean={sum(vals)/len(vals):.6f} (pub {P['null_mean']}) max={max(vals)} hist={dict(sorted(hist.items()))}")
    print("   MATCH" if (p==P["p"] and ge==P["n_ge_obs"]) else "   *** MISMATCH ***")
