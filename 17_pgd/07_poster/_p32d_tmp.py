import json
d=json.load(open("/home/bxshan/cosmos-proj/17_pgd/07_poster/p3_controls_p32.json"))
ctx=d["contexts"]
print("n_contexts", len(ctx))
print("keys", list(ctx[0].keys()) if isinstance(ctx,list) else list(ctx.keys()))
labs=set()
for c in (ctx if isinstance(ctx,list) else ctx.values()):
    labs.add(c.get("condition") or c.get("cond") or c.get("label"))
print("conditions:", sorted(x for x in labs if x))
pc=d["a_specificity_distribution"]["per_context"]
print("per_context keys:", list(pc[0].keys()))
zs=[p.get("z_true") for p in pc]
print("z_true:", [round(z,3) for z in zs if z is not None])
print("n z<=-2:", sum(1 for z in zs if z is not None and z<=-2.0), "of", len(zs))
dg=[p.get("delta_generic") for p in pc]
dg2=[x for x in dg if x is not None]
print("delta_generic n:", len(dg2), "min", min(dg2) if dg2 else None, "max", max(dg2) if dg2 else None)
print("n<=-0.50:", sum(1 for x in dg2 if x<=-0.50))
for p in pc[:3]: print(json.dumps(p)[:400])
