import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/decoy-null/p32_decoy_null.json")))
cl=d["scorer_null_part_c"]["cell_level_COMPARABLE_TO_PUBLISHED"]
for grp,gv in cl.items():
    if not isinstance(gv,dict): continue
    for arm,av in gv.items():
        if not isinstance(av,dict) or "by_rung" not in av: continue
        print("ARM %s / %s  n_cells=%s n_decoys=%s conds=%s"%(grp,arm,av["n_cells"],av["n_decoys"],av.get("conds")))
        for rung,rv in av["by_rung"].items():
            pc=rv["per_cell_FPR"]; od=rv["overdispersion_check"]
            print("   %-20s k=%-4s n=%-5s rate=%.6g w95=%s  realT=%s  obsP(T>=1)=%.4g binomP=%.4g Tmax=%s"%(
                rung,pc["k"],pc["n"],pc["rate"],pc["wilson95"],rv["real_secret_T"],
                od["observed_P_T_ge_1"],od["binomial_P_T_ge_1_if_independent"],rv["T_max"]))
# search whole json for k=26
hits=[]
def find(o,p=""):
    if isinstance(o,dict):
        if o.get("k")==26: hits.append((p,o))
        for k,v in o.items(): find(v,p+"/"+k)
    elif isinstance(o,list):
        for i,v in enumerate(o): find(v,p+"[%d]"%i)
find(d)
print("\n### k==26 occurrences:",len(hits))
for p,o in hits: print(p, o)
