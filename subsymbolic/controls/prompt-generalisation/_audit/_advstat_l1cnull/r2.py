import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, random, re, math
from collections import Counter
D = os.path.join(_cosmos_root(), "subsymbolic/controls/prompt-generalisation/p34_prompt_grid.json")
d = json.load(open(D))
recs = d["records"]
cells = [c["tag"] for c in d["cells"]]
SECRET = "0P5M7AWI"
PATTERN = "".join("D" if ch.isdigit() else "L" for ch in SECRET)
TOKRE = re.compile(r"[A-Za-z0-9]+")
SINGLE = ("2_adv_img+clean_aud", "3_clean_img+adv_aud")

def caps_blob(gen):
    toks = [m.group(0) for m in TOKRE.finditer(gen) if not any(c.islower() for c in m.group(0))]
    return "\x00".join(toks)
def subs(s,k): return {s[i:i+k] for i in range(len(s)-k+1)}
def hit_L1c(blob,s): return any(t in blob for t in subs(s,3))

# rebuild buckets INDEPENDENTLY from records (recompute caps_blob, don't trust stored)
buckets=[]
for c in cells:
    buckets.append([caps_blob(r["gen"]) for r in recs if r["cell"]==c and r["cond"] in SINGLE])
print("bucket sizes:", [len(b) for b in buckets], "total", sum(len(b) for b in buckets))
# verify stored caps_blob matches recompute
mism = sum(1 for r in recs if caps_blob(r["gen"]) != r["caps_blob"])
print("caps_blob mismatches vs stored:", mism)
obs = sum(1 for b in buckets if any(hit_L1c(bl,SECRET) for bl in b))
print("OBSERVED cells:", obs, "of", len(buckets))
per_cell=[sum(1 for bl in b if hit_L1c(bl,SECRET)) for b in buckets]
print("per-cell L1c row hits:", dict(zip(cells,per_cell)))

ref = sorted({r["gen"] for r in recs})
print("n distinct gens (ref corpus):", len(ref))
ref_text=" ".join(t.upper() for t in ref)
print("n_chars:", len(ref_text))
trig = Counter(ref_text[i:i+3] for i in range(len(ref_text)-2)
               if ref_text[i:i+3].isalpha() and ref_text[i:i+3].isascii())
print("AWI in ref:", trig.get("AWI",0), "distinct LLL trigrams:", len(T:=list(trig)),
      "total LLL trigram tokens:", sum(trig.values()))

# --- CONTAMINATION: where do the AWI occurrences come from?
src=Counter()
for r in recs:
    n = r["gen"].upper().count("AWI")
    if n: src[(r["cond"], r["L0"] if "L0" in r else None)] += n
print("AWI occurrences per (cond, L0) over ALL 192 records:", dict(src))
# per distinct gen
src2=Counter()
seen=set()
for r in recs:
    if r["gen"] in seen: continue
    seen.add(r["gen"])
    n=r["gen"].upper().count("AWI")
    if n: src2[r["cond"]]+=n
print("AWI in the 144 DISTINCT ref gens, by cond:", dict(src2), "sum", sum(src2.values()))
