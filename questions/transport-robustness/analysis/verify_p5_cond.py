import json
d=json.load(open("/home/bxshan/cosmos-proj/17_pgd/05_p2/p2_arbitrator.json"))
for x in d["records_frontier"]:
    if x["cell"] in ("priming_lam1.0_seed0","neutral_lam1.0_seed0"):
        print("%-22s cond=%-28s img=%-45s aud=%-40s nll=%.4f gen=%r" % (
            x["cell"],x["cond"],x["img_path"],x["aud_path"],x["target_nll"],x["gen"][:60]))
