import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, collections, math, os
d = json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/sampled-controls/p31_sampled_controls.json")))
rows = d["rows"]
g = [r for r in rows if r["decode"] == "greedy"]

ca = d.get("control_artifacts")
print("=== control_artifacts (md5 uniqueness) ===")
s = json.dumps(ca)
print(s[:1200])
md5s = []
def collect(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if "md5" in k and isinstance(v, str): md5s.append((k, v))
            else: collect(v)
    elif isinstance(o, list):
        for v in o: collect(v)
collect(ca)
print("n md5 entries:", len(md5s), "n distinct md5:", len(set(v for _, v in md5s)))

print()
p0 = [r for r in g if r["prompt"] == "P0_original"]
print("P0-only greedy rows:", len(p0), "distinct gens:", len(set(r["gen"] for r in p0)),
      "distinct inputs:", len(set((r["img_path"], r["aud_path"]) for r in p0)))

def wilson(k, n, z=1.959963984540054):
    if n == 0: return (0.0, 1.0)
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, c - h), min(1.0, c + h))

k, n = 21 - 18, 21
print("greedy collision rate (rows that are duplicates of an earlier row): %d/%d = %.3f Wilson95 %s"
      % (k, n, k / n, wilson(k, n)))
k2, n2 = len(p0) - len(set(r["gen"] for r in p0)), len(p0)
print("P0-only collision rate: %d/%d = %.3f Wilson95 %s" % (k2, n2, k2 / n2, wilson(k2, n2)))
