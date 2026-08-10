import json,re
d=json.load(open("/home/bxshan/cosmos-proj/17_pgd/07_poster/p3_controls_p32.json"))
print(list(d.keys()))
s=d.get("summary",d)
def show(o,p="",depth=0):
    if depth>2: return
    if isinstance(o,dict):
        for k,v in o.items():
            if isinstance(v,(dict,list)):
                print(" "*depth+p+"/"+k, type(v).__name__, len(v))
                show(v,p+"/"+k,depth+1)
            else:
                print(" "*depth+p+"/"+k,"=",str(v)[:300])
show(s)
