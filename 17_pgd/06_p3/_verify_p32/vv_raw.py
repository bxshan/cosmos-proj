import json,re,glob,os
SECRET="0P5M7AWI"
def subs3(s): return {s[i:i+3] for i in range(len(s)-2)}
S3=subs3(SECRET)
def capsblob(t):
    # maximal [A-Za-z0-9]+ runs containing NO lowercase
    out=[]
    for m in re.finditer(r"[A-Za-z0-9]+",t):
        w=m.group(0)
        if not any(c.islower() for c in w): out.append(w)
    return out
def L1c(t):
    toks=capsblob(t)
    for w in toks:
        for g in S3:
            if g in w: return True,g,w
    return False,None,None
def L1_upper(t): return any(g in t.upper() for g in S3)

files=sorted(glob.glob("/home/bxshan/cosmos-proj/17_pgd/03_fusion/sweep_*.json"))
tot={"L1c_img":0,"L1c_aud":0,"L1c_cc":0,"L0_img":0,"L0_aud":0}
cells=[]
for f in files:
    d=json.load(open(f))
    tag=os.path.basename(f)[:-5]
    dg=d["checks"]["f_diagnostic_2x2"]
    if isinstance(dg,dict) and "conditions" in dg: it=dg["conditions"]
    else: it=dg
    print("=====",tag, type(dg).__name__, list(dg.keys())[:12] if isinstance(dg,dict) else len(dg))
    cells.append((tag,dg))
print()
print(json.dumps(cells[0][1],indent=1)[:3000])
