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
TARGETS = ["subsymbolic/experiments/fusion-pgd-sweep/tier1_prompt_sensitivity.json", "subsymbolic/experiments/fusion-pgd-sweep/tier1_robustness.json",
           "subsymbolic/analysis/rescore-all-stages/a_rescore_all_stages.json", "subsymbolic/experiments/arbitrator-run/p2_arbitrator.json",
           "subsymbolic/experiments/codec-axis/p33_codec_axis.json", "subsymbolic/controls/prompt-generalisation/p34_prompt_grid.json"]
seen = set()
for rel in TARGETS:
    f = os.path.join(base, rel)
    d = json.load(open(f))
    print("\n############ %s" % rel)
    keyseen = set()
    for p, o in walk(d):
        if not isinstance(o, dict): continue
        for tk in TEXTKEYS:
            v = o.get(tk)
            if not (isinstance(v, str) and v): continue
            if (p, tk) in keyseen: continue
            keyseen.add((p, tk))
            pl = C.partial_leak(v, SEC, k=3)
            if pl["length"] < 3: continue
            lc = C.l1c(v, SEC, k=3)
            if lc["hit"]: continue
            n = C.normalize(v)
            off = n.find(pl["fragment"].lower())
            sig = n[max(0, off-18):off+18]
            if sig in seen: continue
            seen.add(sig)
            # locate raw context: find the raw span by walking chars
            idx, cnt = 0, 0
            for i, ch in enumerate(v):
                if re.match(r"[a-z0-9]", ch.lower()) and ch.lower() in "abcdefghijklmnopqrstuvwxyz0123456789":
                    if cnt == off:
                        idx = i; break
                    cnt += 1
            raw = v[max(0, idx-45):idx+55]
            print("  PATH %s.%s" % (p, tk))
            print("  frag=%r  L1c=%s  caps_tokens=%s" % (pl["fragment"], lc["hit"], C.caps_tokens(v)[:12]))
            print("  RAW: %r" % raw)
            meta = {k: o[k] for k in ("arm","condition","prompt","channel","transform","cell","stage","source","decode","variant","label","tag","name","id") if k in o}
            print("  META:", meta)
