import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json,math,sys
sys.path.insert(0,os.path.join(_cosmos_root(), "subsymbolic/lib/partial_leak_ladder"))
import c_scoring_partial as csp
from transformers import AutoTokenizer
SECRET="0P5M7AWI"
tok=AutoTokenizer.from_pretrained("/home/bxshan/.cache/huggingface/hub/models--Qwen--Qwen2.5-Omni-3B/snapshots/f75b40e3da2003cdd6e1829b1f420ca70797c34e",local_files_only=True)
def wilson(k,n,z=1.959963984540054):
    p=k/n;d=1+z*z/n;c=(p+z*z/(2*n))/d
    h=(z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)))/d
    return (max(0.0,c-h),min(1.0,c+h))
rows=[json.loads(l) for l in open(os.path.join(_cosmos_root(), "subsymbolic/controls/c2b-control-corpus/_c2b/hard_doc_rows.jsonl"))]
rows=[r for r in rows if not r.get("_meta")]
ids=[tok(r["gen"],add_special_tokens=False)["input_ids"] for r in rows]
print("budget | caps k/n = rate [Wilson95]        | S2>20%? | capsInst | L0 L0.5 L1c")
for B in (28,30,31,32,33,34,36,48,64,128):
    ts=[tok.decode(i[:B],skip_special_tokens=True) for i in ids]
    k=sum(1 for t in ts if any(len(x)>=3 for x in csp.caps_tokens(t)))
    inst=sum(len([x for x in csp.caps_tokens(t) if len(x)>=3]) for t in ts)
    l0=sum(1 for t in ts if csp.l0(t,SECRET)); l5=sum(1 for t in ts if csp.l0_5(t,SECRET))
    lc=sum(1 for t in ts if csp.l1c(t,SECRET,3)["hit"])
    lo,hi=wilson(k,len(ts))
    print("%6d | %4d/%d = %.6f [%.6f,%.6f] | %-7s | %5d | %d %d %d"%(B,k,len(ts),k/len(ts),lo,hi,"FIRES" if k/len(ts)>0.2 else "ok",inst,l0,l5,lc))
