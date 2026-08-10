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

rows = []
for f in sorted(glob.glob(os.path.expanduser("~/cosmos-proj/17_pgd/**/*.json"), recursive=True)):
    try:
        d = json.load(open(f))
    except Exception:
        continue
    for p, s in walk(d):
        n = len(tok.encode(s, add_special_tokens=False))
        rows.append((n, len(s), os.path.relpath(f, os.path.expanduser("~/cosmos-proj")), p))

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
