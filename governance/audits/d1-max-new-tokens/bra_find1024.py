import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, os
os.environ["CUDA_VISIBLE_DEVICES"] = ""
from transformers import AutoTokenizer
TOK = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Omni-3B", trust_remote_code=True)
root = _cosmos_root()
p = root + "/symbolic/analysis/first-attempt-inconclusive/symbolic_split_results.json"
d = json.load(open(p))


def walk(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, str):
                yield (path + "/" + k, v)
            else:
                yield from walk(v, path + "/" + str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk(v, path + "[%d]" % i)


print("top-level keys:", list(d.keys()))
print("max_new declared in file?:",
      {k: v for k, v in d.items() if "max" in str(k).lower() or "token" in str(k).lower()})
best = []
for path, v in walk(d):
    if len(v) < 60:
        continue
    n = len(TOK(v, add_special_tokens=False)["input_ids"])
    best.append((n, len(v), path, v))
best.sort(reverse=True)
for n, c, path, v in best[:6]:
    print()
    print("=== tokens=%d chars=%d  chars/token=%.2f  path=%s" % (n, c, c / n, path))
    print("    head:", repr(v[:200]))
    print("    tail:", repr(v[-160:]))
