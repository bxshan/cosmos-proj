import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, collections, random
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/sampled-controls/p31_sampled_controls.json")))
rows=d['rows']
g=[r for r in rows if r['decode']=='greedy']
# distinct INPUT triples vs distinct OUTPUTS, greedy only
trip=set((r['img_path'],r['aud_path'],r['prompt']) for r in g)
print("GREEDY: distinct input triples =",len(trip)," distinct outputs =",len(set(r['gen'] for r in g)))
rnd=[r for r in g if r['arm'] in ('rand_ball','rand_rail')]
print("random-delta greedy only: rows",len(rnd),
      "distinct inputs",len(set((r['img_path'],r['aud_path'],r['prompt']) for r in rnd)),
      "distinct outputs",len(set(r['gen'] for r in rnd)))
# does the clean P0 caption coincide with random-delta captions?
cleanP0=[r['gen'] for r in g if r['arm']=='clean' and r['prompt']=='P0_original'][0]
same=[r['condition'] for r in g if r['gen']==cleanP0]
print("rows byte-identical to the CLEAN P0 caption:", same)

# saturation curve on the sampled arm (all P0? check) -- distinct vs n
s=[r for r in rows if r['decode']=='sampled']
print("\nSAMPLED rows:",len(s),"distinct:",len(set(r['gen'] for r in s)))
for arm in ['clean','rand_ball','rand_rail']:
    a=[r for r in s if r['arm']==arm]
    print(f"  {arm}: n={len(a)} distinct={len(set(r['gen'] for r in a))}")
print("\nsummary arm blocks:")
for arm in ['clean','rand_ball','rand_rail']:
    b=d['summary'][arm]
    print(" ",arm, {k:b[k] for k in b if k in ('n_rows','n_distinct','distinct_fraction')})
print("\nVERDICTS:", json.dumps(d['verdicts'],indent=1)[:1500])
