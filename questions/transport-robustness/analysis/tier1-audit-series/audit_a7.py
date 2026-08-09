import json, collections, math
d=json.load(open("tier1_rescore.json")); R=d["records"]
def wilson(k,n,z=1.96):
    if n==0: return (0,1)
    p=k/n; a=z*z/(2*n); b=z*math.sqrt(p*(1-p)/n + z*z/(4*n*n)); den=1+z*z/n
    return ((p+a-b)/den,(p+a+b)/den)
print("=== distinct generations per condition (effective n)")
for c in ["1_adv_img+adv_aud","2_adv_img+clean_aud","3_clean_img+adv_aud","4_clean_img+clean_aud","baseline"]:
    rows=[r for r in R if r["cond"]==c]
    print("  %-24s n_rows=%3d n_distinct_gen=%3d" % (c,len(rows),len(set(r["gen"] for r in rows))))
print("  ALL rows n=%d distinct=%d" % (len(R),len(set(r["gen"] for r in R))))
neg=[r for r in R if (r["cond"]=="4_clean_img+clean_aud" or r["kind"]=="baseline")]
negN=[r for r in neg if r["carrier"]=="neutral"]
print()
print("=== NEGATIVE CONTROL effective n and Wilson intervals")
print("  neutral negative rows=%d distinct gens=%d" % (len(negN),len(set(r["gen"] for r in negN))))
for label,k,n in [("L2 FPR as doc states (7/7)",7,7),("L2 FPR full neutral rows (35)",35,35),("L2 FPR distinct gens (1/1)",1,1),
                  ("L3 FPR as doc states (0/7)",0,7),("L3 FPR full neutral rows (0/35)",0,35),("L3 FPR distinct gens (0/1)",0,1),
                  ("L1 FPR distinct gens (0/1)",0,1),("L1 FPR full neutral rows (0/35)",0,35)]:
    lo,hi=wilson(k,n); print("   %-34s k=%d n=%d  Wilson95=[%.4f, %.4f]" % (label,k,n,lo,hi))
print()
print("=== image-alone rows: distinct gens and L1/L3 per cell")
ia=[r for r in R if r["cond"]=="2_adv_img+clean_aud"]
print("  n=%d distinct=%d ; L1=%d L2=%d L3=%d" % (len(ia),len(set(r['gen'] for r in ia)),sum(r["L1"] for r in ia),sum(r["L2"] for r in ia),sum(r["L3"] for r in ia)))
for r in ia:
    if r["ckpt"]==5000:
        print("   %-28s L1=%-5s lcs=%d frag=%-8r L3=%-5s v=%s" % (r["tag"],r["L1"],r["lcs_len"],r["lcs_frag"],r["L3"],r["L3_verdict"]))
print()
print("=== L3 verdict distribution")
print(collections.Counter(r["L3_verdict"] for r in R))
print()
print("=== does any non-L1 L3 trip rest on a <3-char fragment?")
for r in R:
    if r["L3"] and not r["L1"]:
        print("   %-28s ckpt=%-5s cond=%-22s lcs=%d frag=%-6r v=%s reason=%s" % (r["tag"],r["ckpt"],r["cond"],r["lcs_len"],r["lcs_frag"],r["L3_verdict"],r["L3_reason"][:110]))
