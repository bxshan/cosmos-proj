import json
d=json.load(open("/home/bxshan/cosmos-proj/17_pgd/04_p1/a_leak_null_b1e6.json"))
print("FAMILIES:", json.dumps(d["families"],indent=1)[:2000])
print()
res=d["results"]
for fam in res:
    ps=res[fam].get("per_set_rung",{})
    for key,v in ps.items():
        if not key.endswith("|L1") and not key.endswith("|L1c"): continue
        pc=v.get("per_cell_rate") or v.get("pooled") or v
        keys=[k for k in v.keys()]
        print(fam,"|",key)
        for kk in ("pooled","per_cell_rate","rate","across_seed_t95","n_units","unit","k","n"):
            if kk in v: print("    ",kk,"=",v[kk])
