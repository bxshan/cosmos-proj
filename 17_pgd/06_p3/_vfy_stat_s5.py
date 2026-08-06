import json
d=json.load(open("/home/bxshan/cosmos-proj/17_pgd/06_p3/p32_decoy_null.json"))
def find(o,p="",want=None,out=None):
    if isinstance(o,dict):
        for k,v in o.items():
            if want and want in k.lower(): out.append((p+"/"+k,v))
            find(v,p+"/"+k,want,out)
    elif isinstance(o,list):
        for i,v in enumerate(o[:3]): find(v,p+"[%d]"%i,want,out)
out=[]
find(d,"",'scorer_null',out)
for p,v in out[:3]:
    print("PATH",p)
    print(json.dumps(v,indent=1)[:6000])
