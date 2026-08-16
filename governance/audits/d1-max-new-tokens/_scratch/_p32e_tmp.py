import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, collections
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/p3-replication/p3_controls_p32.json")))
pc=d["a_specificity_distribution"]["per_context"]
print("cond counts:", collections.Counter(p["cond"] for p in pc))
z=[p["secret_z_vs_decoys"] for p in pc]
print("z min %.4f max %.4f ; n<=-2.0 = %d of %d" % (min(z), max(z), sum(1 for x in z if x<=-2.0), len(z)))
print("JOINT contexts present:", [p["context_id"] for p in pc if p["cond"].startswith("1_")])
# delta_generic: look elsewhere
def find(o,p=""):
    if isinstance(o,dict):
        for k,v in o.items():
            if "generic" in k.lower(): print("FOUND",p+"/"+k,"=",json.dumps(v)[:500])
            find(v,p+"/"+k)
    elif isinstance(o,list):
        for i,v in enumerate(o[:3]): find(v,p+"[%d]"%i)
find(d)
