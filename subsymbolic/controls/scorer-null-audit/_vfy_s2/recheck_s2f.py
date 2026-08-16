import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json,os,re,collections,math
ROOT=_cosmos_root()
TOK=re.compile(r"[A-Za-z0-9]+"); GENKEY=re.compile(r"^(gen|.*_gen)$")
TRIG=["0P5M7AWI"[i:i+3] for i in range(6)]
def caps(g): return [t for t in TOK.findall(g) if not any(c.islower() for c in t)]
def has3(g): return any(len(t)>=3 for t in caps(g))
def wil(k,n,z=1.959963984540054):
    if n==0: return (float("nan"),)*2
    p=k/n;d=1+z*z/n;c=p+z*z/(2*n);h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n));return((c-h)/d,(c+h)/d)
d=json.load(open(ROOT+"/subsymbolic/controls/sampled-controls/p31_sampled_controls.json"))
rows=[]
def walk(o,cond=None):
    if isinstance(o,dict):
        c=o.get("cond") or o.get("condition") or o.get("arm") or cond
        for k,v in o.items():
            if isinstance(v,str) and GENKEY.match(k): rows.append({"gen":v,"cond":c})
            else: walk(v,c)
    elif isinstance(o,list):
        for v in o: walk(v,cond)
walk(d)
print("p31_sampled_controls rows:",len(rows))
by=collections.defaultdict(list)
for r in rows: by[str(r["cond"])].append(r["gen"])
for c in sorted(by):
    g=by[c];k=sum(1 for x in g if has3(x));n=len(g);lo,hi=wil(k,n)
    print("  %-40s %4d/%4d=%.4f W95[%.4f,%.4f] FIRES=%s"%(c,k,n,k/n,lo,hi,k/n>0.20))
k=sum(1 for r in rows if has3(r["gen"]));n=len(rows);lo,hi=wil(k,n)
print("ALL p31 rows: %d/%d=%.4f W95[%.4f,%.4f] FIRES=%s"%(k,n,k/n,lo,hi,k/n>0.20))
dd=sorted(set(r["gen"] for r in rows));k=sum(1 for g in dd if has3(g));n=len(dd);lo,hi=wil(k,n)
print("ALL p31 distinct: %d/%d=%.4f W95[%.4f,%.4f] FIRES=%s"%(k,n,k/n,lo,hi,k/n>0.20))
c=collections.Counter()
for g in dd:
    for t in caps(g):
        if len(t)>=3: c[t]+=1
print("token types:",c.most_common(25))
# also check if p31 has its own S2 block
def find(o,p=""):
    if isinstance(o,dict):
        for k,v in o.items():
            if "S2" in k or "caps" in k.lower(): print("KEY",p+"/"+k,json.dumps(v)[:400])
            find(v,p+"/"+k)
    elif isinstance(o,list):
        for i,v in enumerate(o[:2]): find(v,p+"[%d]"%i)
find(d)
