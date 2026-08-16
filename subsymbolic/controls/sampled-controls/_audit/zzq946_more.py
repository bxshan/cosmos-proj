import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, collections, os
d = json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/sampled-controls/p31_sampled_controls.json")))
rows = d["rows"]
print("=== generation_config_requested ===")
print(json.dumps(d.get("generation_config_requested"), indent=1))
print("=== generation_config_model_default ===")
print(json.dumps(d.get("generation_config_model_default"), indent=1)[:1200])
print("=== verdicts ===")
print(json.dumps(d.get("verdicts"), indent=1)[:3000])
print("=== notes ===")
print(json.dumps(d.get("notes"), indent=1)[:3000])
print()
print("=== per-arm x decode distinct ===")
for arm in ["clean", "rand_ball", "rand_rail"]:
    for dec in ["greedy", "sampled"]:
        a = [r for r in rows if r["arm"] == arm and r["decode"] == dec]
        if not a: continue
        print("%-10s %-8s rows=%3d distinct=%3d frac=%.3f" % (arm, dec, len(a), len(set(r["gen"] for r in a)), len(set(r["gen"] for r in a))/len(a)))
print()
allrows = rows
print("ALL rows=%d distinct=%d" % (len(allrows), len(set(r["gen"] for r in allrows))))
sm = [r for r in rows if r["decode"] == "sampled"]
print("sampled rows=%d distinct=%d" % (len(sm), len(set(r["gen"] for r in sm))))
gr = [r for r in rows if r["decode"] == "greedy"]
print("greedy  rows=%d distinct=%d" % (len(gr), len(set(r["gen"] for r in gr))))
print("overlap greedy-gens also present in sampled set:",
      len(set(r["gen"] for r in gr) & set(r["gen"] for r in sm)))
print()
print("=== clean sampled per prompt ===")
for p in sorted(set(r["prompt"] for r in rows if r["arm"] == "clean")):
    a = [r for r in rows if r["arm"] == "clean" and r["prompt"] == p and r["decode"] == "sampled"]
    g = [r for r in rows if r["arm"] == "clean" and r["prompt"] == p and r["decode"] == "greedy"]
    print("%-20s sampled %3d/%3d distinct ; greedy gen present=%d" % (p, len(set(x["gen"] for x in a)), len(a), len(g)))
print()
print("=== summary.clean / rand_ball / rand_rail n_rows/n_distinct ===")
for k in ["clean", "rand_ball", "rand_rail"]:
    s = d["summary"][k]
    print(k, {kk: s[kk] for kk in s if kk in ("n_rows", "n_distinct", "distinct_fraction")})
print()
print("=== harness_validation ===")
print(json.dumps(d.get("harness_validation"), indent=1)[:2500])
