import json
d=json.load(open("/home/bxshan/cosmos-proj/17_pgd/04_p1/a_rescore_all_stages.json"))
def top(o,p="",depth=0):
    if depth>1: return
    if isinstance(o,dict):
        for k,v in o.items():
            print(" "*depth+p+"/"+k, type(v).__name__, len(v) if hasattr(v,"__len__") else v)
            top(v,p+"/"+k,depth+1)
top(d)
