import json,re
d=json.load(open("/home/bxshan/cosmos-proj/17_pgd/03_fusion/tier1_rescore.json"))
def walk(o,path=""):
    if isinstance(o,dict):
        for k,v in o.items(): yield from walk(v,path+"/"+k)
    elif isinstance(o,list):
        for i,v in enumerate(o): yield from walk(v,path+"/[%d]"%i)
    else:
        yield path,o
for p,v in walk(d):
    if isinstance(v,str) and ("AWILOS" in v or "AWIROS" in v):
        print(p,"->",repr(v)[:400])
