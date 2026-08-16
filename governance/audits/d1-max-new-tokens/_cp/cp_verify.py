import json, os, re, math
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Omni-3B")

Z = 1.959963984540054
def wilson(k, n):
    if n == 0: return (0.0, 1.0)
    p = k / n; d = 1 + Z*Z/n
    c = (p + Z*Z/(2*n)) / d
    h = Z*math.sqrt(p*(1-p)/n + Z*Z/(4*n*n)) / d
    return (max(0.0, c-h), min(1.0, c+h))
# GATE
assert [round(x,6) for x in wilson(0,50)] == [0.0, 0.071348], wilson(0,50)
assert [round(x,6) for x in wilson(1,50)] == [0.003539, 0.104954], wilson(1,50)
assert [round(x,6) for x in wilson(5,250)] == [0.008572, 0.045956], wilson(5,250)
print("WILSON GATE PASS")

def trunc32(s, B=32):
    ids = tok(s, add_special_tokens=False)["input_ids"]
    return tok.decode(ids[:B], skip_special_tokens=True) if len(ids) > B else s

CAPS = re.compile(r"[A-Z0-9]{3,}")
def has_caps(s):
    for m in CAPS.finditer(s):
        t = m.group(0)
        if any(c.isalpha() for c in t): return True
    return False

d = json.load(open("subsymbolic/controls/sampled-controls/p31_sampled_controls.json"))
clean = [r for r in d["rows"] if r.get("arm") == "clean"]
gens = [r["gen"] for r in clean]
tr = [trunc32(g) for g in gens]
print("P3.1 ARM_EASY (clean arm):")
print("  n_rows", len(gens), "n_distinct", len(set(gens)), "n_distinct_trunc32", len(set(tr)))
k = sum(has_caps(g) for g in gens); kt = sum(has_caps(g) for g in tr)
print("  caps as-measured %d/%d = %.6f %s" % (k, len(gens), k/len(gens), wilson(k,len(gens))))
print("  caps trunc32     %d/%d = %.6f %s" % (kt, len(tr), kt/len(tr), wilson(kt,len(tr))))
print("  L1c 0/165 wilson", wilson(0,165), " 0/160 wilson", wilson(0,160))
lens = [len(tok(g, add_special_tokens=False)["input_ids"]) for g in gens]
print("  tokens: median %d max %d frac_over32 %.4f" % (sorted(lens)[len(lens)//2], max(lens), sum(l>32 for l in lens)/len(lens)))
sub = [r for r in clean if r.get("decode") == "sampled"] or None
print("  decode counts:", {x: sum(1 for r in clean if r.get("decode")==x) for x in set(r.get("decode") for r in clean)})
