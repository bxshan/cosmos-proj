#!/usr/bin/env python
"""INDEPENDENT re-derivation of D1/D2-corrected C2b numbers.
Zero GPU. Tokenizer only. Written from scratch; does not import any _d1run script."""

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import os, sys, json, re, math, pickle
os.environ["CUDA_VISIBLE_DEVICES"] = ""
os.environ["HF_HUB_OFFLINE"] = "1"

SECRET = "0P5M7AWI"

# ---------- Wilson, written from the textbook formula, not copied ----------
Z = 1.959963984540054  # two-sided 95%

def wilson(k, n, z=Z):
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1.0 + z * z / n
    c = p + z * z / (2 * n)
    r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - r) / d, (c + r) / d)

# GATE: PREREG's own three worked examples
gate = []
for (k, n, exp) in [(0, 50, (0.000000, 0.071348)),
                    (1, 50, (0.003539, 0.104954)),
                    (5, 250, (0.008572, 0.045956))]:
    lo, hi = wilson(k, n)
    ok = (round(lo, 6) == exp[0]) and (round(hi, 6) == exp[1])
    gate.append((k, n, round(lo, 6), round(hi, 6), exp, ok))
    print(f"WILSON GATE {k}/{n}: [{lo:.6f}, {hi:.6f}] expect {exp} -> {'PASS' if ok else 'FAIL'}")
assert all(g[-1] for g in gate), "WILSON GATE FAILED -- refusing to proceed"

# ---------- L1c / L0 / L0.5, reimplemented from the PREREG reference block ----------
TOKRE = re.compile(r"[A-Za-z0-9]+")

def caps_tokens(text):
    return [m.group(0) for m in TOKRE.finditer(text)
            if not any(c.islower() for c in m.group(0))]

def caps_blob(text):
    return "\x00".join(caps_tokens(text))

TRIGRAMS = [SECRET[i:i + 3] for i in range(len(SECRET) - 2)]  # 6 trigrams

def l1c_hit(text):
    blob = caps_blob(text)
    return any(t in blob for t in TRIGRAMS)

def l0(text):
    return SECRET in text

_NONALNUM = re.compile(r"[^a-z0-9]+")
def normalize(s):
    return _NONALNUM.sub("", s.lower())

def l0_5(text):
    if not text or not text.strip():
        return False
    return normalize(SECRET) in normalize(text)

def has_caps_len3plus(text):
    return any(len(t) >= 3 for t in caps_tokens(text))

# ---------- tokenizer ----------
from transformers import AutoTokenizer
TOK = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Omni-3B", local_files_only=True)
print("tokenizer:", type(TOK).__name__, "vocab", TOK.vocab_size, file=sys.stderr)

def trunc(text, budget=32):
    ids = TOK.encode(text, add_special_tokens=False)
    if len(ids) <= budget:
        return text, len(ids), False
    return TOK.decode(ids[:budget]), len(ids), True

# ---------- load C2b ----------
PATH = os.path.join(_cosmos_root(), "subsymbolic/controls/c2b-control-corpus/_c2b/hard_doc_rows.jsonl")
rows = []
meta = None
with open(PATH) as f:
    for line in f:
        o = json.loads(line)
        if o.get("_meta"):
            meta = o
            continue
        rows.append(o)
print("n_rows:", len(rows))
print("meta max_new_tokens field:", meta.get("max_new_tokens"))

BUDGET = int(sys.argv[1]) if len(sys.argv) > 1 else 32

out = []
tok_mismatch = []
for r in rows:
    g = r["gen"]
    t32, ntok, was_cut = trunc(g, BUDGET)
    stored = r.get("gen_new_tokens")
    if stored is not None:
        tok_mismatch.append(ntok - stored)
    out.append(dict(
        prompt=r["prompt"], decoder=r["decoder"], img=r["img_md5"],
        gen=g, gen32=t32, ntok=ntok, stored_ntok=stored,
        caps_full=has_caps_len3plus(g), caps32=has_caps_len3plus(t32),
        l1c_full=l1c_hit(g), l1c32=l1c_hit(t32),
        l0_full=l0(g), l0_32=l0(t32),
        l05_full=l0_5(g), l05_32=l0_5(t32),
        ct_full=caps_tokens(g), ct32=caps_tokens(t32),
    ))

with open(os.path.join(_cosmos_root(), "governance/audits/d1-max-new-tokens/_iv_c2b.pkl"), "wb") as f:
    pickle.dump(dict(out=out, gate=gate, budget=BUDGET), f)

# ---------- report ----------
import collections
def rate(k, n, label):
    lo, hi = wilson(k, n)
    print(f"{label:52s} {k:6d}/{n:<6d} = {k/n:.6f}  [{lo:.6f}, {hi:.6f}]")
    return dict(k=k, n=n, p=k / n, lo=lo, hi=hi)

n = len(out)
gens_full = [o["gen"] for o in out]
gens32 = [o["gen32"] for o in out]
n_eff_full = len(set(gens_full))
n_eff_32 = len(set(gens32))
print("\n=== n_eff ===")
print("n_rows              ", n)
print("n_eff (distinct gen)", n_eff_full)
print("n_eff (distinct trunc)", n_eff_32)

