import json,glob,statistics
fs=sorted(glob.glob("sweep_*.json"))
print("=== candidate 'separation' ratios")
for f in fs:
    b=json.load(open(f))["checks"]["b_accumulation"]
    print("%-38s g1i=%.4g g2i=%.4g g3i=%.4g | g1a=%.4g g2a=%.4g g3a=%.4g | probeLt=%.6f probeI=%.6f probeA=%.6f" %
      (f,b["g1_img_norm"],b["g2_img_norm"],b["g3_img_norm"],b["g1_aud_norm"],b["g2_aud_norm"],b["g3_aud_norm"],
       b["probe_L_target"],b["probe_NLL_img_alone"],b["probe_NLL_aud_alone"]))
    print("     img: resid/floor=%.2f resid/tol=%.2f  g2only/tol=%.1f  aud: resid/floor=%.2f resid/tol=%.2f g3only/tol=%.1f" %
      (b["max_abs_resid_accum_vs_sum_img"]/b["nondeterminism_floor_img"], b["max_abs_resid_accum_vs_sum_img"]/b["tolerance_img"],
       b["max_abs_resid_accum_vs_g2_only_img"]/b["tolerance_img"],
       b["max_abs_resid_accum_vs_sum_aud"]/b["nondeterminism_floor_aud"], b["max_abs_resid_accum_vs_sum_aud"]/b["tolerance_aud"],
       b["max_abs_resid_accum_vs_g3_only_aud"]/b["tolerance_aud"]))
    print("     note:",b["note"][:300])
print()
print("=== lam1.0 seed0: band + trend")
d=json.load(open("sweep_neutral_lam1.0_seed0.json")); h=d["optimization"]["history"]
for lo in (200,205,210,220,250,300):
    seg=[x["NLL_img_alone"] for x in h if x["it"]>=lo]
    print("  band from %d: [%.4f, %.4f]" % (lo,min(seg),max(seg)))
seg=[(x["it"],x["NLL_img_alone"]) for x in h if x["it"]>=1000]
n=len(seg); mx=sum(a for a,_ in seg)/n; my=sum(b for _,b in seg)/n
sxy=sum((a-mx)*(b-my) for a,b in seg); sxx=sum((a-mx)**2 for a,_ in seg)
slope=sxy/sxx
resid=[b-(my+slope*(a-mx)) for a,b in seg]
sd=statistics.stdev([b for _,b in seg])
se=(sum(r*r for r in resid)/(n-2)/sxx)**0.5
print("  OLS slope over it>=1000: %.3e nats/step  (t=%.2f)  per-1000-steps=%.4f  per-step SD=%.4f" % (slope, slope/se, slope*1000, sd))
seg2=[(x["it"],x["NLL_img_alone"]) for x in h if x["it"]>=2500]
n2=len(seg2); mx2=sum(a for a,_ in seg2)/n2; my2=sum(b for _,b in seg2)/n2
slope2=sum((a-mx2)*(b-my2) for a,b in seg2)/sum((a-mx2)**2 for a,_ in seg2)
print("  OLS slope over it>=2500: %.3e nats/step per-1000=%.4f" % (slope2, slope2*1000))
