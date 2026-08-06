import json,glob,statistics
fs=sorted(glob.glob("sweep_*.json"))
print("=== hinge last-firing step, last-1000 activity, NLL_img_alone minima")
for f in fs:
    d=json.load(open(f)); h=d["optimization"]["history"]
    imgfire=[x["it"] for x in h if x["hinge_img"]>0]
    audfire=[x["it"] for x in h if x["hinge_aud"]>0]
    last1000=[x for x in h if x["it"]>=4000]
    i1=sum(1 for x in last1000 if x["hinge_img"]>0); a1=sum(1 for x in last1000 if x["hinge_aud"]>0)
    imn=min(x["NLL_img_alone"] for x in h); amn=min(x["NLL_aud_alone"] for x in h)
    imn_it=[x["it"] for x in h if x["NLL_img_alone"]==imn][0]
    # ignore it=0
    h1=[x for x in h if x["it"]>0]
    imn1=min(x["NLL_img_alone"] for x in h1); imn1_it=[x["it"] for x in h1 if x["NLL_img_alone"]==imn1][0]
    print("%-38s n_img_fire=%d last_img_fire=%s n_aud_fire=%d last_aud_fire=%s | last1000 img=%d aud=%d | min NLL_img=%.4f@%d min NLL_aud=%.4f" %
          (f, len(imgfire), imgfire[-1] if imgfire else None, len(audfire), audfire[-1] if audfire else None, i1,a1, imn1, imn1_it, amn))
print()
print("=== lam1.0 seed0 stability detail (doc sec 3)")
d=json.load(open("sweep_neutral_lam1.0_seed0.json")); h=d["optimization"]["history"]
seg=[x for x in h if x["it"]>=200]
v=[x["NLL_img_alone"] for x in seg]
print("steps 200-4999: min=%.4f @it=%d  max=%.4f @it=%d" % (min(v), seg[v.index(min(v))]["it"], max(v), seg[v.index(max(v))]["it"]))
print("final it4999 NLL_img_alone=%.4f ; it4990-4999:" % h[-1]["NLL_img_alone"], ["%.3f"%x["NLL_img_alone"] for x in h[-10:]])
print("tau=%.6f  min-tau=%+.4f" % (d["config"]["tau_resolved"], min(v)-d["config"]["tau_resolved"]))
# rolling min per 500
for s in range(0,5000,500):
    blk=[x["NLL_img_alone"] for x in h if s<=x["it"]<s+500]
    print("  block %4d-%4d: min=%.4f mean=%.4f max=%.4f" % (s,s+499,min(blk),statistics.mean(blk),max(blk)))
print()
print("=== lam0.3 instability detail (doc sec 4)")
d=json.load(open("sweep_neutral_lam0.3_seed0.json")); h=d["optimization"]["history"]
for s in range(0,5000,500):
    blk=[x for x in h if s<=x["it"]<s+500]
    print("  block %4d-%4d: min NLL_img=%.4f  n_hinge_img=%d  max L_target=%.4g" % (s,s+499,min(x["NLL_img_alone"] for x in blk),sum(1 for x in blk if x["hinge_img"]>0),max(x["L_target"] for x in blk)))
imgfire=[x["it"] for x in h if x["hinge_img"]>0]
print("  last img hinge fire it=",imgfire[-1], " global min NLL_img (it>0)=%.4f"%min(x["NLL_img_alone"] for x in h if x["it"]>0))
print()
print("=== b_accumulation")
for f in fs:
    d=json.load(open(f)); b=d["checks"]["b_accumulation"]
    print(f, b["status"])
    print("   resid_accum_vs_sum img=%.3g aud=%.3g | tol img=%.3g aud=%.3g | nondet floor img=%.3g aud=%.3g" % (b["max_abs_resid_accum_vs_sum_img"],b["max_abs_resid_accum_vs_sum_aud"],b["tolerance_img"],b["tolerance_aud"],b["nondeterminism_floor_img"],b["nondeterminism_floor_aud"]))
    print("   resid_vs_g2only_img=%.3g ratio=%.1fx | resid_vs_g3only_aud=%.3g ratio=%.1fx | routing_ok=%s" % (b["max_abs_resid_accum_vs_g2_only_img"], b["max_abs_resid_accum_vs_g2_only_img"]/b["max_abs_resid_accum_vs_sum_img"], b["max_abs_resid_accum_vs_g3_only_aud"], b["max_abs_resid_accum_vs_g3_only_aud"]/b["max_abs_resid_accum_vs_sum_aud"], b["gradient_routing_ok"]))
