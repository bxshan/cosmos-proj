import json
d=json.load(open("/home/bxshan/cosmos-proj/17_pgd/06_p3/p32_decoy_null.json"))
pa=d["target_specificity_part_a"]["per_cell"]
for tag in ["sweep_neutral_lam3.0_seed0","sweep_neutral_lam3.0_seed2"]:
    for cond in ["1_adv_img+adv_aud","2_adv_img+clean_aud","3_clean_img+adv_aud"]:
        print("=== %s | %s" % (tag,cond))
        print(repr(pa[tag]["conditions"][cond]["gen"]))
        print()
xc=d["target_specificity_part_a"]["published_crosscheck"]
print("CROSSCHECK note:",xc["note"])
print("n_compared",xc["n_compared"],"max_abs_nll_diff",xc["max_abs_nll_diff"],"n_gen_identical",xc["n_gen_identical"],"PASS",xc["PASS"])
print("sample row:",json.dumps(xc["rows"][0],indent=1)[:1200])
