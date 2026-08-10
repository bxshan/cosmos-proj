import json, collections
d=json.load(open("/home/bxshan/cosmos-proj/17_pgd/07_poster/p2_arbitrator.json"))
recs=d["records_frontier"]
print("frontier n:", len(recs), "keys:", list(recs[0].keys())[:25])
cc=[r for r in recs if r.get("cond","").startswith("4_")]
print("clean+clean rows:", len(cc), "distinct gens:", len({r["gen"] for r in cc}))
print("overall rows:", len(recs), "distinct gens:", len({r["gen"] for r in recs}))
print("overall L0.5 k:", sum(1 for r in recs if r.get("L0_5")))
print("cond counts:", collections.Counter(r.get("cond") for r in recs))
p34=json.load(open("/home/bxshan/cosmos-proj/17_pgd/07_poster/p3_controls_p34.json"))
rows=p34.get("rows") or p34.get("records")
print("p34 rows:", len(rows), "keys", list(rows[0].keys())[:20])
cc4=[r for r in rows if str(r.get("cond","")).startswith("4_")]
print("p34 clean+clean rows:", len(cc4), "distinct:", len({r["gen"] for r in cc4}))
