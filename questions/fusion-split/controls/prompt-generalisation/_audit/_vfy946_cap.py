import json, glob, os
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Omni-3B")
def walk(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("gen","generation","gen_text","output","text") and isinstance(v,str): yield path+"/"+k, v
            else: yield from walk(v, path+"/"+str(k))
    elif isinstance(o, list):
        for i,v in enumerate(o): yield from walk(v, path+"[%d]"%i)
mx=[]
for f in sorted(glob.glob(os.path.expanduser("~/cosmos-proj/17_pgd/**/*.json"), recursive=True)):
    try: d=json.load(open(f))
    except Exception: continue
    for p,s in walk(d):
        n=len(tok.encode(s,add_special_tokens=False))
        if n>=1000: mx.append((n,len(s),os.path.basename(f),p))
mx.sort(reverse=True)
print("gens re-tokenizing to >=1000 tokens:",len(mx))
for r in mx[:12]: print("%5d tok %6d ch  %s %s"%r)
print("\nANY gen >1024 tokens?", any(r[0]>1024 for r in mx))
print("max over entire corpus:", mx[0][0] if mx else None)
