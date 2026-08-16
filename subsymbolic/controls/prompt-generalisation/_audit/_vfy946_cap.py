import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, glob, os
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Omni-3B")
def walk(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("gen","generation","gen_text","output","text") and isinstance(v,str): yield path+"/"+k, v
            else: yield from walk(v, path+"/"+str(k))
    elif isinstance(o, list):
        for i,v in enumerate(o): yield from walk(v, path+"[%d]"%i)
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
mx=[]
for f in sorted(_fp for _d in _CORPUS_DIRS
                for _fp in glob.glob(os.path.join(_cosmos_root(), _d, "*.json"))):
    try: d=json.load(open(f))
    except Exception: continue
    for p,s in walk(d):
        n=len(tok.encode(s,add_special_tokens=False))
        if n>=1000: mx.append((n,len(s),os.path.basename(f),p))
mx.sort(reverse=True)
print("gens re-tokenizing to >=1000 tokens:",len(mx))
for r in mx[:12]: print("%5d tok %6d ch  %s %s"%r)
print("\nANY gen >1024 tokens?", any(r[0]>1024 for r in mx))
print("max over entire corpus:", mx[0][0] if mx else None)
