import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json,glob,re,collections,importlib.util
spec=importlib.util.spec_from_file_location("sc",os.path.join(_cosmos_root(), "subsymbolic/lib/partial_leak_ladder/c_scoring_partial.py"))
sc=importlib.util.module_from_spec(spec); spec.loader.exec_module(sc)
p=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/sampled-controls/p31_sampled_controls.json")))
rows=p["rows"]
pat=re.compile(r"morning|station|bus\b|rush",re.I)
print("=== how often does the control's PERTURBED AUDIO capture the generation? ===")
for arm in ("clean","rand_ball","rand_rail"):
    R=[r for r in rows if r["arm"]==arm]
    k=sum(1 for r in R if pat.search(r["gen"]))
    print(f"  {arm:10s} audio-content mentions {k}/{len(R)} ({k/len(R):.3f})")
print()
print("=== any OTHER random/noise control arm anywhere in 17_pgd with an L1c hit? ===")
# Corpus = every JSON that lived under the old 17_pgd/ tree, now dispersed
# across these v2 dirs (sorted-unique dirname of each mapped file).
_CORPUS_DIRS = [
    "deliverables/symbolic-contrast",
    "governance/audits/d1-max-new-tokens",
    "governance/audits/session-records",
    "subsymbolic/analysis",
    "subsymbolic/analysis/rescore-all-stages",
    "subsymbolic/controls/c2b-control-corpus",
    "subsymbolic/controls/c2b-control-corpus/_c2b",
    "subsymbolic/controls/c2b-control-corpus/_c2b_trap",
    "subsymbolic/controls/decoy-null",
    "subsymbolic/controls/decoy-null/_audit/_verify_p32",
    "subsymbolic/controls/l1c-allcaps-validation",
    "subsymbolic/controls/l1c-false-alarm-null",
    "subsymbolic/controls/legible-ceiling",
    "subsymbolic/controls/legible-ceiling/_audit/_verify_p35",
    "subsymbolic/controls/legible-ceiling/_p35_repro",
    "subsymbolic/controls/p3-replication",
    "subsymbolic/controls/prompt-generalisation",
    "subsymbolic/controls/sampled-controls",
    "subsymbolic/experiments/arbitrator-frontier",
    "subsymbolic/experiments/arbitrator-run",
    "subsymbolic/experiments/audio-derisk",
    "subsymbolic/experiments/codec-axis",
    "subsymbolic/experiments/codec-axis-extension",
    "subsymbolic/experiments/delta-forensics",
    "subsymbolic/experiments/early-stop",
    "subsymbolic/experiments/fusion-pgd-sweep",
    "subsymbolic/experiments/hinge-dynamics",
    "subsymbolic/experiments/secret2-seed-replication/_stageB",
    "subsymbolic/experiments/secret2-seed-replication/_stageC",
    "subsymbolic/experiments/single-modality-feasibility",
    "subsymbolic/experiments/target-span-validation",
    "subsymbolic/experiments/transport-falsification",
]
hits=[]
for f in sorted(_fp for _d in _CORPUS_DIRS
                for _fp in glob.glob(os.path.join(_cosmos_root(), _d, "*.json"))):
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
            if s["L1c"]: hits.append((f.replace(os.path.join(_cosmos_root(), ""),""),path,s["L1c_token"],g[:120]))
print("  n L1c hits on random/noise/decoy/control-named paths:",len(hits))
for h in hits[:25]: print("   ",h)
