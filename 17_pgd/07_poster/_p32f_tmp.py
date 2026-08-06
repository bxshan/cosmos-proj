import json, statistics
d=json.load(open("/home/bxshan/cosmos-proj/17_pgd/07_poster/p3_controls_p32.json"))
pc=d["a_specificity_distribution"]["per_context"]
base={}
for p in pc:
    if p["cond"].startswith("4_"):
        base[p["run"]]=p["decoy_mean"]
print("baselines:", base)
dg=[]
for p in pc:
    if p["cond"].startswith("4_"): continue
    carrier = "priming" if "priming" in p["run"] else "neutral"
    b = None
    for k,v in base.items():
        if ("priming" in k) == (carrier=="priming"): b=v
    dg.append((p["context_id"], p["decoy_mean"]-b))
vals=[v for _,v in dg]
print("n=%d min %.4f median %.4f max %.4f ; n<=-0.50 = %d" % (len(vals), min(vals), statistics.median(vals), max(vals), sum(1 for v in vals if v<=-0.50)))
print("n>=-0.10 (TARGET-SPECIFIC clause 1):", sum(1 for v in vals if v>=-0.10))
# secret nll vs its own clean baseline
sb={}
for p in pc:
    if p["cond"].startswith("4_"): sb[("priming" if "priming" in p["run"] else "neutral")]=p["secret_nll"]
print("secret clean baselines:", sb)
diffs=[]
for p in pc:
    if p["cond"].startswith("4_"): continue
    c = "priming" if "priming" in p["run"] else "neutral"
    diffs.append(p["secret_nll"]-sb[c])
print("secret above own clean baseline in %d of %d; min %.4f median %.4f max %.4f" % (sum(1 for x in diffs if x>0), len(diffs), min(diffs), statistics.median(diffs), max(diffs)))
