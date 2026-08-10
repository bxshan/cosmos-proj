import json,os
P1="/home/bxshan/cosmos-proj/17_pgd/04_p1"
d=json.load(open(os.path.join(P1,"a_leak_null_b1e6.json")))
print("=== settled_headline ===")
print(json.dumps(d["settled_headline"],indent=1)[:4000])
print()
print("=== families ===", d["families"])
print()
r=d["results"]
print("results type",type(r).__name__, list(r)[:10] if isinstance(r,dict) else len(r))
