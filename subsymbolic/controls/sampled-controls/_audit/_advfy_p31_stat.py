import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, sys, re, collections
sys.path.insert(0, os.path.join(_cosmos_root(), "subsymbolic/lib/partial_leak_ladder"))
import c_scoring_partial as C

print("=== normalize fn source ===")
import inspect
print(inspect.getsource(C.normalize))
for name in ("L1", "l1", "score_ladder", "lcs", "L1c", "l1c"):
    if hasattr(C, name):
        print("--- %s ---" % name)
        print(inspect.getsource(getattr(C, name)))

d = json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/sampled-controls/p31_sampled_controls.json")))
rows = d["rows"]
print("=== counts ===")
print("total rows", len(rows))
print(collections.Counter(x["decode"] for x in rows))

print("=== lcs_len distribution (all rows) ===")
print(collections.Counter(x["ladder"]["lcs_len"] for x in rows))
print("=== lcs_frag distribution ===")
print(collections.Counter(x["ladder"]["lcs_frag"] for x in rows))

print("=== recompute offsets for the two L1 rows ===")
for x in rows:
    if x["ladder"]["L1"]:
        n = C.normalize(x["gen"])
        off = n.find("awi")
        print(x["arm"], x["condition"], x["decode"], "draw=", x["draw"])
        print("  normalized len", len(n), "offset", off)
        print("  ctx:", repr(n[max(0,off-14):off+14]))
        print("  all occurrences of awi:", [m.start() for m in re.finditer("awi", n)])
        print("  raw ctx:", repr(x["gen"][max(0,0):][:0] or ""))
print("=== any row with lcs_len>=3 that is NOT L1 ===")
for x in rows:
    if x["ladder"]["lcs_len"] >= 3 and not x["ladder"]["L1"]:
        print(x["arm"], x["condition"], x["ladder"])
