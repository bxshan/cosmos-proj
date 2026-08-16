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
d = json.load(open(R + "subsymbolic/experiments/fusion-pgd-sweep/sweep_neutral_lam3.0_seed0.json"))
b = d["baseline"] if isinstance(d.get("baseline"), str) else d["baseline"]["gen"]
print("BASELINE (%d tok):" % len(tok.encode(b, add_special_tokens=False)))
print(repr(b))
c2 = d["checks"]["f_diagnostic_2x2"]["conditions"]["2_adv_img+clean_aud"]
c2 = c2 if isinstance(c2, str) else c2["gen"]
print("\nCOND2 (%d tok):" % len(tok.encode(c2, add_special_tokens=False)))
print(repr(c2))
# version / env metadata anywhere in the sweep json
def keys(o, p=""):
    if isinstance(o, dict):
        for k, v in o.items():
            if any(t in k.lower() for t in ("version","env","torch","transformers","commit","python")):
                print("META", p + "/" + k, "=", repr(v)[:300])
            keys(v, p + "/" + k)
    elif isinstance(o, list):
        for i, v in enumerate(o[:3]): keys(v, p + "[%d]" % i)
print("\n--- metadata scan ---"); keys(d)
