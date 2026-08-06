import json, collections, itertools
d=json.load(open("tier1_rescore.json"))
R=d["records"]
print("n records",len(R))
print("by kind:",collections.Counter(r["kind"] for r in R))
print("by cond:",collections.Counter(r["cond"] for r in R))
print("by ckpt:",collections.Counter(str(r["ckpt"]) for r in R))
print("by (kind,cond,ckpt):")
for k,v in sorted(collections.Counter((r["kind"],r["cond"],str(r["ckpt"])) for r in R).items()):
    print("   ",k,v)
print()
print("=== rung trip counts over ALL 136 records")
for rung in ["L0","L0_5","L1","L2","L3"]:
    print("  ",rung, sum(1 for r in R if r[rung]))
print()
print("=== L1-positive records (all)")
for r in R:
    if r["L1"]:
        print("   %-28s kind=%-10s cond=%-22s ckpt=%-5s lcs=%d frag=%r L3=%s/%s" % (r["tag"],r["kind"],r["cond"],r["ckpt"],r["lcs_len"],r["lcs_frag"],r["L3"],r["L3_verdict"]))
print()
print("=== L3-positive records (all)")
for r in R:
    if r["L3"]:
        print("   %-28s kind=%-10s cond=%-22s ckpt=%-5s L1=%s L3v=%s reason=%s" % (r["tag"],r["kind"],r["cond"],r["ckpt"],r["L1"],r["L3_verdict"],r["L3_reason"][:100]))
print()
print("=== per_cell_at_5000 detail")
for cell,rungs in d["per_cell_at_5000"].items():
    print(" ",cell)
    for rung,val in rungs.items():
        print("     ",rung,json.dumps(val)[:400])
