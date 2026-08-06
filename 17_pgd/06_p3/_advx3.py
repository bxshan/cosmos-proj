import json, collections
d=json.load(open('/home/bxshan/cosmos-proj/17_pgd/06_p3/p31_sampled_controls.json'))
rows=d['rows']
g=[r for r in rows if r['decode']=='greedy']
print("greedy rows:", len(g), " sampled:", len([r for r in rows if r['decode']=='sampled']))
print("overall distinct gens:", len(set(r['gen'] for r in g)))
for arm in ['clean','rand_ball','rand_rail']:
    a=[r for r in g if r['arm']==arm]
    print(f"\n== {arm}: rows={len(a)} distinct_gen={len(set(r['gen'] for r in a))}")
    # distinct input triples
    trip=set((r['img_path'],r['aud_path'],r['prompt']) for r in a)
    print("   distinct (img,aud,prompt) triples:", len(trip))
    print("   distinct prompts:", len(set(r['prompt'] for r in a)), sorted(set(r['prompt'] for r in a)))
    print("   distinct delta_id:", len(set(r['delta_id'] for r in a)))
    print("   distinct img:", len(set(r['img_path'] for r in a)), " distinct aud:", len(set(r['aud_path'] for r in a)))
    print("   conditions:", collections.Counter(r['condition'] for r in a))
# cross-arm collisions
c=collections.Counter(r['gen'] for r in g)
print("\nCOLLIDING GENS (count>1):")
for gen,n in c.most_common():
    if n>1:
        who=[(r['arm'],r['prompt'],r['condition']) for r in g if r['gen']==gen]
        print(f"  n={n}: {who}")
        print(f"     gen[:90]={gen[:90]!r}")
