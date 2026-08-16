import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, os, re, sys, collections
sys.path.insert(0, os.path.join(_cosmos_root(), "subsymbolic/lib/partial_leak_ladder"))
import c_scoring_partial as C

ROOT = os.path.join(_cosmos_root(), "subsymbolic")
SEC = "0P5M7AWI"
TOKRE = re.compile(r"[A-Za-z0-9]+")

def caps_blob(gen):
    return "\x00".join(m.group(0) for m in TOKRE.finditer(gen)
                       if not any(c.islower() for c in m.group(0)))

def subs3(s):
    return {s[i:i+3] for i in range(len(s)-2)}

def L1c(gen):
    b = caps_blob(gen)
    return any(t in b for t in subs3(SEC))

GENKEYS = {"gen", "generation", "output", "text", "response", "gen_text", "completion"}
rows = []
def walk(o, path, f):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in GENKEYS and isinstance(v, str):
                rows.append((f, path + "/" + k, v))
            else:
                walk(v, path + "/" + k, f)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            walk(v, path + "/[%d]" % i, f)

SKIP = {"a_rescore_all_stages.json", "p2_dryrun_cpu.json"}
files = []
for dp, dn, fn in os.walk(ROOT):
    for x in fn:
        if x.endswith(".json") and x not in SKIP:
            files.append(os.path.join(dp, x))
for f in sorted(files):
    try:
        d = json.load(open(f))
    except Exception:
        continue
    walk(d, "", os.path.relpath(f, ROOT))

print("files scanned:", len(files), "gen-strings found:", len(rows))
seen = set()
hits = []
for f, p, g in rows:
    key = (f, g)
    pl = C.partial_leak(g, SEC)
    l1 = pl["length"] >= 3 and not pl["is_full_leak"]
    l0 = pl["is_full_leak"]
    if (l1 or l0):
        hits.append((f, p, g, pl, l0, L1c(g)))

# L1 fires, L1c does not  -> the false-alarm set the claim characterizes
fa = [h for h in hits if not h[4] and not h[5]]
print()
print("=== L1-hit / L1c-miss / not-a-full-leak  (n=%d) ===" % len(fa))
ctxs = collections.Counter()
for f, p, g, pl, l0, l1c in fa:
    nt = C.normalize(g)
    off = nt.find(pl["fragment"])
    ctx = nt[max(0, off-12):off+12]
    ctxs[(pl["fragment"], ctx)] += 1
    print("%-52s %-28s frag=%s ctx=%r" % (f[:52], p[-28:], pl["fragment"], ctx))
print()
print("=== distinct (fragment, context) among L1 false alarms ===")
for k, v in ctxs.most_common():
    print(v, k)
