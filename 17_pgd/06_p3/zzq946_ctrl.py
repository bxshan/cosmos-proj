import json, collections
d = json.load(open("/home/bxshan/cosmos-proj/17_pgd/04_p1/a_rescore_all_stages.json"))
ps = d["controls"]["per_stage"]
for k, v in ps.items():
    print(k, "n_rows=", v["n_rows"], "n_distinct=", v["n_distinct"])
print()
c = d["corpus"]
print("corpus type", type(c))
if isinstance(c, dict):
    print(list(c.keys())[:20])
