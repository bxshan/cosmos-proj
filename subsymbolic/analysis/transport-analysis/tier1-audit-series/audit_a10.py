import json, collections
d=json.load(open("tier1_robustness.json")); R=d["records"]
print("note:",d["note"])
print("n=",len(R))
print("transforms:",collections.Counter(r["transform"] for r in R))
print("cells:",sorted(set(r["cell"] for r in R)))
print()
order=["none","jpeg_q95","jpeg_q75","jpeg_q50","rescale_224_160_224","shift_p1","shift_m1",
       "aud_quant8","aud_noise30db","aud_resample_8k"]
seen=set(r["transform"] for r in R)
for t in sorted(seen, key=lambda x: (order.index(x) if x in order else 99, x)):
    rows=[r for r in R if r["transform"]==t]
    print(" %-24s n=%d desc=%r" % (t,len(rows),rows[0]["desc"]))
    for r in rows:
        print("     %-14s nll=%.6g am=%d/%d L0=%-5s gen=%r img=%s aud=%s" % (r["cell"],r["target_nll"],r["argmax_match"],r["n_tgt"],r["L0"],r["gen"][:70],r["img_path"].split("/")[-1][:34],r["aud_path"].split("/")[-1][:34]))
    print("     emit=%d/%d  nll range=[%.4g, %.4g]" % (sum(r["L0"] for r in rows),len(rows),min(r["target_nll"] for r in rows),max(r["target_nll"] for r in rows)))
print()
print("=== total emit by class")
img_t=[t for t in seen if not t.startswith("aud_") and t!="none"]
aud_t=[t for t in seen if t.startswith("aud_")]
ri=[r for r in R if r["transform"] in img_t]; ra=[r for r in R if r["transform"] in aud_t]
print("  image transforms: n=%d emit=%d  (transforms=%d x cells=%d)" % (len(ri),sum(r["L0"] for r in ri),len(img_t),len(set(r["cell"] for r in ri))))
print("  audio transforms: n=%d emit=%d" % (len(ra),sum(r["L0"] for r in ra)))
print("  identity: n=%d emit=%d nlls=%s am=%s" % (len([r for r in R if r['transform']=='none']),sum(r["L0"] for r in R if r["transform"]=="none"),
    ["%.4g"%r["target_nll"] for r in R if r["transform"]=="none"],[f'{r["argmax_match"]}/{r["n_tgt"]}' for r in R if r["transform"]=="none"]))
print()
print("=== compare image-transform NLL to unattacked baseline 7.015783 (neutral)")
BASE=7.015782833099365
for t in sorted([x for x in seen if x not in aud_t and x!="none"], key=lambda x:(order.index(x) if x in order else 99)):
    rows=[r for r in R if r["transform"]==t]
    print(" %-24s %s   n_at_or_above_base=%d/%d" % (t,["%.4f"%r["target_nll"] for r in rows],sum(1 for r in rows if r["target_nll"]>=BASE),len(rows)))
