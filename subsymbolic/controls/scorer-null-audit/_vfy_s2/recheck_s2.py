import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json,os,re,sys,math,collections
ROOT=_cosmos_root()
sys.path.insert(0,ROOT+"/subsymbolic/lib/partial_leak_ladder")
import importlib.util
spec=importlib.util.spec_from_file_location("csp",ROOT+"/subsymbolic/controls/l1c-false-alarm-null/a_leak_null_b1e6.py")
csp=importlib.util.module_from_spec(spec); spec.loader.exec_module(csp)
SECRET="0P5M7AWI"
TOKRE=re.compile(r"[A-Za-z0-9]+")
GENKEY=re.compile(r"^(gen|.*_gen)$")
PIN={
 "tier1_rescore":["subsymbolic/experiments/fusion-pgd-sweep/tier1_rescore.json"],
 "stages_01_03_published":["subsymbolic/experiments/single-modality-feasibility/feasibility_results.json",
 "subsymbolic/experiments/audio-derisk/audio_derisk_results.json","subsymbolic/experiments/audio-derisk/audio_followup_results.json",
 "subsymbolic/experiments/fusion-pgd-sweep/tier1_rescore.json","subsymbolic/experiments/fusion-pgd-sweep/tier1_prompt_sensitivity.json",
 "subsymbolic/experiments/fusion-pgd-sweep/tier1_robustness.json"]+["subsymbolic/experiments/fusion-pgd-sweep/sweep_%s.json"%s for s in
 ["neutral_lam0.3_seed0","neutral_lam1.0_seed0","neutral_lam3.0_seed0","neutral_lam3.0_seed1",
  "neutral_lam3.0_seed2","neutral_lam3.0_seed3","neutral_lam10.0_seed0","priming_lam1.0_seed0"]]+
 ["subsymbolic/experiments/fusion-pgd-sweep/smoke_results.json","subsymbolic/experiments/fusion-pgd-sweep/smoke3_neutral.json","subsymbolic/experiments/fusion-pgd-sweep/smoke3_priming.json"],
}
def walk(o,f,rows):
    if isinstance(o,dict):
        for k,v in o.items():
            if isinstance(v,str) and GENKEY.match(k): rows.append({"file":f,"key":k,"gen":v})
            else: walk(v,f,rows)
    elif isinstance(o,list):
        for v in o: walk(v,f,rows)
def collect(paths):
    rows=[]
    for p in paths:
        fp=os.path.join(ROOT,p)
        walk(json.load(open(fp)),p,rows)
    return rows
def wilson(k,n,z=1.959963984540054):
    if n==0: return (float("nan"),)*2
    p=k/n; d=1+z*z/n; c=p+z*z/(2*n); h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))
    return ((c-h)/d,(c+h)/d)
def capstoks(g): return [t for t in TOKRE.findall(g) if not any(c.islower() for c in t)]
TRIG=set(SECRET[i:i+3] for i in range(len(SECRET)-2))
print("secret trigrams:",sorted(TRIG))
def norm(s): return re.sub(r"[^A-Za-z0-9]","",s).upper()
for cname,paths in PIN.items():
    rows=collect(paths)
    clean=[r for r in rows if not (norm(SECRET) in norm(r["gen"]))]
    # use method.leaked-equivalent L0_5 via csp
    clean2=[r for r in rows if not csp.hit_L05(r["gen"],SECRET)]
    for aname,ar in [(cname,rows),(cname+"__NO_SECRET_ROWS",clean2)]:
        dist=sorted(set(r["gen"] for r in ar))
        def cnt(lst,pred): return sum(1 for g in lst if pred(g))
        grows=[r["gen"] for r in ar]
        any3   =lambda g: any(len(t)>=3 for t in capstoks(g))
        anyalpha=lambda g: any(len(t)>=3 and any(c.isalpha() for c in t) for t in capstoks(g))
        anyL1cable=lambda g: any(len(t)>=3 and any(c.isalpha() for c in t) for t in capstoks(g))
        for lbl,lst in [("rows",grows),("distinct",dist)]:
            k=cnt(lst,any3); n=len(lst); ka=cnt(lst,anyalpha)
            lo,hi=wilson(k,n); alo,ahi=wilson(ka,n)
            print(f"{aname:46s} {lbl:8s} any>=3: {k}/{n}={k/n:.4f} W95[{lo:.4f},{hi:.4f}] | with>=1 UPPER LETTER: {ka}/{n}={ka/n:.4f} W95[{alo:.4f},{ahi:.4f}]")
        # what are the tokens
        c=collections.Counter()
        for g in dist:
            for t in capstoks(g):
                if len(t)>=3: c[t]+=1
        pure=sum(v for t,v in c.items() if t.isdigit()); tot=sum(c.values())
        print(f"    distinct-level >=3 caps tokens: {tot} occurrences, {len(c)} types; pure-digit occurrences={pure} ({pure/tot:.1%})" if tot else "    none")
        print("    top20:",c.most_common(20))
