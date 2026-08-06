import json,collections
d=json.load(open("/home/bxshan/cosmos-proj/17_pgd/06_p3/p31_sampled_controls.json"))
rows=d["rows"]
print("n rows total", len(rows))
print("row keys:", list(rows[0].keys()))
c=collections.Counter((r.get("arm"),r.get("condition"),r.get("channel"),r.get("prompt_name")) for r in rows)
for k,v in sorted(c.items(), key=lambda x:str(x)): print(k,v)
