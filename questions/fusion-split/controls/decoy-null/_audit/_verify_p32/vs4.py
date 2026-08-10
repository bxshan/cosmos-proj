import json,os
P1="/home/bxshan/cosmos-proj/17_pgd/04_p1"
d=json.load(open(os.path.join(P1,"a_leak_null_b1e6.json")))
print("B_per_seed",d["B_per_seed"],"n_seeds",d["n_seeds"],"seeds",d["seeds"])
print("primary_family",d["primary_family"],"primary_set",d["primary_set"])
print("analysis_sets:",json.dumps(d["analysis_sets"],indent=1))
print("observed_real_secret A:",d["observed_real_secret"]["A_headline_cell_single_ck5000"])
for k in d:
    if k not in ("analysis_sets","observed_real_secret","families","inputs"):
        v=d[k]
        if isinstance(v,(str,int,float,bool)): print("TOP",k,"=",str(v)[:300])
print()
print("remaining top keys:",[k for k in d])
