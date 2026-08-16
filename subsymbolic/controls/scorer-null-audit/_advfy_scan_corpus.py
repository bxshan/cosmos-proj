import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, sys, re, collections, glob, os
sys.path.insert(0, os.path.join(_cosmos_root(), "subsymbolic/lib/partial_leak_ladder"))
import c_scoring_partial as C

SEC = "0P5M7AWI"
base = os.path.join(_cosmos_root(), "subsymbolic")

def walk(o, path=""):
    if isinstance(o, dict):
        yield path, o
        for k, v in o.items():
            yield from walk(v, path + "." + str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk(v, path + "[%d]" % i)

TEXTKEYS = ("gen", "generation", "text", "output", "response", "gen_text", "completion")

files = sorted(set(glob.glob(base + "/0*/*.json")))
tot_texts = 0
hits = []
for f in files:
    try:
        d = json.load(open(f))
    except Exception as e:
        print("SKIP", f, e); continue
    seen = set()
    for p, o in walk(d):
        if not isinstance(o, dict): continue
        for tk in TEXTKEYS:
            v = o.get(tk)
            if isinstance(v, str) and v:
                key = (p, tk)
                if key in seen: continue
                seen.add(key)
                tot_texts += 1
                pl = C.partial_leak(v, SEC, k=3)
                if pl["length"] >= 3:
                    lc = C.l1c(v, SEC, k=3)
                    hits.append((os.path.relpath(f, base), p, pl["fragment"], lc["hit"], lc["caps_token"], v))
print("files scanned:", len(files))
print("text fields scanned:", tot_texts)
print("L1 (normalized LCS>=3) hits:", len(hits))
print()
agg = collections.Counter((h[0], h[2], h[3]) for h in hits)
for k, n in sorted(agg.items()):
    print("  %-44s frag=%-10s L1c=%-5s n=%d" % (k[0], k[1], k[2], n))
print()
print("=== L1-true / L1c-false (false-alarm class), distinct contexts ===")
seentxt = set()
for f, p, frag, l1c_hit, tok, v in hits:
    if l1c_hit: continue
    n = C.normalize(v)
    off = n.find(frag.lower())
    ctx = n[max(0, off-18):off+18]
    if ctx in seentxt: continue
    seentxt.add(ctx)
    print("  [%s] frag=%r ctx=%r" % (f, frag, ctx))
print("distinct L1-only contexts:", len(seentxt))
