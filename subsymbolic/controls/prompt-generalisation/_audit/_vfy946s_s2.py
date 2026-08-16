import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, collections, math
p=os.path.join(_cosmos_root(), "subsymbolic/controls/prompt-generalisation/p34_prompt_grid.json")
d=json.load(open(p))
R=d['records']
print("n_records",len(R))
print("cond values",collections.Counter(r['cond'] for r in R))
print("prompts",[q['name'] for q in d['prompts']])
print("denominators",json.dumps(d['denominators'],indent=1)[:1200])
print("excluded_prompts",json.dumps(d['excluded_prompts'])[:600])
print("ladder note",d['analysis']['ladder']['note'])
for k,v in d['analysis']['ladder'].items():
    if k.startswith(('1_','2_','3_','4_')):
        print("=== ",k, "n_distinct_gens",v['n_distinct_gens'])
        for kk in ['L0','L0_5','L1c','caps_token_base_rate_len3']:
            print("   ",kk, json.dumps(v[kk]))
print("S2",json.dumps(d['analysis']['ladder']['S2_caps_token_gate']))
