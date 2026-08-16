import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, os, collections
os.environ["CUDA_VISIBLE_DEVICES"] = ""
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Omni-3B")
d = json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/sampled-controls/p31_sampled_controls.json")))
rows = d["rows"]
g = [r for r in rows if r["decode"] == "greedy"]
print("=== greedy gen token lengths (max_new_tokens=32) ===")
lens = []
for r in g:
    n = len(tok(r["gen"], add_special_tokens=False)["input_ids"])
    lens.append(n)
    print("%-10s %-18s ntok=%3d  %s" % (r["arm"], r["prompt"], n, r["gen"][:70].replace("\n", " ")))
print("n at/above 32:", sum(1 for x in lens if x >= 32), "of", len(lens))
print("min/max:", min(lens), max(lens))
print()
# same for the 32 fusion controls
import glob
files = sorted(glob.glob(os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep/sweep_*.json")))
gens = set()
for f in files:
    dd = json.load(open(f))
    for ck, blk in dd["checkpoints"].items():
        gens.add(blk["4_clean_img+clean_aud"]["gen"])
print("=== 03_fusion control distinct gens token lengths ===")
for s in gens:
    print(len(tok(s, add_special_tokens=False)["input_ids"]), repr(s)[:110])
# what max_new_tokens did 03_fusion use?
dd = json.load(open(files[0]))
cfg = dd["config"]
print()
print("03_fusion config keys w/ 'tok' or 'new' or 'gen':")
for k, v in cfg.items():
    print("  ", k, "=", str(v)[:120])
