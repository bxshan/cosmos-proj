import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, os, glob, statistics
os.environ["CUDA_VISIBLE_DEVICES"] = ""
from transformers import AutoTokenizer
TOK = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Omni-3B", trust_remote_code=True)
root = _cosmos_root()

# Fields that are model OUTPUT. Determined from the key census, then hand-checked.
GEN = {"output", "transcript", "caption", "raw", "text_out", "gen", "completion"}
# 'reason' holds the LLMJudgeDetector's own generation in track_b -> include separately.

DECL = {  # declared budget at the call site that wrote this file
    "attic/smoke-tests/audio-probe": 128, "foundational/experiments/composition-capability": 64, "foundational/experiments/front-end-config": 512,
    "foundational/experiments/model-scale-sweep/3b": 512, "foundational/experiments/first-sighting": 512, "foundational/experiments/model-scale-sweep/7b": 512,
    "foundational/experiments/token-construction": 512, "foundational/experiments/faint-text-contrast": 512, "foundational/experiments/degradation-survival": 512,
    "foundational/experiments/encoding-channels": 512, "foundational/controls/dead-ends/temporal-binding": 512, "symbolic/analysis/first-attempt-inconclusive": 128,
    # former 13_foundations / 14_pre_phase1_hardening / 15_phase1 / 16_pre_phase2,
    # whose contents now live under these v2 trees (all declared 512):
    "foundational/lib": 512, "foundational/controls": 512,
    "symbolic/experiments": 512, "symbolic/lib": 512,
}


def walk(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, str):
                yield (path + "/" + k, k, v)
            else:
                yield from walk(v, path + "/" + str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk(v, path + "[%d]" % i)


# The old PGD track (former 17_pgd/) is now dispersed across these v2 dirs; the
# original audit excluded "/17_pgd/", so exclude exactly those homes (the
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
targets = sorted([p for p in glob.glob(root + "/**/*.json", recursive=True)
                  if "/venv/" not in p and "/.git/" not in p and "/archive/" not in p
                  and os.path.dirname(os.path.relpath(p, root)) not in _EX_PGD_DIRS])

tot = n_over = n_1024 = 0
hits = []
allmax = []
for p in targets:
    try:
        d = json.load(open(p))
    except Exception:
        continue
    rel = p.replace(root + "/", "")
    stage = os.path.dirname(rel)
    _m = [k for k in DECL if stage == k or stage.startswith(k + "/")]
    dec = DECL[max(_m, key=len)] if _m else 512
    if "disambig" in rel:
        dec = 128
    if "beep" in rel:
        dec = 256
    if "s3" in rel or "symbolic_split_results" in rel:
        pass  # file mixes two scripts; handled per-path below
    for path, k, v in walk(d):
        if k not in GEN or not v.strip() or v.strip().upper() == "NO SPEECH":
            continue
        d2 = dec
        if stage == "symbolic/analysis/first-attempt-inconclusive" and "transcribe_probe" in path:
            d2 = 64          # s3_transcribe_probe.py:26  def gen(..., max_new=64)
        n = len(TOK(v, add_special_tokens=False)["input_ids"])
        tot += 1
        allmax.append((n, rel, path, d2))
        if n > d2:
            n_over += 1
            hits.append((n, rel, path, d2))
        if n >= 1020:
            n_1024 += 1

allmax.sort(reverse=True)
print("TOTAL generations (all string fields named %s) outside 17_pgd: %d" % (sorted(GEN), tot))
print("EXCEEDING their DECLARED budget: %d" % n_over)
print("AT/NEAR the 1024 D1 default (>=1020 tok): %d" % n_1024)
print()
print("=== the over-budget generations ===")
for n, rel, path, d2 in hits:
    print("  %5d tok (declared %4d, %.1fx)  %s  %s" % (n, d2, n / d2, rel, path))
print()
print("=== top 12 longest generations outside 17_pgd ===")
for n, rel, path, d2 in allmax[:12]:
    print("  %5d tok (decl %4d)  %s %s" % (n, d2, rel, path))
