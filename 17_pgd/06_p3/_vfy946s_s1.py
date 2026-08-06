import json
p='/home/bxshan/cosmos-proj/17_pgd/06_p3/p34_prompt_grid.json'
d=json.load(open(p))
def walk(o,pre='',depth=0):
    if depth>3: return
    if isinstance(o,dict):
        for k,v in o.items():
            t=type(v).__name__
            n=len(v) if isinstance(v,(list,dict,str)) else ''
            print(f"{pre}{k} :{t} {n}")
            if isinstance(v,(dict,)) and depth<3: walk(v,pre+'  ',depth+1)
            elif isinstance(v,list) and v and isinstance(v[0],dict) and depth<3:
                print(f"{pre}  [0] keys: {list(v[0].keys())}")
    return
walk(d)
