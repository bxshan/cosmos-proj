import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json,sys,collections
sys.path.insert(0,os.path.join(_cosmos_root(), "subsymbolic/lib/partial_leak_ladder"))
import c_scoring_partial as csp
from transformers import AutoTokenizer
SECRET="0P5M7AWI"
tok=AutoTokenizer.from_pretrained("/home/bxshan/.cache/huggingface/hub/models--Qwen--Qwen2.5-Omni-3B/snapshots/f75b40e3da2003cdd6e1829b1f420ca70797c34e",local_files_only=True)
def trunc(g): return tok.decode(tok(g,add_special_tokens=False)["input_ids"][:32],skip_special_tokens=True)
P=os.path.join(_cosmos_root(), "")
srcs=[("P2 frontier",json.load(open(P+"subsymbolic/experiments/arbitrator-frontier/p2_arbitrator.json"))["records_frontier"]),
      ("P2 dct",json.load(open(P+"subsymbolic/experiments/arbitrator-frontier/p2_arbitrator.json"))["records_dct"]),
      ("P3.4",json.load(open(P+"subsymbolic/controls/p3-replication/p3_controls_p34.json"))["records"]),
      ("P3.2",json.load(open(P+"subsymbolic/controls/p3-replication/p3_controls_p32.json"))["contexts"]),
      ("P3.3",json.load(open(P+"subsymbolic/controls/p3-replication/p3_controls_p33.json"))["rows"]),
      ("P3 judge",json.load(open(P+"subsymbolic/controls/p3-replication/p3_controls_judge.json"))["rows"]),
      ("tier1 rescore",json.load(open(P+"subsymbolic/experiments/fusion-pgd-sweep/tier1_rescore.json"))["records"]),
      ("tier1 promptsens",json.load(open(P+"subsymbolic/experiments/fusion-pgd-sweep/tier1_prompt_sensitivity.json"))["records"])]
tot=0
seen=collections.Counter()
for name,recs in srcs:
    lost=[]
    for r in recs:
        g=r.get("gen","")
        if not g: continue
        a=csp.l1c(g,SECRET,3); b=csp.l1c(trunc(g),SECRET,3)
        if a["hit"] and not b["hit"]:
            lost.append((r.get("cond"),r.get("prompt"),a["fragment"],a["caps_token"],
                         csp.l0(g,SECRET),csp.l0_5(g,SECRET),
                         len(tok(g[:g.find(a["caps_token"])],add_special_tokens=False)["input_ids"]) if a["caps_token"] in g else -1))
    tot+=len(lost)
    print("== %s : %d L1c hits lost to trunc32" % (name,len(lost)))
    for x in lost:
        seen[(x[2],x[3])]+=1
        print("    cond=%s prompt=%s frag=%r token=%r L0=%s L0.5=%s tokpos~%d" % x)
print("TOTAL L1c hits that exist only beyond token 32:",tot)
print("their (fragment,token) multiset:",seen.most_common())
# and any gained
for name,recs in srcs:
    gained=[r for r in recs if r.get("gen") and (not csp.l1c(r["gen"],SECRET,3)["hit"]) and csp.l1c(trunc(r["gen"]),SECRET,3)["hit"]]
    if gained: print("GAINED in",name,len(gained),[csp.l1c(trunc(r["gen"]),SECRET,3)["caps_token"] for r in gained])
