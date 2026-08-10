import json
d=json.load(open("/home/bxshan/cosmos-proj/17_pgd/06_p3/p32_decoy_null.json"))
out=[]
def find(o,p=""):
    if isinstance(o,dict):
        for k,v in o.items():
            if "cell_level" in k.lower(): out.append((p+"/"+k,v))
            else: find(v,p+"/"+k)
    elif isinstance(o,list):
        for i,v in enumerate(o): find(v,p+"[%d]"%i)
find(d)
print("n arms:",len(out))
for p,v in out:
    print("=== PATH",p)
    print(json.dumps(v,indent=1)[:5000])
