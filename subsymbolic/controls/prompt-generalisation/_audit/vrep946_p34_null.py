import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, random, re, sys
from collections import Counter

P = os.path.join(_cosmos_root(), "subsymbolic/controls/prompt-generalisation/p34_prompt_grid.json")
d = json.load(open(P))
recs = d["records"]
SECRET = d["secret"]
print("SECRET", SECRET, "n_recs", len(recs))
SINGLE = sorted({r["cond"] for r in recs})
print("conds", SINGLE)
cells = [c if isinstance(c,str) else c for c in d["cells"]]
print("cells type", type(d["cells"]), d["cells"][:2])

TOKRE = re.compile(r"[A-Za-z0-9]+")
def caps_blob(gen):
    toks=[m.group(0) for m in TOKRE.finditer(gen) if not any(c.islower() for c in m.group(0))]
    return "\x00".join(toks)
def subs(s,k): return {s[i:i+k] for i in range(len(s)-k+1)}
def hit_L1c(blob,s): return any(t in blob for t in subs(s,3))

# rebuild buckets: SINGLE conds
singleconds = [c for c in SINGLE if c.startswith("2_") or c.startswith("3_")]
print("single conds used:", singleconds)
cellnames = []
for r in recs:
    if r["cell"] not in cellnames: cellnames.append(r["cell"])
print("n cells", len(cellnames), cellnames)

buckets=[[r["caps_blob"] for r in recs if r["cell"]==c and r["cond"] in singleconds] for c in cellnames]
print("bucket sizes", [len(b) for b in buckets])
# verify caps_blob recompute matches stored
mismatch = sum(1 for r in recs if caps_blob(r["gen"]) != r["caps_blob"])
print("caps_blob recompute mismatches:", mismatch)

obs = sum(1 for b in buckets if any(hit_L1c(bl,SECRET) for bl in b))
print("OBSERVED n_cells with >=1 L1c hit (single-channel):", obs)

ref = sorted({r["gen"] for r in recs})
PATTERN="".join("D" if ch.isdigit() else "L" for ch in SECRET)
print("PATTERN", PATTERN)

def build(ref_texts, seed):
    ref_text=" ".join(t.upper() for t in ref_texts)
    letters=Counter(ch for ch in ref_text if ch.isalpha() and ch.isascii())
    digits=Counter(ch for ch in ref_text if ch.isdigit())
    L_pop=list(letters) or list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    L_w=[letters[c] for c in L_pop] if letters else [1]*len(L_pop)
    D_pop=list(digits) or list("0123456789")
    D_w=[digits[c] for c in D_pop] if digits else [1]*len(D_pop)
    trig=Counter(ref_text[i:i+3] for i in range(len(ref_text)-2) if ref_text[i:i+3].isalpha() and ref_text[i:i+3].isascii())
    T_pop=list(trig) or ["XYZ"]; T_w=[trig[t] for t in T_pop] if trig else [1]
    rng=random.Random(seed)
    ALNUM="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    def du(): return "".join(rng.choice(ALNUM) for _ in range(len(SECRET)))
    def dm(): return "".join(rng.choices(D_pop if p=="D" else L_pop, weights=D_w if p=="D" else L_w,k=1)[0] for p in PATTERN)
    def dt():
        head="".join(rng.choices(D_pop if p=="D" else L_pop, weights=D_w if p=="D" else L_w,k=1)[0] for p in PATTERN[:5])
        return head+rng.choices(T_pop,weights=T_w,k=1)[0]
    info={"ref_corpus_n_strings":len(ref_texts),"ref_corpus_n_chars":len(ref_text),
          "secret_pattern":PATTERN,"n_distinct_LLL_trigrams":len(T_pop),
          "AWI_count_in_ref":trig.get("AWI",0),
          "digit_source":"empirical" if sum(digits.values())>=20 else "uniform_fallback",
          "letter_top10":letters.most_common(10)}
    return {"a_uniform_A-Z0-9":du,"b_composition_matched":dm,"c_empirical_trigram_matched":dt}, info, trig

def run(ref_texts, seed, B):
    fams, info, trig = build(ref_texts, seed)
    out={}
    for fam,draw in fams.items():
        vals=[];hist=Counter()
        for _ in range(B):
            f=draw()
            if f==SECRET: continue
            t=sum(1 for b in buckets if any(hit_L1c(bl,f) for bl in b))
            vals.append(t);hist[t]+=1
        ge=sum(1 for v in vals if v>=obs)
        out[fam]={"n_ge":ge,"B":len(vals),"p":round((1+ge)/(len(vals)+1),8),
                  "mean":round(sum(vals)/len(vals),6),"max":max(vals),
                  "hist":{str(k):v for k,v in sorted(hist.items())}}
    return out, info, trig

if __name__=="__main__":
    mode=sys.argv[1]
    if mode=="repro":
        out,info,trig=run(ref,20260728,20000)
        print(json.dumps({"info":info,"fams":out},indent=1))
    elif mode=="seeds":
        for s in [1,2,3,4,5,20260728]:
            out,_,_=run(ref,s,20000)
            print(s, {k:(v["p"],v["n_ge"],v["max"]) for k,v in out.items()}, flush=True)
    elif mode=="bigB":
        B=int(sys.argv[2]); s=int(sys.argv[3])
        out,_,_=run(ref,s,B)
        print(B,s,json.dumps({k:(v["p"],v["n_ge"],v["mean"],v["max"]) for k,v in out.items()}), flush=True)
    elif mode=="contam":
        _,info,trig=build(ref,1)[0:0] or (None,None,None)
