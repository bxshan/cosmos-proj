import json
d=json.load(open("/home/bxshan/cosmos-proj/17_pgd/07_poster/p2_arbitrator.json"))
recs=d["records_frontier"]
cc=[r for r in recs if r.get("cond","").startswith("4_")]
print("clean+clean L0.5 hits:", sum(1 for r in cc if r["L0_5"]), "L1c hits:", sum(1 for r in cc if r["L1c"]))
s2=d["summary"]["frontier"].get("s2_caps_token_base_rate")
print(json.dumps(s2)[:900])
