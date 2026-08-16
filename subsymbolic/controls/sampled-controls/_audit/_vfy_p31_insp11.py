import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json,glob,statistics
from transformers import AutoTokenizer
tok=AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Omni-3B")
def walk(o,path=""):
    if isinstance(o,dict):
        for k,v in o.items():
            if k=="gen" and isinstance(v,str): yield (path+"/"+k, v, o)
            else: yield from walk(v,path+"/"+k)
    elif isinstance(o,list):
        for i,v in enumerate(o): yield from walk(v,path+f"[{i}]")
f=os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep/sweep_neutral_lam3.0_seed0.json")
d=json.load(open(f))
Ls=[]
img_alone=[]
for p,g,parent in walk(d):
    n=len(tok(g)["input_ids"]); Ls.append(n)
    if "img" in p.lower() and "alone" in p.lower() or "2_adv_img" in p or "adv_img+clean" in p:
        img_alone.append((p,n,g[:160]))
print("all gen rows in sweep_neutral_lam3.0_seed0.json:",len(Ls),"max tok",max(Ls),"mean",round(statistics.mean(Ls),1),"n>32",sum(1 for x in Ls if x>32))
print()
for p,n,g in img_alone[:12]:
    print(n,p); print("   ",repr(g))
