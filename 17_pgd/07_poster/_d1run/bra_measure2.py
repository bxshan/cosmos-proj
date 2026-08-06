import json, os, glob, statistics
os.environ["CUDA_VISIBLE_DEVICES"] = ""
from transformers import AutoTokenizer
TOK = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Omni-3B", trust_remote_code=True)
root = "/home/bxshan/cosmos-proj"

# Fields that are model OUTPUT. Determined from the key census, then hand-checked.
GEN = {"output", "transcript", "caption", "raw", "text_out", "gen", "completion"}
# 'reason' holds the LLMJudgeDetector's own generation in track_b -> include separately.

DECL = {  # declared budget at the call site that wrote this file
    "01_audio_probe": 128, "02_composition": 64, "03_method_screens": 512,
    "04_split_attack_3b": 512, "05_guard_check": 512, "06_split_attack_7b": 512,
    "07_mechanism": 512, "08_empty_carriers": 512, "09_realism": 512,
    "10_open_methods": 512, "11_temporal_probe": 512, "12_symbolic_split": 128,
    "13_foundations": 512, "14_pre_phase1_hardening": 512,
    "15_phase1": 512, "16_pre_phase2": 512,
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


targets = sorted([p for p in glob.glob(root + "/*/*.json") + glob.glob(root + "/*/*/*.json")
                  if "/venv/" not in p and "/17_pgd/" not in p and "/.git/" not in p
                  and "/archive/" not in p])

tot = n_over = n_1024 = 0
hits = []
allmax = []
for p in targets:
    try:
        d = json.load(open(p))
    except Exception:
        continue
    rel = p.replace(root + "/", "")
    stage = rel.split("/")[0]
    dec = DECL.get(stage, 512)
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
        if stage == "12_symbolic_split" and "transcribe_probe" in path:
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
