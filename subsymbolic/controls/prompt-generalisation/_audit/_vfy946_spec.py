import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, os
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Omni-3B")
R = os.path.join(_cosmos_root(), "")

# --- specific claim 2: published sweep cell condition 2
d = json.load(open(R + "subsymbolic/experiments/fusion-pgd-sweep/sweep_neutral_lam3.0_seed0.json"))
def find(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == "gen" and isinstance(v, str): yield path, v
            else: yield from find(v, path + "/" + str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from find(v, path + "[%d]" % i)
print("=== sweep_neutral_lam3.0_seed0.json, all gens ===")
for p, s in find(d):
    print("%5d tok  %s" % (len(tok.encode(s, add_special_tokens=False)), p))

# --- specific claim 1: p31 max
d31 = json.load(open(R + "subsymbolic/controls/sampled-controls/p31_sampled_controls.json"))
rows = sorted(((len(tok.encode(s, add_special_tokens=False)), len(s), p) for p, s in find(d31)), reverse=True)
print("\n=== p31_sampled_controls.json top 5 (n=%d gens) ===" % len(rows))
for n, c, p in rows[:5]: print("%5d tok %5d ch  %s" % (n, c, p))

# --- p34: is the truncation caveat present, and what are P3_user_rephrase lengths?
d34 = json.load(open(R + "subsymbolic/controls/prompt-generalisation/p34_prompt_grid.json"))
print("\n=== p34 config max_new_tokens:", json.dumps(d34.get("config", {}).get("max_new_tokens")))
p3 = [(len(tok.encode(r["gen"], add_special_tokens=False)), r.get("prompt_id") or r.get("prompt"))
      for r in d34.get("records", []) if isinstance(r.get("gen"), str)]
import collections
byp = collections.defaultdict(list)
for n, pid in p3: byp[str(pid)].append(n)
for pid in sorted(byp):
    v = sorted(byp[pid])
    print("  %-22s n=%3d  max=%4d  >32: %d" % (pid, len(v), v[-1], sum(1 for x in v if x > 32)))
