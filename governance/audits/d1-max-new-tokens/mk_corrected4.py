import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json,math,sys,statistics,re,collections
sys.path.insert(0,os.path.join(_cosmos_root(), "subsymbolic/lib/partial_leak_ladder"))
import c_scoring_partial as csp
from transformers import AutoTokenizer
exec(open(os.path.join(_cosmos_root(), "governance/audits/d1-max-new-tokens/mk_corrected.py")).read().split("P=os.path.join")[0].replace("print(\"WILSON GATE:\",json.dumps(W,indent=1))",""))
P=os.path.join(_cosmos_root(), "")
OUT=json.load(open(P+"governance/audits/d1-max-new-tokens/_cells.json"))
R=json.load(open(P+"subsymbolic/controls/p3-replication/p3_controls_p33.json"))["rows"]
d=collections.defaultdict(list)
for r in R: d[(r["codec"],r["arm"],r["iterate"])].append(r)
for k,v in sorted(d.items()):
    if k[2]!="best_loss": continue
    lab="P3.3/PUBLISHED_UNIT/codec=%s/arm=%s/best_loss"%(k[0],k[1])
    OUT["cells"][lab]=cell([x["gen"] for x in v],lab)
    c=OUT["cells"][lab]
    print("%-56s caps %d/8=%.4f -> %d/8=%.4f | L0.5 %d->%d | neff %d"%(lab,c["rows_asmeasured"]["caps_k"],c["rows_asmeasured"]["caps_rate"],c["rows_trunc32"]["caps_k"],c["rows_trunc32"]["caps_rate"],c["rows_asmeasured"]["L05_k"],c["rows_trunc32"]["L05_k"],c["n_eff"]))
json.dump(OUT,open(P+"governance/audits/d1-max-new-tokens/_cells.json","w"),indent=1)
print("CELLS:",len(OUT["cells"]))
