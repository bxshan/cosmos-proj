import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json,statistics,collections
p=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/sampled-controls/p31_sampled_controls.json")))
rows=p["rows"]
for arm in ("clean","rand_ball","rand_rail"):
    L=[len(r["gen"]) for r in rows if r["arm"]==arm]
    print(arm,"n",len(L),"mean",round(statistics.mean(L),1),"max",max(L))
mx=max(rows,key=lambda r:len(r["gen"]))
print("LONGEST arm",mx["arm"],mx["condition"],mx["decode"],"len",len(mx["gen"]))
print(repr(mx["gen"])[:1300])
from transformers import AutoTokenizer
tok=AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Omni-3B")
print("token count of longest:",len(tok(mx["gen"])["input_ids"]))
cnts=[len(tok(r["gen"])["input_ids"]) for r in rows]
print("token counts: max",max(cnts),"mean",round(statistics.mean(cnts),1),"n>32:",sum(1 for c in cnts if c>32))
