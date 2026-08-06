import json, collections
d=json.load(open('/home/bxshan/cosmos-proj/17_pgd/06_p3/p31_sampled_controls.json'))
rows=d['rows']
print("TOTAL ROWS", len(rows))
print("ROW KEYS", list(rows[0].keys()))
# find decode mode field
for k in rows[0]:
    vals=set(str(r.get(k))[:60] for r in rows)
    if len(vals)<=12:
        print(" FIELD",k,"->",sorted(vals)[:12])
