import json, math, collections
Z=1.959963984540054
def w(k,n):
    if n==0: return (0.0,1.0)
    p=k/n; d=1+Z*Z/n; c=(p+Z*Z/(2*n))/d
    h=Z*math.sqrt(p*(1-p)/n+Z*Z/(4*n*n))/d
    return (max(0.0,c-h),min(1.0,c+h))
def rows(o):
    out=[]
    def go(x):
        if isinstance(x,list):
            for y in x: go(y)
        elif isinstance(x,dict):
            if "gen" in x and isinstance(x["gen"],str): out.append(x)
            else:
                for y in x.values(): go(y)
    go(o); return out
R=rows(json.load(open("subsymbolic/experiments/arbitrator-frontier/p2_arbitrator.json")))
fr=[r for r in R if r.get("block")=="frontier"]
print("frontier",len(fr),"keys",sorted(fr[0].keys()))
ck=[k for k in fr[0] if "cond" in k.lower() or "cell" in k.lower() or "arm" in k.lower()]
print("cond-ish keys",ck)
for k in ck: print(" ",k,collections.Counter(r.get(k) for r in fr))
