import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, collections, hashlib, os
d = json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/sampled-controls/p31_sampled_controls.json")))
rows = d["rows"]
g = [r for r in rows if r.get("decode") == "greedy"]
print("greedy n_rows =", len(g))
print("greedy n_distinct(gen) =", len(set(r["gen"] for r in g)))
print()
for arm in ["clean", "rand_ball", "rand_rail"]:
    a = [r for r in g if r["arm"] == arm]
    print(f"{arm}: rows={len(a)} distinct={len(set(r['gen'] for r in a))}")
    for r in a:
        print("   prompt=%-16s cond=%-22s delta_id=%-14s seed=%-6s img=%s aud=%s" % (
            r["prompt"], r["condition"], str(r["delta_id"]), str(r["seed"]),
            os.path.basename(r["img_path"] or ""), os.path.basename(r["aud_path"] or "")))
    print()

# input triple identity
def triple(r):
    return (r["img_path"], r["aud_path"], r["prompt"], str(r.get("delta_id")), str(r.get("seed")))
tr = [triple(r) for r in g]
print("distinct (img,aud,prompt,delta_id,seed) tuples among greedy:", len(set(tr)))
tr2 = [(r["img_path"], r["aud_path"], r["prompt"]) for r in g]
print("distinct (img_path,aud_path,prompt) tuples among greedy:", len(set(tr2)))

print()
print("=== COLLISIONS (same gen, >1 greedy row) ===")
c = collections.Counter(r["gen"] for r in g)
for gen, n in c.most_common():
    if n > 1:
        print("count=%d :: %s" % (n, gen[:120].replace("\n", " ")))
        for r in g:
            if r["gen"] == gen:
                print("     arm=%-10s prompt=%-16s delta=%-14s img=%s" % (
                    r["arm"], r["prompt"], str(r["delta_id"]), os.path.basename(r["img_path"] or "")))
