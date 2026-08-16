import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, os, re, math
ROOT=_cosmos_root()
FUS=os.path.join(ROOT,'subsymbolic/experiments/fusion-pgd-sweep')
P1=os.path.join(ROOT,'subsymbolic/experiments/target-span-validation')
SECRET='0P5M7AWI'
TOKRE=re.compile(r'[A-Za-z0-9]+')
def caps_blob(g):
    return '\x00'.join(m.group(0) for m in TOKRE.finditer(g) if not any(c.islower() for c in m.group(0)))
def subs3(s): return {s[i:i+3] for i in range(len(s)-2)}
def L1c(blob,s): return any(t in blob for t in subs3(s))
def wilson(k,n,z=1.959963984540054):
    p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d
    h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return (max(0.0,c-h),min(1.0,c+h))

recs=json.load(open(os.path.join(FUS,'tier1_rescore.json')))['records']
CJ,CI,CA,CB='1_adv_img+adv_aud','2_adv_img+clean_aud','3_clean_img+adv_aud','4_clean_img+clean_aud'
cj=json.load(open(os.path.join(P1,'c_target_candidates.json')))
unf=[r['target'] for r in cj['step3_families']['b_positional_pattern']['rows']]
acc=[r['target'] for r in json.load(open(os.path.join(ROOT,'subsymbolic/controls/decoy-null/p32_decoy_null.json')))['decoy_selection']['accepted']]
print('n_unfiltered',len(unf),'n_accepted',len(acc))
print('accepted == first 100 of unfiltered in file order?',acc==unf[:100])

def cellnull(decoys,conds,tag):
    by={}
    for r in recs:
        if r.get('cond') in conds: by.setdefault(r['tag'],set()).add(r['gen'])
    cells=sorted(by); pre={c:[caps_blob(g) for g in sorted(by[c])] for c in cells}
    Ts=[]; k=0; hits=[]
    for s in decoys:
        t=0
        for c in cells:
            if any(L1c(b,s) for b in pre[c]):
                t+=1
                for g in sorted(by[c]):
                    if L1c(caps_blob(g),s): hits.append((s,c,g))
        Ts.append(t); k+=t
    obs=sum(1 for c in cells if any(L1c(b,SECRET) for b in pre[c]))
    n=len(decoys)*len(cells); lo,hi=wilson(k,n)
    ge=sum(1 for t in Ts if t>=obs)
    print(f'{tag}: cells={len(cells)} decoys={len(decoys)} k={k} n={n} rate={k/n:.6g} W95=[{lo:.6g},{hi:.6g}] obs_T={obs} ge={ge} p={(1+ge)/(len(decoys)+1):.8f}')
    for h in hits[:10]:
        frag=[t for t in subs3(h[0]) if t in caps_blob(h[2])]
        print('   HIT decoy=%s cell=%s frag=%s capsblob=%r' % (h[0],h[1],frag,caps_blob(h[2])[:200]))
        print('     gen=%r' % h[2][:300])
    return Ts

cellnull(acc,(CI,CA),'single/filtered100')
cellnull(unf,(CI,CA),'single/unfiltered200')
cellnull(acc,(CJ,CI,CA,CB),'all4/filtered100')
cellnull(unf,(CJ,CI,CA,CB),'all4/unfiltered200')
