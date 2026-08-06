import json,collections
P="/home/bxshan/cosmos-proj/17_pgd/04_p1/a_rescore_all_stages.json"
d=json.load(open(P))
print("top keys:",list(d.keys()))
for k in d:
    v=d[k]
    if isinstance(v,list): print(k,"list len",len(v))
    elif isinstance(v,dict): print(k,"dict keys",list(v.keys())[:25])
    else: print(k,repr(v)[:200])
