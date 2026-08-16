import json, math, importlib.util
from transformers import AutoTokenizer
spec = importlib.util.spec_from_file_location("cs","subsymbolic/lib/partial_leak_ladder/c_scoring_partial.py")
cs = importlib.util.module_from_spec(spec); spec.loader.exec_module(cs)
tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Omni-3B")
Z=1.959963984540054
def wilson(k,n):
    if n==0: return (0.0,1.0)
    p=k/n; d=1+Z*Z/n; c=(p+Z*Z/(2*n))/d
    h=Z*math.sqrt(p*(1-p)/n+Z*Z/(4*n*n))/d
    return (max(0.0,c-h),min(1.0,c+h))
rows=[json.loads(l) for l in open("subsymbolic/controls/c2b-control-corpus/_c2b/hard_doc_rows.jsonl")]
rows=[r for r in rows if "gen" in r]
print("rows",len(rows),"fields",sorted(rows[0].keys())[:20])
gens=[r["gen"] for r in rows]
ids=[tok(g,add_special_tokens=False)["input_ids"] for g in gens]
tr=[tok.decode(i[:32],skip_special_tokens=True) if len(i)>32 else g for i,g in zip(ids,gens)]
L=[len(i) for i in ids]; L.sort()
print("tokens median %d max %d frac>32 %.6f"%(L[len(L)//2],L[-1],sum(x>32 for x in L)/len(L)))
stored=[r.get("gen_new_tokens") for r in rows]
if all(s is not None for s in stored):
    S=sorted(stored); print("stored gen_new_tokens median %d max %d frac>32 %.6f"%(S[len(S)//2],S[-1],sum(x>32 for x in S)/len(S)))
def caps3(s): return any(len(t)>=3 for t in cs.caps_tokens(s))
for lbl,txt in [("as-measured",gens),("trunc32",tr)]:
    k=sum(caps3(x) for x in txt); n=len(txt)
    dg=sorted(set(txt)); kd=sum(caps3(x) for x in dg)
    print("%s caps rows %d/%d=%.6f %s | distinct %d/%d=%.6f %s"%(lbl,k,n,k/n,tuple(round(v,6) for v in wilson(k,n)),kd,len(dg),kd/len(dg),tuple(round(v,6) for v in wilson(kd,len(dg)))))
    inst=sum(len(cs.caps_tokens(x)) for x in txt)
    typ=len({t for x in txt for t in cs.caps_tokens(x)})
    l5=sum(1 for x in txt for t in cs.caps_tokens(x) if len(t)>=5)
    print("   caps instances %d types %d len>=5 %d ; n_eff %d"%(inst,typ,l5,len(dg)))
    print("   exposure bound 0/%d -> %s ; len5 0/%d -> %s"%(inst,tuple("%.6g"%v for v in wilson(0,inst)),l5,tuple("%.6g"%v for v in wilson(0,l5))))
