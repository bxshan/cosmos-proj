import json
d=json.load(open("/home/bxshan/cosmos-proj/17_pgd/06_p3/p31_sampled_controls.json"))
def walk(o,p="",depth=0):
    if depth>3: return
    if isinstance(o,dict):
        for k,v in o.items():
            if isinstance(v,(dict,list)):
                print(p+"/"+k, type(v).__name__, len(v))
                walk(v,p+"/"+k,depth+1)
            else:
                print(p+"/"+k,"=",repr(v)[:140])
    elif isinstance(o,list):
        if o and isinstance(o[0],(dict,list)):
            walk(o[0],p+"[0]",depth+1)
walk(d)
