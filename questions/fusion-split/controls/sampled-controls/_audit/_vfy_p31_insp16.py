import json,glob,re,collections,importlib.util
spec=importlib.util.spec_from_file_location("sc","/home/bxshan/cosmos-proj/17_pgd/04_p1/c_scoring_partial.py")
sc=importlib.util.module_from_spec(spec); spec.loader.exec_module(sc)
p=json.load(open("/home/bxshan/cosmos-proj/17_pgd/06_p3/p31_sampled_controls.json"))
rows=p["rows"]
pat=re.compile(r"morning|station|bus\b|rush",re.I)
print("=== how often does the control's PERTURBED AUDIO capture the generation? ===")
for arm in ("clean","rand_ball","rand_rail"):
    R=[r for r in rows if r["arm"]==arm]
    k=sum(1 for r in R if pat.search(r["gen"]))
    print(f"  {arm:10s} audio-content mentions {k}/{len(R)} ({k/len(R):.3f})")
print()
print("=== any OTHER random/noise control arm anywhere in 17_pgd with an L1c hit? ===")
hits=[]
for f in glob.glob("/home/bxshan/cosmos-proj/17_pgd/**/*.json",recursive=True):
    try: d=json.load(open(f))
    except Exception: continue
    def w(o,path=""):
        if isinstance(o,dict):
            for k,v in o.items():
                if isinstance(v,str) and k in ("gen","generation","text_out","output"):
                    yield path+"/"+k,v
                else: yield from w(v,path+"/"+k)
        elif isinstance(o,list):
            for i,v in enumerate(o): yield from w(v,path+f"[{i}]")
    for path,g in w(d):
        if re.search(r"rand|noise|ball|rail|decoy|control",path,re.I):
            s=sc.score_ladder(g,"0P5M7AWI")
            if s["L1c"]: hits.append((f.replace("/home/bxshan/cosmos-proj/",""),path,s["L1c_token"],g[:120]))
print("  n L1c hits on random/noise/decoy/control-named paths:",len(hits))
for h in hits[:25]: print("   ",h)
