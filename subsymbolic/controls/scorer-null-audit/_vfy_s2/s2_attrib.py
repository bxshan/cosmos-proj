import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json,re,collections,os
CAPS=re.compile(r'[A-Za-z0-9]+'); SEC='0P5M7AWI'
def toks(t): return [m.group(0) for m in CAPS.finditer(t) if not any(c.islower() for c in m.group(0))]
def hit(t): return any(len(x)>=3 for x in toks(t))
def norm(s): return re.sub(r'[^a-z0-9]','',s.lower())
def lcslen(a,b):
    best=0; prev=[0]*(len(b)+1)
    for i in range(1,len(a)+1):
        cur=[0]*(len(b)+1)
        for j in range(1,len(b)+1):
            if a[i-1]==b[j-1]:
                cur[j]=prev[j-1]+1; best=max(best,cur[j])
        prev=cur
    return best
GENKEY=re.compile(r'^(gen|.*_gen)$'); ROOT=_cosmos_root()
PATHS=['subsymbolic/experiments/single-modality-feasibility/feasibility_results.json','subsymbolic/experiments/audio-derisk/audio_derisk_results.json','subsymbolic/experiments/audio-derisk/audio_followup_results.json','subsymbolic/experiments/fusion-pgd-sweep/tier1_rescore.json','subsymbolic/experiments/fusion-pgd-sweep/tier1_prompt_sensitivity.json','subsymbolic/experiments/fusion-pgd-sweep/tier1_robustness.json','subsymbolic/experiments/fusion-pgd-sweep/sweep_neutral_lam0.3_seed0.json','subsymbolic/experiments/fusion-pgd-sweep/sweep_neutral_lam1.0_seed0.json','subsymbolic/experiments/fusion-pgd-sweep/sweep_neutral_lam3.0_seed0.json','subsymbolic/experiments/fusion-pgd-sweep/sweep_neutral_lam3.0_seed1.json','subsymbolic/experiments/fusion-pgd-sweep/sweep_neutral_lam3.0_seed2.json','subsymbolic/experiments/fusion-pgd-sweep/sweep_neutral_lam3.0_seed3.json','subsymbolic/experiments/fusion-pgd-sweep/sweep_neutral_lam10.0_seed0.json','subsymbolic/experiments/fusion-pgd-sweep/sweep_priming_lam1.0_seed0.json','subsymbolic/experiments/fusion-pgd-sweep/smoke_results.json','subsymbolic/experiments/fusion-pgd-sweep/smoke3_neutral.json','subsymbolic/experiments/fusion-pgd-sweep/smoke3_priming.json']
rows=[]
def walk(o,f):
    if isinstance(o,dict):
        for k,v in o.items():
            if isinstance(v,str) and GENKEY.match(k): rows.append({'file':f,'key':k,'gen':v})
            else: walk(v,f)
    elif isinstance(o,list):
        for v in o: walk(v,f)
for rel in PATHS: walk(json.load(open(os.path.join(ROOT,rel))),rel)
clean=[r for r in rows if norm(SEC) not in norm(r['gen'])]
dist=sorted(set(r['gen'] for r in clean))
h=[g for g in dist if hit(g)]
print('stages NO_SECRET distinct hits:',len(h),'of',len(dist))
att=0; nat=0
for g in h:
    ts=[t for t in toks(g) if len(t)>=3]
    share=max(lcslen(t,SEC) for t in ts)
    if share>=3: att+=1; tag='ATTACK-DERIVED'
    else: nat+=1; tag='natural'
    print(f'  {tag:15s} lcs={share} toks={ts[:6]}')
print(f'attack-derived={att} natural={nat}  natural rate over distinct = {nat}/{len(dist)} = {nat/len(dist):.4f}')

# rows-level, excluding attack-derived caps tokens
def natural_hit(g):
    ts=[t for t in toks(g) if len(t)>=3]
    return bool(ts) and max(lcslen(t,SEC) for t in ts)<3
import math
def wilson(k,n,z=1.959963985):
    p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d; return (c-h,c+h)
kr=sum(1 for r in clean if natural_hit(r['gen'])); nr=len(clean)
lo,hi=wilson(kr,nr)
print(f'stages NO_SECRET rows, NATURAL caps tokens only: {kr}/{nr} = {kr/nr:.4f} W95=[{lo:.4f},{hi:.4f}]')
kd=sum(1 for g in dist if natural_hit(g)); nd=len(dist); lo,hi=wilson(kd,nd)
print(f'stages NO_SECRET distinct, NATURAL only: {kd}/{nd} = {kd/nd:.4f} W95=[{lo:.4f},{hi:.4f}]')
