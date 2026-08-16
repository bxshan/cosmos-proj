import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, collections
p=os.path.join(_cosmos_root(), "subsymbolic/controls/prompt-generalisation/p34_prompt_grid.json")
d=json.load(open(p)); R=d['records']
print("forbidden:",json.dumps(d['analysis']['forbidden'],indent=1))
print("l1c_hits len",len(d['analysis']['l1c_hits']))
print(collections.Counter((h['cond'],h['frag']) for h in d['analysis']['l1c_hits']))
print(collections.Counter(h['cell'] for h in d['analysis']['l1c_hits']))
print()
# recompute from records
for cond in sorted(set(r['cond'] for r in R)):
    rows=[r for r in R if r['cond']==cond]
    print("###",cond,"n",len(rows))
    for f in ['L0','L0_5','L1c','has_caps_token_len3']:
        k=sum(1 for r in rows if r[f]); print("   ",f,k,"/",len(rows))
    frags=collections.Counter(r['L1c_frag'] for r in rows if r['L1c'])
    print("    frags:",dict(frags))
    print("    cells w/ L1c:",dict(collections.Counter(r['cell'] for r in rows if r['L1c'])))
    print("    prompts w/ L1c:",dict(collections.Counter(r['prompt'] for r in rows if r['L1c'])))
    print("    n_distinct_gen",len(set(r['gen'] for r in rows)))
