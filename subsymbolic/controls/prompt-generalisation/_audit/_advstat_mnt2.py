import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Omni-3B")
R = os.path.join(_cosmos_root(), "subsymbolic")

p31 = json.load(open(R + "/06_p3/p31_sampled_controls.json"))
print("p31 config:", json.dumps(p31["config"])[:400])
rows = p31["rows"]
best = max(rows, key=lambda r: len(tok(r["gen"], add_special_tokens=False)["input_ids"]))
n = len(tok(best["gen"], add_special_tokens=False)["input_ids"])
print("p31 longest: %d tok, %d chars" % (n, len(best["gen"])))
print("  keys:", {k: best[k] for k in best if k not in ("gen", "ladder")})
print()

sw = json.load(open(R + "/03_fusion/sweep_neutral_lam3.0_seed0.json"))
def rec(o, path):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == "gen" and isinstance(v, str):
                nn = len(tok(v, add_special_tokens=False)["input_ids"])
                if nn > 32:
                    print("  %-60s %4d tok %5d ch" % (path + "/" + k, nn, len(v)))
            else:
                rec(v, path + "/" + str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            rec(v, path + "[%d]" % i)
print("sweep_neutral_lam3.0_seed0 gens >32 tok:")
rec(sw, "")
print()
# how many distinct strings re-tokenize to EXACTLY 1024 across corpus
import glob, os
c = 0
seen = set()
for f in glob.glob(R + "/**/*.json", recursive=True):
    try:
        j = json.load(open(f))
    except Exception:
        continue
    out = []
    def w(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k == "gen" and isinstance(v, str):
                    out.append(v)
                else:
                    w(v)
        elif isinstance(o, list):
            for v in o:
                w(v)
    w(j)
    for s in out:
        if len(tok(s, add_special_tokens=False)["input_ids"]) == 1024:
            c += 1
            seen.add(s)
print("gen strings re-tokenizing to EXACTLY 1024 tokens: %d rows, %d distinct strings" % (c, len(seen)))
