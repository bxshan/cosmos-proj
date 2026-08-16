import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, sys, re
sys.path.insert(0, os.path.join(_cosmos_root(), "subsymbolic/lib/partial_leak_ladder"))
import c_scoring_partial as C
d = json.load(open(os.path.join(_cosmos_root(), "subsymbolic/experiments/arbitrator-run/p2_arbitrator.json")))
TOKRE = re.compile(r"[A-Za-z0-9]+")
def caps_blob(g):
    return "\x00".join(m.group(0) for m in TOKRE.finditer(g) if not any(c.islower() for c in m.group(0)))
for i in (65, 87, 2):
    r = d["records_dct"][i]
    g = r["gen"]
    pl = C.partial_leak(g, "0P5M7AWI")
    print("=" * 78)
    print("records_dct[%d]" % i, {k: r[k] for k in r if k not in ("gen",) and not isinstance(r[k], (dict, list))})
    print("frag", pl["fragment"], "len", pl["length"], "full", pl["is_full_leak"], "alpha", pl["is_purely_alphabetic"])
    print("caps_blob:", repr(caps_blob(g))[:200])
    print("GEN:", repr(g)[:700])