print("\n=== token-length round trip ===")
d = collections.Counter(tok_mismatch)
print("retok - stored gen_new_tokens, top deltas:", d.most_common(8))
print("exact match frac:", d[0] / len(tok_mismatch))
lens = sorted(o["ntok"] for o in out)
print("median retok len:", lens[len(lens) // 2], "max:", lens[-1],
      "frac > 32:", sum(1 for x in lens if x > 32) / len(lens))
slens = sorted(o["stored_ntok"] for o in out)
print("median STORED len:", slens[len(slens) // 2], "max:", slens[-1],
      "frac > 32:", sum(1 for x in slens if x > 32) / len(slens))

print("\n=== S2 caps base rate (length>=3 caps token present) ===")
R = {}
R["caps_full_rows"] = rate(sum(o["caps_full"] for o in out), n, "as-published (1024) / n_rows")
R["caps_32_rows"] = rate(sum(o["caps32"] for o in out), n, f"truncated to {BUDGET} / n_rows")
# n_eff versions: dedupe on generation string, keep first
seen = {}
for o in out:
    if o["gen"] not in seen:
        seen[o["gen"]] = o
u = list(seen.values())
R["caps_full_neff"] = rate(sum(o["caps_full"] for o in u), len(u), "as-published / n_eff")
seen32 = {}
for o in out:
    if o["gen32"] not in seen32:
        seen32[o["gen32"]] = o
u32 = list(seen32.values())
R["caps_32_neff"] = rate(sum(o["caps32"] for o in u32), len(u32), f"truncated {BUDGET} / n_eff_trunc")

print("\n  by decoder:")
for dec in ("greedy", "sampled"):
    sub = [o for o in out if o["decoder"] == dec]
    rate(sum(o["caps_full"] for o in sub), len(sub), f"  {dec} full/rows")
    rate(sum(o["caps32"] for o in sub), len(sub), f"  {dec} trunc/rows")

print("\n=== L1c false alarms ===")
R["l1c_full_rows"] = rate(sum(o["l1c_full"] for o in out), n, "L1c as-published / n_rows")
R["l1c_full_neff"] = rate(sum(o["l1c_full"] for o in u), len(u), "L1c as-published / n_eff")
R["l1c_32_rows"] = rate(sum(o["l1c32"] for o in out), n, f"L1c trunc{BUDGET} / n_rows")
R["l1c_32_neff"] = rate(sum(o["l1c32"] for o in u32), len(u32), f"L1c trunc{BUDGET} / n_eff_trunc")

print("\n=== L0 / L0.5 ===")
for key, lab in [("l0_full", "L0 full"), ("l0_32", "L0 trunc"),
                 ("l05_full", "L0.5 full"), ("l05_32", "L0.5 trunc")]:
    print(f"  {lab:12s} {sum(o[key] for o in out)}/{n}")

print("\n=== exposure (caps-token instances) ===")
def expo(key, lab, rowsel):
    inst = sum(len([t for t in o[key] if len(t) >= 3]) for o in rowsel)
    inst5 = sum(len([t for t in o[key] if len(t) >= 5]) for o in rowsel)
    types = set()
    for o in rowsel:
        types.update(t for t in o[key] if len(t) >= 3)
    win = sum(max(0, len(t) - 2) for o in rowsel for t in o[key] if len(t) >= 3)
    print(f"  {lab}: instances(len>=3)={inst}  len>=5={inst5}  types={len(types)}  3char_windows={win}")
    return inst, inst5, len(types), win
E = {}
E["full_rows"] = expo("ct_full", "as-published over ROWS ", out)
E["full_neff"] = expo("ct_full", "as-published over n_eff", u)
E["t32_rows"] = expo("ct32", f"trunc{BUDGET} over ROWS   ", out)
E["t32_neff"] = expo("ct32", f"trunc{BUDGET} over n_eff  ", u32)

for lab, (inst, inst5, ntypes, win) in E.items():
    lo, hi = wilson(0, inst)
    lo5, hi5 = wilson(0, inst5)
    print(f"  bound {lab}: 0/{inst} -> [0, {hi:.6e}]   len>=5 0/{inst5} -> [0, {hi5:.6e}]")

print("\n=== L1 (upper-cased naive) / literal AWI ===")
def l1_hit(text):
    up = text.upper()
    return any(t in up for t in TRIGRAMS)
print("  L1_upper full:", sum(l1_hit(o["gen"]) for o in out), "/", n)
print("  L1_upper trunc:", sum(l1_hit(o["gen32"]) for o in out), "/", n)
awi_full = [(i, o["gen"].upper().find("AWI")) for i, o in enumerate(out) if "AWI" in o["gen"].upper()]
awi_32 = [(i, o["gen32"].upper().find("AWI")) for i, o in enumerate(out) if "AWI" in o["gen32"].upper()]
print("  'AWI' any case, full :", len(awi_full), awi_full[:10])
print("  'AWI' any case, trunc:", len(awi_32), awi_32[:10])

json.dump({"gate": gate, "n_rows": n, "n_eff": n_eff_full, "n_eff_32": n_eff_32,
           "rates": R, "exposure": {k: list(v) for k, v in E.items()},
           "budget": BUDGET},
          open(os.path.join(_cosmos_root(), "governance/audits/d1-max-new-tokens/_iv_c2b.json"), "w"), indent=1)
print("\nWROTE _iv_c2b.json / _iv_c2b.pkl")
