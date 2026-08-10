import json
d=json.load(open("/home/bxshan/cosmos-proj/17_pgd/06_p3/p32_decoy_null.json"))
pa=d["target_specificity_part_a"]["per_cell"]
RUNGS=["L0","L0_5","L1c","L1_upper_RETIRED","L1_norm_RETIRED"]
conds=set()
for tag,c in pa.items():
    for cond,v in c["conditions"].items():
        conds.add(cond)
        s=v["gen_scored_vs_real_secret"]
        flags=[r for r in RUNGS if s.get(r)]
        print("%-32s %-22s %-55s frag=%r tok=%r" % (tag,cond,str(flags),s.get("L1c_frag"),s.get("L1c_token")))
print()
print("CONDITIONS SEEN:",sorted(conds))
print()
# recompute cell-level T for single channel arm
sc=["2_adv_img+clean_aud","3_clean_img+adv_aud"]
for r in RUNGS:
    T=sum(1 for tag,c in pa.items() if any(c["conditions"][k]["gen_scored_vs_real_secret"].get(r) for k in sc if k in c["conditions"]))
    print("single-channel cell T for",r,"=",T)
for r in RUNGS:
    T=sum(1 for tag,c in pa.items() if any(v["gen_scored_vs_real_secret"].get(r) for v in c["conditions"].values()))
    print("all-cond cell T for",r,"=",T)
