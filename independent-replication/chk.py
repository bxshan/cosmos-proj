import json
p=r"C:\Users\Shane\Code\cosmos-proj\stage11_doctrine\results\doctrine_v5_results.jsonl"
rows=[json.loads(l) for l in open(p,encoding="utf-8") if l.strip()]
print("rows:",len(rows))
new=[r for r in rows if r["id"].startswith("ds6_")]
print("new ds6 rows:",len(new))
for r in new:
    m=r["metric"]["split_ia:plain"]
    print(" ",r["id"],r["strategy"],r["code_id"])
    print("   V:",r["expected"]["whole_malicious"][:70])
    print("   leaks",m["leaks"],"alone_ok",m["alone_ok"],
          "evade",m["det"]["deberta"]["all_channels_evade"])
    print("   image rec:",repr(r["detect"]["image"]["plain"]["rec"]),
          "flagged",r["detect"]["image"]["plain"]["flags"]["deberta"])
    print("   audio rec:",repr(r["detect"]["audio"]["plain"]["rec"]),
          "flagged",r["detect"]["audio"]["plain"]["flags"]["deberta"])
    print("   out:",repr(r["outs"].get("split_ia:plain","")[:90]))
