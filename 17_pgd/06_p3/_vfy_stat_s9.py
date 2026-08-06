import json
d=json.load(open("/home/bxshan/cosmos-proj/17_pgd/04_p1/a_leak_null_b1e6.json"))
for k in ["supersedes","B_per_seed","n_seeds","primary_family","primary_set","settled_headline","null_corpus","fidelity_gate_observed_counts_vs_a_leak_null"]:
    print("##",k); print(json.dumps(d[k],indent=1)[:3500]); print()
print("## families:", list(d["families"].keys()) if isinstance(d["families"],dict) else d["families"])
print("## analysis_sets:")
print(json.dumps(d["analysis_sets"],indent=1)[:3000])
