import json,collections
P="/home/bxshan/cosmos-proj/17_pgd/06_p3/p31_sampled_controls.json"
d=json.load(open(P))
rows=d["rows"]
# recompute
for arm in ("rand_ball","rand_rail","clean"):
    R=[r for r in rows if r["arm"]==arm]
    print("===",arm,"n=",len(R))
    for dec in ("greedy","sampled"):
        S=[r for r in R if r["decode"]==dec]
        for lvl in ("L0","L0_5","L1","L1c"):
            k=sum(1 for r in S if r["ladder"].get(lvl))
            print(f"  {dec:8s} {lvl:4s} {k}/{len(S)}")
    # per-delta any
    byd=collections.defaultdict(list)
    for r in R: byd[r["condition"]].append(r)
    for lvl in ("L1","L1c"):
        k=sum(1 for v in byd.values() if any(x["ladder"].get(lvl) for x in v))
        print(f"  ANY-over-deltas {lvl}: {k}/{len(byd)}")
print()
print("--- rows with L1 true anywhere ---")
for r in rows:
    if r["ladder"].get("L1") or r["ladder"].get("L1c"):
        print(r["arm"],r["condition"],r["decode"],r["draw"],json.dumps(r["ladder"]))
        print("   gen:",repr(r["gen"])[:400])
print()
print("--- max lcs_len distribution per arm ---")
for arm in ("clean","rand_ball","rand_rail"):
    R=[r for r in rows if r["arm"]==arm]
    print(arm, collections.Counter(r["ladder"]["lcs_len"] for r in R))
