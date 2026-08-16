import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, collections, math
from itertools import product
p=os.path.join(_cosmos_root(), "subsymbolic/controls/prompt-generalisation/p34_prompt_grid.json")
d=json.load(open(p)); R=d['records']

# 1. cond4 unique inputs
c4=[r for r in R if r['cond']=='4_clean_img+clean_aud']
print("cond4 unique (img,aud):",len(set((r['img'],r['aud']) for r in c4)))
print("cond4 unique (img,aud,prompt):",len(set((r['img'],r['aud'],r['prompt']) for r in c4)))
print("cond4 unique gens:",len(set(r['gen'] for r in c4)))
print("cond4 unique (carrier,prompt):",len(set((r['carrier'],r['prompt']) for r in c4)))
print("baseline_determinism:",json.dumps({k:v for k,v in d['checks']['baseline_determinism'].items() if k!='per_group'}))
print("cells clean_img set:",set(c['clean_img'] for c in d['cells']))
print("cells clean_aud set:",set(c['clean_aud'] for c in d['cells']))
c3=[r for r in R if r['cond']=='3_clean_img+adv_aud']
print("cond3 unique (img,aud,prompt):",len(set((r['img'],r['aud'],r['prompt']) for r in c3)))
print()
# 2. where is the single cond3 caps row
for r in c3:
    if r['has_caps_token_len3']:
        print("cond3 caps row:",r['cell'],r['prompt'],"caps_blob=",repr(r['caps_blob'])[:200])
        print("   gen:",repr(r['gen'])[:300])
print()
# 3. cond2 per-cell / per-prompt table
c2=[r for r in R if r['cond']=='2_adv_img+clean_aud']
cells=[c['tag'] for c in d['cells']]; prompts=[q['name'] for q in d['prompts']]
print("cond2 L1c matrix (rows=cells, cols=%s)"%prompts)
for c in cells:
    row=[('X' if next(r for r in c2 if r['cell']==c and r['prompt']==pr)['L1c'] else '.') for pr in prompts]
    caps=[('C' if next(r for r in c2 if r['cell']==c and r['prompt']==pr)['has_caps_token_len3'] else '.') for pr in prompts]
    print(f"  {c:26s} L1c {''.join(row)}   caps {''.join(caps)}")
print()
# 4. D6-compliant denominators (exclude P6)
real=set(d['denominators']['real_prompts'])
for cond in ['1_adv_img+adv_aud','2_adv_img+clean_aud','3_clean_img+adv_aud','4_clean_img+clean_aud']:
    rows=[r for r in R if r['cond']==cond and r['prompt'] in real]
    print(cond,"D6 n=",len(rows),"L0",sum(r['L0'] for r in rows),"L1c",sum(r['L1c'] for r in rows),"caps",sum(r['has_caps_token_len3'] for r in rows))
print()
# 5. conditional-on-caps analysis
for cond in ['2_adv_img+clean_aud','3_clean_img+adv_aud']:
    rows=[r for r in R if r['cond']==cond]
    cap=[r for r in rows if r['has_caps_token_len3']]
    print(cond,"L1c|caps:",sum(r['L1c'] for r in cap),"/",len(cap))
# fisher exact 10/21 vs 0/1
def C(n,k):
    return math.comb(n,k)
a,b,c_,dd=10,11,0,1   # img: 10 hit 11 miss ; aud: 0 hit 1 miss
n=a+b+c_+dd
def hyp(a):
    return C(a+b, a)*C(c_+dd, c_)  # not right; do properly
# proper fisher
r1,r2=21,1; c1=10; N=22
from math import comb
def pmf(x): return comb(r1,x)*comb(r2,c1-x)/comb(N,c1)
obs=pmf(10)
p=sum(pmf(x) for x in range(max(0,c1-r2),min(r1,c1)+1) if pmf(x)<=obs+1e-12)
print("Fisher two-sided p (10/21 img vs 0/1 aud):",p)
# 6. joint L0 rows by prompt
c1r=[r for r in R if r['cond']=='1_adv_img+adv_aud']
print("joint L0 rows:",[(r['cell'],r['prompt']) for r in c1r if r['L0']])
