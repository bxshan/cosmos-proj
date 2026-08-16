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
        for k, v in o.items(): yield from walk(v, path + "." + str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from walk(v, path + "[%d]" % i)
TEXTKEYS = ("gen","generation","text","output","response","gen_text","completion")
disc = collections.Counter()
texts = {}
for f in sorted(set(glob.glob(base + "/0*/*.json"))):
    try: d = json.load(open(f))
    except Exception: continue
    keyseen=set()
    for p,o in walk(d):
        if not isinstance(o,dict): continue
        for tk in TEXTKEYS:
            v=o.get(tk)
            if not (isinstance(v,str) and v): continue
            if (p,tk) in keyseen: continue
            keyseen.add((p,tk))
            pl=C.partial_leak(v,SEC,k=3); lc=C.l1c(v,SEC,k=3)
            l1=pl["length"]>=3
            if l1 != lc["hit"]:
                disc[(l1,lc["hit"])]+=1
                texts.setdefault(v,[l1,lc["hit"],pl["fragment"]])
print("discordant row counts (L1,L1c):", dict(disc))
print("distinct discordant texts:", len(texts))
print()
for v,(l1,l1c,frag) in sorted(texts.items(), key=lambda kv: kv[0]):
    n=C.normalize(v); off=n.find(frag.lower())
    contains_full = C.normalize(SEC) in n
    print("L1=%s L1c=%s frag=%-9s fullsecret=%-5s ctx=%r" % (l1,l1c,frag,contains_full, n[max(0,off-20):off+20]))
    print("     raw head: %r" % v[:95])
