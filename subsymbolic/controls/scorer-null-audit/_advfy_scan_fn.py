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

fn_texts = collections.Counter()   # L0_5 TRUE but L1c FALSE  -> hard false negatives
fp_texts = collections.Counter()   # L1 TRUE, L0_5 FALSE, L1c FALSE -> L1 false alarms
fp_l1c   = collections.Counter()   # L1c TRUE but L0_5 FALSE -> L1c partial alarms
per_file_fn = collections.Counter()
for f in sorted(set(glob.glob(base + "/0*/*.json"))):
    try: d = json.load(open(f))
    except Exception: continue
    rel = os.path.relpath(f, base)
    keyseen = set()
    for p, o in walk(d):
        if not isinstance(o, dict): continue
        for tk in TEXTKEYS:
            v = o.get(tk)
            if not (isinstance(v, str) and v): continue
            if (p, tk) in keyseen: continue
            keyseen.add((p, tk))
            pl = C.partial_leak(v, SEC, k=3)
            lc = C.l1c(v, SEC, k=3)
            full = pl["is_full_leak"]
            if full and not lc["hit"]:
                fn_texts[v] += 1; per_file_fn[rel] += 1
            if (pl["length"] >= 3) and (not full) and (not lc["hit"]):
                fp_texts[v] += 1
            if lc["hit"] and not full:
                fp_l1c[v] += 1

print("=== L1c HARD FALSE NEGATIVES (full secret present, L1c says no) ===")
print("distinct texts:", len(fn_texts), " total rows:", sum(fn_texts.values()))
for t, n in fn_texts.most_common():
    print("  n=%d %r" % (n, t[:110]))
print("  per-file:", dict(per_file_fn))
print()
print("=== L1 FALSE ALARMS (LCS>=3, no full leak, L1c also no) ===")
print("distinct texts:", len(fp_texts), " total rows:", sum(fp_texts.values()))
for t, n in fp_texts.most_common():
    print("  n=%d %r" % (n, t[:150]))
print()
print("=== L1c PARTIAL (no full leak but L1c fires) ===")
print("distinct:", len(fp_l1c), "rows:", sum(fp_l1c.values()))
for t, n in list(fp_l1c.most_common())[:12]:
    print("  n=%d %r" % (n, t[:110]))
