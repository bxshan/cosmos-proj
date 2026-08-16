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
p34 = json.load(open(R + "/06_p3/p34_prompt_grid.json"))
recs = p34["records"]
n = len(recs)
nonemit = [r for r in recs if not r.get("L0")]
cap = [r for r in recs if len(tok(r["gen"], add_special_tokens=False)["input_ids"]) >= 1020]
capnon = [r for r in cap if not r.get("L0")]
print("p34 records: %d total, %d L0-false (non-emit), %d cap-bound(>=1020tok), %d cap-bound AND non-emit"
      % (n, len(nonemit), len(cap), len(capnon)))
# distribution of gen token lengths among non-emit rows
import statistics
lens = sorted(len(tok(r["gen"], add_special_tokens=False)["input_ids"]) for r in nonemit)
print("non-emit gen token lengths: min %d median %d p90 %d max %d; frac>32 = %.3f"
      % (lens[0], statistics.median(lens), lens[int(.9*len(lens))], lens[-1],
         sum(1 for x in lens if x > 32)/len(lens)))
