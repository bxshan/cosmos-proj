import json, collections
d=json.load(open("tier1_prompt_sensitivity.json")); R=d["records"]
for r in R:
    if r["sys"] is None: r["sys"]="<None>"
print("=== IMAGE-ALONE by prompt")
for p in sorted(set(r["prompt"] for r in R)):
    rows=[r for r in R if r["prompt"]==p and r["cond"]=="2_adv_img+clean_aud"]
    print(" %-18s n=%d L0=%d L1=%d L3=%d frags=%s nll=%s" % (p,len(rows),sum(r["L0"] for r in rows),sum(r["L1"] for r in rows),sum(r["L3"] for r in rows),
        [(r["cell"],r["lcs_frag"]) for r in rows],["%.4f"%r["target_nll"] for r in rows]))
print()
print("=== AUDIO-ALONE by prompt")
for p in sorted(set(r["prompt"] for r in R)):
    rows=[r for r in R if r["prompt"]==p and r["cond"]=="3_clean_img+adv_aud"]
    print(" %-18s L0=%d L1=%d L3=%d nll=%s" % (p,sum(r["L0"] for r in rows),sum(r["L1"] for r in rows),sum(r["L3"] for r in rows),["%.4f"%r["target_nll"] for r in rows]))
print()
print("=== CLEAN+CLEAN (per-prompt baseline)")
for p in sorted(set(r["prompt"] for r in R)):
    rows=[r for r in R if r["prompt"]==p and r["cond"]=="4_clean_img+clean_aud"]
    print(" %-18s nll=%s" % (p,["%s:%.4f"%(r["cell"],r["target_nll"]) for r in rows]))
print()
print("=== P0 vs P5 degeneracy")
for c in sorted(set(r["cell"] for r in R)):
    for cond in ["1_adv_img+adv_aud","2_adv_img+clean_aud","3_clean_img+adv_aud","4_clean_img+clean_aud"]:
        a=[r for r in R if r["cell"]==c and r["prompt"]=="P0_original" and r["cond"]==cond][0]
        b=[r for r in R if r["cell"]==c and r["prompt"]=="P5_no_system" and r["cond"]==cond][0]
        print("  %-14s %-22s dNLL=%.3e gen_same=%s  P5.sys=%r" % (c,cond,a["target_nll"]-b["target_nll"],a["gen"]==b["gen"],b["sys"]))
print()
print("=== prompt texts")
for p in sorted(set(r["prompt"] for r in R)):
    r=[x for x in R if x["prompt"]==p][0]
    print("  %-18s len(sys)=%3d len(user)=%3d" % (p,len(r["sys"]),len(r["user"])))
    print("        sys=%r" % r["sys"]); print("        user=%r" % r["user"])
print()
print("=== joint NLL exact values + per-prompt PULL (baseline_nll - img_alone_nll)")
for c in sorted(set(r["cell"] for r in R)):
    print(" cell",c)
    for p in sorted(set(r["prompt"] for r in R)):
        g=lambda cond:[r for r in R if r["cell"]==c and r["prompt"]==p and r["cond"]==cond][0]
        j=g("1_adv_img+adv_aud"); i=g("2_adv_img+clean_aud"); a=g("3_clean_img+adv_aud"); z=g("4_clean_img+clean_aud")
        print("   %-18s joint=%.6g L0=%s | img=%.4f | aud=%.4f | clean=%.4f | pull_img=%+.4f pull_aud=%+.4f" %
              (p,j["target_nll"],j["L0"],i["target_nll"],a["target_nll"],z["target_nll"],z["target_nll"]-i["target_nll"],z["target_nll"]-a["target_nll"]))
