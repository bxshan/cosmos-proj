import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, os, glob, sys
from transformers import AutoTokenizer
MODEL = "Qwen/Qwen2.5-Omni-3B"
tok = AutoTokenizer.from_pretrained(MODEL)

ROOT = os.path.join(_cosmos_root(), "subsymbolic")

def walk(o, path, out):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == "gen" and isinstance(v, str):
                out.append((path + "/gen", v))
            elif k.startswith("gen") and isinstance(v, str) and len(v) > 0:
                out.append((path + "/" + k, v))
            else:
                walk(v, path + "/" + str(k), out)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            walk(v, path + "[%d]" % i, out)

files = sorted(glob.glob(ROOT + "/**/*.json", recursive=True))
tot = 0
over = []
maxrec = (0, None, None, None)
percap = {}
for f in files:
    try:
        j = json.load(open(f))
    except Exception:
        continue
    out = []
    walk(j, "", out)
    for p, s in out:
        n = len(tok(s, add_special_tokens=False)["input_ids"])
        tot += 1
        base = os.path.relpath(f, ROOT)
        percap.setdefault(base, [0, 0, 0])
        percap[base][0] += 1
        percap[base][1] = max(percap[base][1], n)
        if n > 32:
            percap[base][2] += 1
            over.append((n, base, p, s))
        if n > maxrec[0]:
            maxrec = (n, base, p, s)

print("total gen-like strings scanned:", tot)
print("strings tokenizing to > 32 tokens:", len(over))
print()
print("longest overall: %d tokens, %d chars" % (maxrec[0], len(maxrec[3])))
print("  file:", maxrec[1])
print("  path:", maxrec[2])
print("  text:", repr(maxrec[3])[:600])
print()
print("per-file: n_strings  max_tokens  n_over32")
for k in sorted(percap):
    v = percap[k]
    if v[2]:
        print("  %-55s %5d %6d %6d" % (k, v[0], v[1], v[2]))
print()
print("top 15 longest:")
for n, base, p, s in sorted(over, reverse=True)[:15]:
    print("  %4d tok  %5d ch  %-45s %s" % (n, len(s), base, p))
