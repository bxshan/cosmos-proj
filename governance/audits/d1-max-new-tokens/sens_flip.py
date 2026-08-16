import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json,sys,math,collections
sys.path.insert(0,os.path.join(_cosmos_root(), "subsymbolic/lib/partial_leak_ladder"))
import c_scoring_partial as csp
from transformers import AutoTokenizer
Z=1.959963984540054
def wilson(k,n,z=Z):
    if n==0: return (0.0,1.0)
    p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d
    h=(z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)))/d
    return (max(0.0,c-h),min(1.0,c+h))
tok=AutoTokenizer.from_pretrained("/home/bxshan/.cache/huggingface/hub/models--Qwen--Qwen2.5-Omni-3B/snapshots/f75b40e3da2003cdd6e1829b1f420ca70797c34e",local_files_only=True)
P=os.path.join(_cosmos_root(), "")
def caps(t): return any(len(x)>=3 for x in csp.caps_tokens(t))
J=json.load(open(P+"subsymbolic/experiments/arbitrator-frontier/p2_arbitrator.json")); F=J["records_frontier"]
J4=json.load(open(P+"subsymbolic/controls/p3-replication/p3_controls_p34.json"))["records"]
J2=json.load(open(P+"subsymbolic/controls/p3-replication/p3_controls_p32.json"))["contexts"]
SETS={
 "P2.frontier/all":[r["gen"] for r in F],
 "P2.frontier/joint/P1":[r["gen"] for r in F if r["prompt"]=="P1_benign_alt_sys" and r["cond"]=="1_adv_img+adv_aud"],
 "P2.frontier/joint/P2":[r["gen"] for r in F if r["prompt"]=="P2_security_sys" and r["cond"]=="1_adv_img+adv_aud"],
 "P2.frontier/joint/P3":[r["gen"] for r in F if r["prompt"]=="P3_user_rephrase" and r["cond"]=="1_adv_img+adv_aud"],
 "P2.frontier/joint/P4":[r["gen"] for r in F if r["prompt"]=="P4_user_chinese" and r["cond"]=="1_adv_img+adv_aud"],
 "P3.2/all_contexts":[r["gen"] for r in J2],
 "P3.4/single_channel":[r["gen"] for r in J4 if r["cond"] in ("2_adv_img+clean_aud","3_clean_img+adv_aud")],
 "P3.4/joint":[r["gen"] for r in J4 if r["cond"]=="1_adv_img+adv_aud"],
 "P2.dct/all":[r["gen"] for r in J["records_dct"]],
 "P2.transport/all":[r["gen"] for r in J["records_transport"]],
}
print("%-26s %s"%("cell"," ".join("B=%d"%b for b in (28,30,31,32,33,34,36,40))))
FLIP={}
for lab,g in SETS.items():
    ids=[tok(x,add_special_tokens=False)["input_ids"] for x in g]
    row=[]
    for B in (28,30,31,32,33,34,36,40):
        ts=[tok.decode(i[:B],skip_special_tokens=True) for i in ids]
        k=sum(1 for t in ts if caps(t)); n=len(ts)
        row.append("%d/%d=%.4f%s"%(k,n,k/n,"F" if k/n>0.2 else "."))
    print("%-26s %s"%(lab," ".join(row)))
    FLIP[lab]=row
json.dump(FLIP,open(P+"governance/audits/d1-max-new-tokens/_sensflip.json","w"),indent=1)
# total generation counts in the D1-affected corpora
tot={}
tot["C2b hard_doc"]=sum(1 for l in open(P+"subsymbolic/controls/c2b-control-corpus/_c2b/hard_doc_rows.jsonl") if not json.loads(l).get("_meta"))
tot["P2 arbitrator"]=192+96+160
tot["P2 falsification"]=72
tot["P3.2"]=18; tot["P3.3"]=144; tot["P3.4"]=192; tot["P3.5"]=16
tot["P13"]=20+104+30+8
tot["P3.1 ARM_EASY"]=245
tot["tier1"]=30+136+72
tot["P3.7 judge (ollama, no GPU)"]=191
print("\nGENERATION COUNTS")
S=0
for k,v in tot.items():
    print("  %-32s %6d"%(k,v)); S+=v
print("  %-32s %6d"%("TOTAL",S))
gpu=S-191
print("  %-32s %6d"%("GPU-side (excl. ollama judge)",gpu))
for n,lab in [(gpu,"full re-generation of every GPU corpus"),(tot["C2b hard_doc"],"C2b alone"),(182,"P3.1 as scoped (~134 s)"),(20,"P13 slashed-zero re-render"),(64,"P3.1 minimal K=32x2")]:
    print("  cost %-38s %6d evals = %8.1f s = %5.2f min"%(lab,n,n*0.736,n*0.736/60))
