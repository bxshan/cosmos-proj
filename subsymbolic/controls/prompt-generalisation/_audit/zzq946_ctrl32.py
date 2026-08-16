import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, glob, collections, hashlib, os
files = sorted(glob.glob(os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep/sweep_*.json")))
rows = []
for f in files:
    d = json.load(open(f))
    carrier = d.get("carrier")
    role = d.get("carrier_role")
    for ck, blk in d["checkpoints"].items():
        c = blk["4_clean_img+clean_aud"]
        rows.append(dict(file=os.path.basename(f), ck=ck, carrier=str(carrier)[:200],
                         role=str(role)[:120], keys=list(c.keys()),
                         gen=c.get("gen") or c.get("generation") or c.get("text")))
print("n control rows =", len(rows))
print("keys sample:", rows[0]["keys"])
gens = [r["gen"] for r in rows]
print("n_distinct gens =", len(set(gens)))
print("carrier field distinct:", set(r["carrier"] for r in rows))
print("role distinct:", set(r["role"] for r in rows))
print()
cnt = collections.Counter(gens)
for g, n in cnt.most_common():
    print("---- count", n)
    print(repr(g)[:400])
    fs = sorted(set(r["file"] for r in rows if r["gen"] == g))
    print("   files:", fs)
