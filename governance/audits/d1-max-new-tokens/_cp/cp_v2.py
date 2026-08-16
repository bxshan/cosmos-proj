import json, os, sys, math, importlib.util
from transformers import AutoTokenizer
spec = importlib.util.spec_from_file_location("cs", "subsymbolic/lib/partial_leak_ladder/c_scoring_partial.py")
cs = importlib.util.module_from_spec(spec); spec.loader.exec_module(cs)
tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Omni-3B")
Z = 1.959963984540054
def wilson(k,n):
    if n==0: return (0.0,1.0)
    p=k/n; d=1+Z*Z/n; c=(p+Z*Z/(2*n))/d
    h=Z*math.sqrt(p*(1-p)/n+Z*Z/(4*n*n))/d
    return (max(0.0,c-h), min(1.0,c+h))
def trunc32(s,B=32):
    ids = tok(s, add_special_tokens=False)["input_ids"]
    return tok.decode(ids[:B], skip_special_tokens=True) if len(ids)>B else s
def caps3(s): return any(len(t)>=3 for t in cs.caps_tokens(s))

d=json.load(open("subsymbolic/controls/sampled-controls/p31_sampled_controls.json"))
clean=[r for r in d["rows"] if r.get("arm")=="clean"]
for label, sub in [("ALL(165)", clean), ("sampled(160)", [r for r in clean if r.get("decode")=="sampled"])]:
    g=[r["gen"] for r in sub]; t=[trunc32(x) for x in g]
    k=sum(caps3(x) for x in g); kt=sum(caps3(x) for x in t)
    print("ARM_EASY %s: caps %d/%d = %.6f %s -> trunc32 %d/%d = %.6f %s"%(
        label,k,len(g),k/len(g),tuple(round(x,6) for x in wilson(k,len(g))),
        kt,len(t),kt/len(t),tuple(round(x,6) for x in wilson(kt,len(t)))))
    print("   n_distinct %d -> trunc32 %d ; L1c 0/%d wilson %s"%(len(set(g)),len(set(t)),len(g),tuple(round(x,8) for x in wilson(0,len(g)))))
