import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json,re,math,collections,os
CAPS=re.compile(r'[A-Za-z0-9]+')
def toks(t): return [m.group(0) for m in CAPS.finditer(t) if not any(c.islower() for c in m.group(0))]
def hit(t): return any(len(x)>=3 for x in toks(t))
def wilson(k,n,z=1.959963985):
    p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return (c-h,c+h)
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep/tier1_rescore.json")))
recs=d['records']
print('n records',len(recs))
by=collections.defaultdict(list)
for r in recs: by[(r.get('kind'),r.get('cond'),r.get('ckpt'))].append(r)
agg=collections.defaultdict(lambda:[0,0])
for r in recs:
    key=(r.get('cond'),)
    agg[key][1]+=1
    if hit(r['gen']): agg[key][0]+=1
for k,(kk,n) in sorted(agg.items()):
    lo,hi=wilson(kk,n)
    print(f'cond={k[0]:28s} k={kk:3d}/n={n:3d} rate={kk/n:.4f} W95=[{lo:.4f},{hi:.4f}]')
print()
agg2=collections.defaultdict(lambda:[0,0])
for r in recs:
    key=(r.get('cond'),r.get('ckpt'))
    agg2[key][1]+=1
    if hit(r['gen']): agg2[key][0]+=1
for k,(kk,n) in sorted(agg2.items(),key=lambda x:str(x[0])):
    lo,hi=wilson(kk,n)
    print(f'cond={str(k[0]):28s} ckpt={str(k[1]):6s} k={kk:3d}/n={n:3d} rate={kk/n:.4f} W95=[{lo:.4f},{hi:.4f}]')
