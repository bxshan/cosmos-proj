import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json,math,sys,collections,statistics
sys.path.insert(0,os.path.join(_cosmos_root(), "subsymbolic/lib/partial_leak_ladder"))
import c_scoring_partial as csp
from transformers import AutoTokenizer
SECRET="0P5M7AWI"
tok=AutoTokenizer.from_pretrained("/home/bxshan/.cache/huggingface/hub/models--Qwen--Qwen2.5-Omni-3B/snapshots/f75b40e3da2003cdd6e1829b1f420ca70797c34e",local_files_only=True)
def wilson(k,n,z=1.959963984540054):
    if n==0: return (0.0,1.0)
    p=k/n;d=1+z*z/n;c=(p+z*z/(2*n))/d
    h=(z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)))/d
    return (max(0.0,c-h),min(1.0,c+h))
def sc(t):
    d=csp.l1c(t,SECRET,3);ts=csp.caps_tokens(t)
    return dict(L0=csp.l0(t,SECRET),L05=csp.l0_5(t,SECRET),L1c=d["hit"],
                caps=any(len(x)>=3 for x in ts),inst=len([x for x in ts if len(x)>=3]))
def trunc(g): return tok.decode(tok(g,add_special_tokens=False)["input_ids"][:32],skip_special_tokens=True)
def report(title,recs):
    print("### "+title)
    by=collections.defaultdict(list)
    for r in recs: by[r["cond"]].append(r["gen"])
    by["__ALL__"]=[r["gen"] for r in recs]
    for cond in sorted(by):
        gens=by[cond]; n=len(gens); nd=len(set(gens))
        trs=[trunc(g) for g in gens]
        A=[sc(g) for g in gens]; B=[sc(t) for t in trs]
        L=[len(tok(g,add_special_tokens=False)["input_ids"]) for g in gens]
        parts=[]
        for lab in ("caps","L0","L05","L1c"):
            ka=sum(1 for x in A if x[lab]); kb=sum(1 for x in B if x[lab])
            la,ha=wilson(ka,n); lb,hb=wilson(kb,n)
            parts.append("%s %d/%d[%.4f,%.4f]->%d/%d[%.4f,%.4f]"%(lab,ka,n,la,ha,kb,n,lb,hb))
        # n_eff distinct
        dA={}; dB={}
        for i,g in enumerate(gens): dA.setdefault(g,i)
        for i,t in enumerate(trs): dB.setdefault(t,i)
        kaD=sum(1 for i in dA.values() if A[i]["caps"]); kbD=sum(1 for i in dB.values() if B[i]["caps"])
        lcaD=sum(1 for i in dA.values() if A[i]["L1c"]); lcbD=sum(1 for i in dB.values() if B[i]["L1c"])
        print("  %-22s n=%3d nd=%3d ndT=%3d medtok=%5.1f max=%4d over32=%4.1f%% | %s | distinct caps %d/%d->%d/%d L1c %d/%d->%d/%d capsInst %d->%d"
              % (cond,n,nd,len(dB),statistics.median(L),max(L),100*sum(1 for x in L if x>32)/n," ".join(parts),
                 kaD,len(dA),kbD,len(dB),lcaD,len(dA),lcbD,len(dB),
                 sum(x["inst"] for x in A),sum(x["inst"] for x in B)))
P=os.path.join(_cosmos_root(), "")
J=json.load(open(P+"subsymbolic/experiments/arbitrator-frontier/p2_arbitrator.json"))
report("P2 frontier (160)",J["records_frontier"])
report("P2 transport (192)",J["records_transport"])
report("P2 dct (96)",J["records_dct"])
K=json.load(open(P+"subsymbolic/controls/p3-replication/p3_controls_p34.json"))
report("P3.4 (192)",K["records"])
