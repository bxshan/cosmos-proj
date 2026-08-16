import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json,glob,os,statistics as st
P=os.path.join(_cosmos_root(), "")
d=json.load(open(P+"subsymbolic/experiments/arbitrator-run/p2_arbitrator.json"))
print("cells entry:", json.dumps(d["cells"],indent=1)[:2000])
conds=set(x["cond"] for x in d["records_transport"])
print("transport conds:",conds)
print("transport variants:",sorted(set((x.get("arm"),x.get("transform")) for x in d["records_transport"]))[:30])
# hunt for any carrier-alone / clean baseline NLL anywhere
for f in sorted(glob.glob(P+"subsymbolic/experiments/fusion-pgd-sweep/*.json"))+sorted(glob.glob(P+"subsymbolic/experiments/fusion-pgd-sweep/**/*.json",recursive=True)):
    print("FUS JSON", f, os.path.getsize(f))
