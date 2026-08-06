import json
d=json.load(open("/home/bxshan/cosmos-proj/17_pgd/06_p3/p32_decoy_null.json"))
def walk(o,path=""):
    if isinstance(o,dict):
        for k,v in o.items(): yield from walk(v,path+"/"+k)
    elif isinstance(o,list):
        for i,v in enumerate(o): yield from walk(v,path+"/[%d]"%i)
    else: yield path,o
for p,v in walk(d):
    if p.endswith("real_secret_T"): print(p,"=",v)
print()
cl=d["scorer_null_part_c"]["cell_level_COMPARABLE_TO_PUBLISHED"]
print("keys:",list(cl.keys()))
a4=cl["all_four_conditions"]
print("all_four keys:",list(a4.keys()))
for arm,v in a4.items():
    if not isinstance(v,dict) or "by_rung" not in v: continue
    print(" ARM",arm,"conds",v.get("conds"),"n_cells",v.get("n_cells"),"n_decoys",v.get("n_decoys"))
    for r,x in v["by_rung"].items():
        print("   ",r,"real_secret_T",x["real_secret_T"],"per_cell_FPR k/n",x["per_cell_FPR"]["k"],x["per_cell_FPR"]["n"])
