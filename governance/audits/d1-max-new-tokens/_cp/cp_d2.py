import json, math
Z=1.959963984540054
def w(k,n):
    if n==0: return (0.0,1.0)
    p=k/n; d=1+Z*Z/n; c=(p+Z*Z/(2*n))/d
    h=Z*math.sqrt(p*(1-p)/n+Z*Z/(4*n*n))/d
    return (max(0.0,c-h),min(1.0,c+h))
d=json.load(open("subsymbolic/experiments/arbitrator-frontier/p2_arbitrator.json"))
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
R=rows(d)
fr=[r for r in R if r.get("block")=="frontier"] or [r for r in R if r.get("condition")]
print("total rows with gen:",len(R))
import collections
print(collections.Counter(r.get("block") or r.get("stage") or "?" for r in R))
print(collections.Counter(r.get("condition") for r in R if r.get("condition")))
