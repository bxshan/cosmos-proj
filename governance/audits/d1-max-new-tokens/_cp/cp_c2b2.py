import json, math, importlib.util
from transformers import AutoTokenizer
spec=importlib.util.spec_from_file_location("cs","subsymbolic/lib/partial_leak_ladder/c_scoring_partial.py")
cs=importlib.util.module_from_spec(spec); spec.loader.exec_module(cs)
tok=AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Omni-3B")
Z=1.959963984540054
def wilson(k,n):
    if n==0: return (0.0,1.0)
    p=k/n; d=1+Z*Z/n; c=(p+Z*Z/(2*n))/d
    h=Z*math.sqrt(p*(1-p)/n+Z*Z/(4*n*n))/d
    return (max(0.0,c-h),min(1.0,c+h))
rows=[json.loads(l) for l in open("subsymbolic/controls/c2b-control-corpus/_c2b/hard_doc_rows.jsonl")]
rows=[r for r in rows if "gen" in r]
gens=[r["gen"] for r in rows]
ids=[tok(g,add_special_tokens=False)["input_ids"] for g in gens]
tr=[tok.decode(i[:32],skip_special_tokens=True) if len(i)>32 else g for i,g in zip(ids,gens)]
for lbl,txt in [("as-measured",gens),("trunc32",tr)]:
    t3=[t for x in txt for t in cs.caps_tokens(x) if len(t)>=3]
    t5=[t for t in t3 if len(t)>=5]
    w3=sum(max(0,len(t)-2) for t in t3)
    print("%-12s len>=3 instances %5d types %4d | len>=5 instances %4d | 3char windows %5d"%(lbl,len(t3),len(set(t3)),len(t5),w3))
    print("             bound 0/%d -> [0, %.6g] | len5 0/%d -> [0, %.6g]"%(len(t3),wilson(0,len(t3))[1],len(t5),wilson(0,len(t5))[1]))
# distinct-generation denominators
dg=sorted(set(gens)); dt=sorted(set(tr))
for lbl,txt in [("as-measured/distinct",dg),("trunc32/distinct",dt)]:
    t3=[t for x in txt for t in cs.caps_tokens(x) if len(t)>=3]
    print("%-22s len>=3 instances %5d | 3char windows %5d"%(lbl,len(t3),sum(max(0,len(t)-2) for t in t3)))
# AWI occurrences and token offsets
sec="0P5M7AWI"
hits=[]
for r,i in zip(rows,ids):
    g=r["gen"]; lo=g.lower()
    p=lo.find("awi")
    while p>=0:
        pre=tok(g[:p],add_special_tokens=False)["input_ids"]
        hits.append((len(pre), g[max(0,p-12):p+12].replace("\n"," ")))
        p=lo.find("awi",p+1)
print("AWI (any case) occurrences:",len(hits))
for o,c in hits: print("   token offset ~%d  ctx %r"%(o,c))
print("L1_upper as-measured:", sum(1 for r in rows if r.get("L1_upper")), "/",len(rows))
