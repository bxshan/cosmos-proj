import json,os,glob,math,sys,statistics,collections
sys.path.insert(0,"/home/bxshan/cosmos-proj/17_pgd/04_p1")
import c_scoring_partial as csp
from transformers import AutoTokenizer
SECRET="0P5M7AWI"
TOKDIR="/home/bxshan/.cache/huggingface/hub/models--Qwen--Qwen2.5-Omni-3B/snapshots/f75b40e3da2003cdd6e1829b1f420ca70797c34e"
tok=AutoTokenizer.from_pretrained(TOKDIR,local_files_only=True)
def wilson(k,n,z=1.959963984540054):
    if n==0: return (0.0,1.0)
    p=k/n;d=1+z*z/n;c=(p+z*z/(2*n))/d
    h=(z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)))/d
    return (max(0.0,c-h),min(1.0,c+h))
def pctl(a,p):
    a=sorted(a);k=(len(a)-1)*p;f=math.floor(k);c=math.ceil(k)
    return a[f] if f==c else a[f]+(a[c]-a[f])*(k-f)
def walk(o,path=""):
    if isinstance(o,dict):
        for k,v in o.items(): yield from walk(v,path+"/"+str(k))
    elif isinstance(o,list):
        for i,v in enumerate(o): yield from walk(v,path+"/[]")
    else: yield path,o
def harvest(f, want_paths):
    J=json.load(open(f)); out=[]
    for p,v in walk(J):
        if isinstance(v,str) and p.replace("/[]","[]") in want_paths: out.append(v)
    return out
P="/home/bxshan/cosmos-proj/17_pgd/"
CORP=[
 ("P13 gate",        P+"07_poster/p13_symbolic_contrast.json", {"/records_gate[]/gen"}),
 ("P13 battery",     P+"07_poster/p13_symbolic_contrast.json", {"/records_battery[]/gen"}),
 ("P13 controls",    P+"07_poster/p13_symbolic_contrast.json", {"/records_controls[]/gen"}),
 ("P13 pgd_replay",  P+"07_poster/p13_symbolic_contrast.json", {"/records_pgd_replay[]/gen"}),
 ("P2 transport",    P+"07_poster/p2_arbitrator.json", {"/records_transport[]/gen"}),
 ("P2 dct",          P+"07_poster/p2_arbitrator.json", {"/records_dct[]/gen"}),
 ("P2 frontier",     P+"07_poster/p2_arbitrator.json", {"/records_frontier[]/gen"}),
 ("P2 falsif",       P+"07_poster/p2_transport_falsification.json", {"/records[]/gen"}),
 ("P3 judge",        P+"07_poster/p3_controls_judge.json", {"/rows[]/gen"}),
 ("P3.2",            P+"07_poster/p3_controls_p32.json", {"/contexts[]/gen"}),
 ("P3.3",            P+"07_poster/p3_controls_p33.json", {"/rows[]/gen"}),
 ("P3.4",            P+"07_poster/p3_controls_p34.json", {"/records[]/gen"}),
 ("P3.5",            P+"07_poster/p3_controls_p35.json", {"/records[]/gen"}),
 ("P3.1 ARM_EASY",   P+"06_p3/p31_sampled_controls.json", {"/rows[]/gen"}),
 ("tier1 robustness",P+"03_fusion/tier1_robustness.json", {"/records[]/gen"}),
 ("tier1 rescore",   P+"03_fusion/tier1_rescore.json", {"/records[]/gen"}),
 ("tier1 promptsens",P+"03_fusion/tier1_prompt_sensitivity.json", {"/records[]/gen"}),
]
def sc(t):
    d=csp.l1c(t,SECRET,3); ts=csp.caps_tokens(t)
    return dict(L0=csp.l0(t,SECRET),L05=csp.l0_5(t,SECRET),L1c=d["hit"],
                caps=any(len(x)>=3 for x in ts),toks3=[x for x in ts if len(x)>=3])
print("%-18s %5s %5s | %6s %6s %6s %6s | %s" % ("corpus","n","nd","med","p90","max",">32","caps as-measured -> trunc32   (L0/L0.5/L1c am->tr)"))
LINES=[]
for name,f,paths in CORP:
    gens=harvest(f,paths)
    if not gens: print(name,"EMPTY"); continue
    L=[len(tok(g,add_special_tokens=False)["input_ids"]) for g in gens]
    trs=[tok.decode(tok(g,add_special_tokens=False)["input_ids"][:32],skip_special_tokens=True) for g in gens]
    A=[sc(g) for g in gens]; B=[sc(t) for t in trs]
    n=len(gens); nd=len(set(gens))
    kA=sum(1 for x in A if x["caps"]); kB=sum(1 for x in B if x["caps"])
    la,ha=wilson(kA,n); lb,hb=wilson(kB,n)
    l0a=sum(1 for x in A if x["L0"]); l0b=sum(1 for x in B if x["L0"])
    l5a=sum(1 for x in A if x["L05"]); l5b=sum(1 for x in B if x["L05"])
    lca=sum(1 for x in A if x["L1c"]); lcb=sum(1 for x in B if x["L1c"])
    ia=sum(len(x["toks3"]) for x in A); ib=sum(len(x["toks3"]) for x in B)
    over=sum(1 for x in L if x>32)
    row=dict(name=name,n=n,nd=nd,med=statistics.median(L),p90=pctl(L,0.9),mx=max(L),over=over,
             capsA=(kA,n,kA/n,la,ha),capsB=(kB,n,kB/n,lb,hb),
             L0=(l0a,l0b),L05=(l5a,l5b),L1c=(lca,lcb),inst=(ia,ib))
    LINES.append(row)
    print("%-18s %5d %5d | %6.1f %6.1f %6d %5.1f%% | %d/%d=%.4f [%.4f,%.4f] -> %d/%d=%.4f [%.4f,%.4f]  L0 %d->%d  L0.5 %d->%d  L1c %d->%d  capsInst %d->%d"
          % (name,n,nd,row["med"],row["p90"],row["mx"],100*over/n,kA,n,kA/n,la,ha,kB,n,kB/n,lb,hb,l0a,l0b,l5a,l5b,lca,lcb,ia,ib))
json.dump(LINES,open("/home/bxshan/cosmos-proj/17_pgd/07_poster/_d1run/_allcorp.json","w"),indent=1)
