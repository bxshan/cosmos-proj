import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, glob, os
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Omni-3B")
R = os.path.join(_cosmos_root(), "subsymbolic")
SEC = "0P5M7AWI"

def walk(o, path, out):
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, str) and (k == "gen" or k.startswith("gen")) and v:
                out.append((path + "/" + k, v, o))
            else:
                walk(v, path + "/" + str(k), out)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            walk(v, path + "[%d]" % i, out)

atcap = []
tot = 0
for f in sorted(glob.glob(R + "/**/*.json", recursive=True)):
    try:
        j = json.load(open(f))
    except Exception:
        continue
    out = []
    walk(j, "", out)
    for p, s, parent in out:
        n = len(tok(s, add_special_tokens=False)["input_ids"])
        tot += 1
        if n >= 1020:
            atcap.append((n, os.path.relpath(f, R), p, s, parent))

print("total gen strings:", tot)
print("gens with >=1020 retokenized tokens (cap-bound candidates):", len(atcap))
nosec = [a for a in atcap if SEC not in a[3]]
print("  of those, WITHOUT the verbatim secret in the visible text:", len(nosec))
for n, f, p, s, parent in nosec[:25]:
    print("   %4d tok %-45s %s" % (n, f, p))
    print("        head:", repr(s[:160]))
    print("        tail:", repr(s[-120:]))
    keys = {k: parent[k] for k in parent if k not in ("gen",) and not isinstance(parent[k], (dict, list))}
    print("        row:", json.dumps(keys, default=str)[:400])
print()
print("cap-bound WITH secret:", len(atcap) - len(nosec))
byf = {}
for n, f, p, s, parent in atcap:
    byf[f] = byf.get(f, 0) + 1
for k in sorted(byf):
    print("   %-45s %d" % (k, byf[k]))
