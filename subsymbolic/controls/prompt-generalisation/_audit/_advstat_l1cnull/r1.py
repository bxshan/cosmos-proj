import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, random, math
from collections import Counter
D = os.path.join(_cosmos_root(), "subsymbolic/controls/prompt-generalisation/p34_prompt_grid.json")
d = json.load(open(D))
recs = d["records"]
cells = [c["tag"] for c in d["cells"]]
SECRET = d["secret"] if isinstance(d.get("secret"), str) else d["secret"].get("value")
print("SECRET repr:", repr(d["secret"])[:200])
