import json, sys, re
sys.path.insert(0, "/home/bxshan/cosmos-proj/17_pgd/04_p1")
import c_scoring_partial as C
d = json.load(open("/home/bxshan/cosmos-proj/17_pgd/05_p2/p2_arbitrator.json"))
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
