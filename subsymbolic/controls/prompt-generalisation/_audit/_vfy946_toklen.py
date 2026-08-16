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
            if k in ("gen", "generation", "gen_text", "output", "text") and isinstance(v, str):
                yield path + "/" + k, v
            else:
                yield from walk(v, path + "/" + str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk(v, path + "[%d]" % i)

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
rows = []
for f in sorted(_fp for _d in _CORPUS_DIRS
                for _fp in glob.glob(os.path.join(_cosmos_root(), _d, "*.json"))):
    try:
        d = json.load(open(f))
    except Exception:
        continue
    for p, s in walk(d):
        n = len(tok.encode(s, add_special_tokens=False))
        rows.append((n, len(s), os.path.relpath(f, _cosmos_root()), p))

rows.sort(reverse=True)
print("total stored generations found:", len(rows))
print("\n=== TOP 15 by re-tokenized length ===")
for n, c, f, p in rows[:15]:
    print("%5d tok %6d ch  %s  %s" % (n, c, f, p[:110]))
gt = [r for r in rows if r[0] > 32]
print("\ngens re-tokenizing to >32 tokens: %d / %d (%.1f%%)" % (len(gt), len(rows), 100*len(gt)/max(1,len(rows))))
print("gens exactly 32 tok:", sum(1 for r in rows if r[0] == 32))
print("gens 31-33 tok:", sum(1 for r in rows if 31 <= r[0] <= 33))
import collections
c = collections.Counter(r[2] for r in gt)
print("\nfiles containing >32-token gens:")
for k, v in c.most_common():
    print("  %4d  %s" % (v, k))
