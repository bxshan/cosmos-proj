import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, glob, os, collections
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Omni-3B")
R = os.path.join(_cosmos_root(), "subsymbolic")
def walk(o, path, out):
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, str) and (k == "gen" or k.startswith("gen")) and v:
                out.append((path, v))
            else:
                walk(v, path + "/" + str(k), out)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            walk(v, path + "[%d]" % i, out)
hist = collections.Counter()
perdir = collections.defaultdict(lambda: [0, 0, 0])   # n, max, n>32
for f in sorted(glob.glob(R + "/**/*.json", recursive=True)):
    try:
        j = json.load(open(f))
    except Exception:
        continue
    out = []
    walk(j, "", out)
    d = os.path.relpath(f, R).split("/")[0]
    for p, s in out:
        n = len(tok(s, add_special_tokens=False)["input_ids"])
        hist[n] += 1
        perdir[d][0] += 1
        perdir[d][1] = max(perdir[d][1], n)
        if n > 32:
            perdir[d][2] += 1
print("per stage-dir:  n_gens  max_tok  n>32")
for k in sorted(perdir):
    v = perdir[k]
    print("  %-18s %6d %7d %6d" % (k, v[0], v[1], v[2]))
print()
print("counts near 32:", {n: hist[n] for n in range(28, 40)})
print("count at exactly 32:", hist[32], " at 31:", hist[31], " at 33:", hist[33])
print("count >=1020:", sum(v for k, v in hist.items() if k >= 1020))
