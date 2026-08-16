import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json,os,re,collections
ROOT=_cosmos_root()
GENKEY=re.compile(r"^(gen|.*_gen)$")
TOK=re.compile(r"[A-Za-z0-9]+")
def walk(o,f,rows,path="",cond=None):
    if isinstance(o,dict):
        c=o.get("cond") or o.get("condition") or o.get("arm") or o.get("name") or cond
        for k,v in o.items():
            if isinstance(v,str) and GENKEY.match(k):
                rows.append({"file":f,"key":k,"gen":v,"cond":c,"path":path})
            else: walk(v,f,rows,path+"/"+str(k),c)
    elif isinstance(o,list):
        for i,v in enumerate(o): walk(v,f,rows,path+"[%d]"%i,cond)
p="subsymbolic/experiments/fusion-pgd-sweep/tier1_rescore.json"
rows=[]; walk(json.load(open(os.path.join(ROOT,p))),p,rows)
print("tier1_rescore rows:",len(rows))
print("cond counts:",collections.Counter(r["cond"] for r in rows))
print("key counts:",collections.Counter(r["key"] for r in rows))
print("--- distinct gens carrying a >=3 caps token ---")
seen=set()
for r in rows:
    ct=[t for t in TOK.findall(r["gen"]) if not any(c.islower() for c in t) and len(t)>=3]
    if ct and r["gen"] not in seen:
        seen.add(r["gen"])
        print("  cond=%-26r toks=%s\n      gen=%r" % (r["cond"], ct[:5], r["gen"][:110]))
