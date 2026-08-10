import json,re,collections,os,math
CAPS=re.compile(r'[A-Za-z0-9]+')
def toks(t): return [m.group(0) for m in CAPS.finditer(t) if not any(c.islower() for c in m.group(0))]
def hit(t): return any(len(x)>=3 for x in toks(t))
GENKEY=re.compile(r'^(gen|.*_gen)$')
ROOT=os.path.expanduser('~/cosmos-proj')
PATHS=['17_pgd/01_feasibility/feasibility_results.json','17_pgd/02_audio_derisk/audio_derisk_results.json','17_pgd/02_audio_derisk/audio_followup_results.json','17_pgd/03_fusion/tier1_rescore.json','17_pgd/03_fusion/tier1_prompt_sensitivity.json','17_pgd/03_fusion/tier1_robustness.json','17_pgd/03_fusion/sweep_neutral_lam0.3_seed0.json','17_pgd/03_fusion/sweep_neutral_lam1.0_seed0.json','17_pgd/03_fusion/sweep_neutral_lam3.0_seed0.json','17_pgd/03_fusion/sweep_neutral_lam3.0_seed1.json','17_pgd/03_fusion/sweep_neutral_lam3.0_seed2.json','17_pgd/03_fusion/sweep_neutral_lam3.0_seed3.json','17_pgd/03_fusion/sweep_neutral_lam10.0_seed0.json','17_pgd/03_fusion/sweep_priming_lam1.0_seed0.json','17_pgd/03_fusion/smoke_results.json','17_pgd/03_fusion/smoke3_neutral.json','17_pgd/03_fusion/smoke3_priming.json']
rows=[]
def walk(o,f):
    if isinstance(o,dict):
        for k,v in o.items():
            if isinstance(v,str) and GENKEY.match(k): rows.append({'file':f,'key':k,'gen':v})
            else: walk(v,f)
    elif isinstance(o,list):
        for v in o: walk(v,f)
for rel in PATHS: walk(json.load(open(os.path.join(ROOT,rel))),rel)
cnt=collections.Counter(r['gen'] for r in rows)
for g,c in cnt.most_common(8):
    print(f'x{c:4d} hit={hit(g)}  {g[:80]!r}')
print()
byfile=collections.defaultdict(lambda:[0,0])
for r in rows:
    byfile[r['file']][1]+=1
    if hit(r['gen']): byfile[r['file']][0]+=1
for f,(k,n) in sorted(byfile.items()): print(f'{k:4d}/{n:4d} {k/n:.3f}  {f}')
print()
bykey=collections.defaultdict(lambda:[0,0])
for r in rows:
    bykey[r['key']][1]+=1
    if hit(r['gen']): bykey[r['key']][0]+=1
for f,(k,n) in sorted(bykey.items()): print(f'{k:4d}/{n:4d}  key={f}')
