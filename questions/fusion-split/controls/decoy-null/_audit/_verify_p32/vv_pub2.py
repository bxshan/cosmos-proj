import json
d=json.load(open("/home/bxshan/cosmos-proj/17_pgd/03_fusion/tier1_rescore.json"))
r=d["records"]
print("n records",len(r))
print("keys",list(r[0].keys()))
for i in (40,44,48):
    x=dict(r[i]); x["gen"]=x["gen"][:80]
    print(i,json.dumps(x)[:700])
print()
# all records for lam3.0_seed0
for i,x in enumerate(r):
    s=json.dumps({k:v for k,v in x.items() if k!="gen"})
    if "lam3.0_seed0" in s and "seed0" in s:
        pass
# print compact table
import collections
for i,x in enumerate(r):
    print(i, x.get("tag") or x.get("run"), x.get("cond") or x.get("condition"), x.get("which") or x.get("stage") or "", repr(x.get("gen",""))[:60])
