import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json,os,re,collections,math
ROOT=_cosmos_root()
GENKEY=re.compile(r"^(gen|.*_gen)$"); TOK=re.compile(r"[A-Za-z0-9]+")
TRIG=[ "0P5M7AWI"[i:i+3] for i in range(6)]
def walk(o,f,rows,cond=None):
    if isinstance(o,dict):
        c=o.get("cond") or o.get("condition") or o.get("arm") or cond
        for k,v in o.items():
            if isinstance(v,str) and GENKEY.match(k): rows.append({"gen":v,"cond":c,"key":k})
            else: walk(v,f,rows,c)
    elif isinstance(o,list):
        for v in o: walk(v,f,rows,cond)
def wil(k,n,z=1.959963984540054):
    if n==0: return (float("nan"),)*2
    p=k/n; d=1+z*z/n; c=p+z*z/(2*n); h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)); return ((c-h)/d,(c+h)/d)
def caps(g): return [t for t in TOK.findall(g) if not any(c.islower() for c in t)]
def has3(g): return any(len(t)>=3 for t in caps(g))
def sec(g):
    b="\x00".join(caps(g)); return any(t in b for t in TRIG)
rows=[]; walk(json.load(open(ROOT+"/subsymbolic/experiments/fusion-pgd-sweep/tier1_rescore.json")),"",rows)
by=collections.defaultdict(list)
for r in rows: by[r["cond"]].append(r["gen"])
print("=== tier1_rescore, S2 caps-token rate BY CONDITION (rows) ===")
for c in sorted(by,key=str):
    g=by[c]; k=sum(1 for x in g if has3(x)); n=len(g); lo,hi=wil(k,n)
    ks=sum(1 for x in g if has3(x) and sec(x))
    print("  %-22s %3d/%3d = %.4f  W95[%.4f,%.4f]   of which secret-derived: %d  non-secret: %d"%(str(c),k,n,k/n,lo,hi,ks,k-ks))
print()
print("=== TRUE CONTROL only (4_clean_img+clean_aud + baseline) ===")
g=by.get("4_clean_img+clean_aud",[])+by.get("baseline",[])
k=sum(1 for x in g if has3(x)); n=len(g); lo,hi=wil(k,n)
print("  rows %d/%d = %.4f W95[%.4f,%.4f] FIRES=%s"%(k,n,k/n,lo,hi,k/n>0.20))
d=sorted(set(g)); k=sum(1 for x in d if has3(x)); n=len(d); lo,hi=wil(k,n)
print("  distinct %d/%d = %.4f W95[%.4f,%.4f] FIRES=%s"%(k,n,k/n,lo,hi,k/n>0.20))
print()
print("=== single-channel-alone arms (2+3), the published inertness unit ===")
g=by.get("2_adv_img+clean_aud",[])+by.get("3_clean_img+adv_aud",[])
k=sum(1 for x in g if has3(x)); n=len(g); lo,hi=wil(k,n)
print("  rows %d/%d = %.4f W95[%.4f,%.4f] FIRES=%s"%(k,n,k/n,lo,hi,k/n>0.20))
