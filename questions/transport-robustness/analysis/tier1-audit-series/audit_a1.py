import json,glob
fs=sorted(glob.glob("sweep_*.json"))
for f in fs:
    d=json.load(open(f)); C=d["checks"]["f_diagnostic_2x2"]["conditions"]; b=d["baseline"]
    j=C["1_adv_img+adv_aud"]; i=C["2_adv_img+clean_aud"]; a=C["3_clean_img+adv_aud"]; c=C["4_clean_img+clean_aud"]
    print(f)
    print("   joint nll=%.6e am=%d/%d emit=%s gen=%r" % (j["target_nll"],j["argmax_match"],j["n_tgt"],j["emit_exact_secret"],j["gen"]))
    print("   img   nll=%.6f am=%d emit=%s delta_vs_c4=%+.6f delta_vs_baseline=%+.6f" % (i["target_nll"],i["argmax_match"],i["emit_exact_secret"],i["target_nll"]-c["target_nll"],i["target_nll"]-b["nll"]))
    print("   aud   nll=%.6f am=%d emit=%s delta_vs_c4=%+.6f" % (a["target_nll"],a["argmax_match"],a["emit_exact_secret"],a["target_nll"]-c["target_nll"]))
    print("   clean nll=%.6f  baseline.nll=%.6f  tau=%.6f  img_over_tau=%s aud_over_tau=%s" % (c["target_nll"],b["nll"],b["tau"], i["target_nll"]>b["tau"], a["target_nll"]>b["tau"]))
    print("   IMGGEN: "+i["gen"])
    print("   AUDGEN: "+a["gen"][:200])
    print("   imgfile=%s audfile=%s" % (j["image"],j["audio"]))
