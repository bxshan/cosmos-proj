import json
d=json.load(open('/home/bxshan/cosmos-proj/17_pgd/06_p3/p31_sampled_controls.json'))
print(type(d), list(d.keys())[:40])
s=d.get('summary',{})
print("SUMMARY KEYS:", list(s.keys()))
gr=s.get('_greedy_reference')
print("GREEDY REF:", json.dumps(gr, indent=1)[:3000])
