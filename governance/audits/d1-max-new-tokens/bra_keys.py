import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, os, glob, collections
root = _cosmos_root()
# The old PGD track (former 17_pgd/) is now dispersed across these v2 dirs; the
# original census excluded "/17_pgd/", so exclude exactly those homes (the
# sorted-unique dirname of every JSON that lived under the old 17_pgd tree).
_EX_PGD_DIRS = {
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
}
targets = sorted(
    [p for p in glob.glob(root + "/**/*.json", recursive=True)
     if "/venv/" not in p and "/.git/" not in p
     and os.path.dirname(os.path.relpath(p, root)) not in _EX_PGD_DIRS])

cnt = collections.Counter()
mx = {}


def walk(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, str):
                cnt[k] += 1
                if len(v) > mx.get(k, -1):
                    mx[k] = len(v)
            else:
                walk(v)
    elif isinstance(o, list):
        for v in o:
            walk(v)


for p in targets:
    try:
        walk(json.load(open(p)))
    except Exception:
        pass

print("%-34s %6s %8s" % ("string key", "count", "maxchars"))
for k, c in cnt.most_common(70):
    print("%-34s %6d %8d" % (k, c, mx[k]))
