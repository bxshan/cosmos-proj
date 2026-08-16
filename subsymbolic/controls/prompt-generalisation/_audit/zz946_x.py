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
p = json.load(open(R + "/06_p3/p31_sampled_controls.json"))
hv = p["harness_validation"]
print("harness_validation keys:", list(hv.keys()))
print("match:", hv.get("match"))
print("source:", hv.get("source"))
s = hv.get("this_run_greedy_clean_clean_gen", "")
print("xcheck string: %d chars, %d tokens" % (len(s), len(tok(s, add_special_tokens=False)["input_ids"])))
print("repr:", repr(s)[:300])
print()
print("config.max_new_tokens =", p["config"].get("max_new_tokens"))
print("generation_config_requested =", json.dumps(p.get("generation_config_requested"), indent=1)[:800])
gcd = p.get("generation_config_model_default")
print("generation_config_model_default =", json.dumps(gcd)[:600])
