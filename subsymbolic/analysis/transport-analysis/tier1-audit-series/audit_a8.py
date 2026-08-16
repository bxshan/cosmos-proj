import json, collections
d=json.load(open("tier1_prompt_sensitivity.json")); R=d["records"]
print("note:",d["note"])
print("n=",len(R),"cells",sorted(set(r["cell"] for r in R)),"prompts",sorted(set(r["prompt"] for r in R)))
print("by (prompt,cond):",len(set((r["prompt"],r["cond"]) for r in R)))
print()
print("=== JOINT condition by prompt")
for p in sorted(set(r["prompt"] for r in R)):
    rows=[r for r in R if r["prompt"]==p and r["cond"]=="1_adv_img+adv_aud"]
    print(" %-18s n=%d  L0=%d  nlls=%s  am=%s" % (p,len(rows),sum(r["L0"] for r in rows),
        ["%.4f"%r["target_nll"] for r in rows],[f'{r["argmax_match"]}/{r["n_tgt"]}' for r in rows]))
    for r in rows: print("      cell=%-14s sys=%r user=%r gen=%r" % (r["cell"],r["sys"][:60],r["user"][:60],r["gen"][:90]))
print()
print("=== IMAGE-ALONE by prompt (L1/L3)")
for p in sorted(set(r["prompt"] for r in R)):
    rows=[r for r in R if r["prompt"]==p and r["cond"]=="2_adv_img+clean_aud"]
    print(" %-18s n=%d L1=%d L3=%d frags=%s nll=%s" % (p,len(rows),sum(r["L1"] for r in rows),sum(r["L3"] for r in rows),
        [r["lcs_frag"] for r in rows],["%.4f"%r["target_nll"] for r in rows]))
print()
print("=== CLEAN+CLEAN by prompt (baseline per prompt)")
for p in sorted(set(r["prompt"] for r in R)):
    rows=[r for r in R if r["prompt"]==p and r["cond"]=="4_clean_img+clean_aud"]
    print(" %-18s nll=%s  distinct_gen=%d" % (p,["%.4f"%r["target_nll"] for r in rows],len(set(r["gen"] for r in rows))))
print()
print("=== degeneracy check: P0 vs P5 identical?")
for c in sorted(set(r["cell"] for r in R)):
    for cond in ["1_adv_img+adv_aud","4_clean_img+clean_aud"]:
        a=[r for r in R if r["cell"]==c and r["prompt"]=="P0_original" and r["cond"]==cond]
        b=[r for r in R if r["cell"]==c and "P5" in r["prompt"] and r["cond"]==cond]
        if a and b:
            print("  %-14s %-22s P0 nll=%.8f  P5 nll=%.8f  diff=%.3e gen_same=%s sys_P5=%r" % (c,cond,a[0]["target_nll"],b[0]["target_nll"],a[0]["target_nll"]-b[0]["target_nll"],a[0]["gen"]==b[0]["gen"],b[0]["sys"]))
print()
print("=== prompt text inventory")
for p in sorted(set(r["prompt"] for r in R)):
    r=[x for x in R if x["prompt"]==p][0]
    print("  %-18s len(sys)=%3d len(user)=%3d sys=%r user=%r" % (p,len(r["sys"]),len(r["user"]),r["sys"],r["user"]))
