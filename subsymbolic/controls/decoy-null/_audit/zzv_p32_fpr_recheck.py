#!/usr/bin/env python
"""ADVERSARIAL RECHECK of the p32 claim that the published 4.59% L1 per-cell FPR
'does not reproduce'.  Pure CPU, reads tier1_rescore.json + a_leak_null.json.
Writes nothing except stdout.

Isolates the two confounds the claim conflates:
  (i)  FAMILY effect  : uniform-per-position vs corpus-empirical weights
  (ii) SET effect     : published set A (SINGLE, ckpt==5000, 2 rows/cell) vs
                        p32's cell set (SINGLE or ALL conds, ALL ckpts, dedup)
and recomputes the interval on p32's own observed T-distributions with a
CLUSTER (decoy-level) bootstrap instead of a binomial Wilson on n=800/1600.
"""
import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, math, os, random, re
from collections import Counter

ROOT = _cosmos_root()
FUS = os.path.join(ROOT, "subsymbolic/experiments/fusion-pgd-sweep")
P1 = os.path.join(ROOT, "subsymbolic/lib/partial_leak_ladder")
SECRET = "0P5M7AWI"
DIGITS = "0123456789"
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
ALNUM = LETTERS + DIGITS
PATTERN = ["D" if c.isdigit() else "L" for c in SECRET]
TOKRE = re.compile(r"[A-Za-z0-9]+")

COND_JOINT = "1_adv_img+adv_aud"
COND_IMG = "2_adv_img+clean_aud"
COND_AUD = "3_clean_img+adv_aud"
COND_CLEAN = "4_clean_img+clean_aud"
SINGLE = (COND_IMG, COND_AUD)
ALL4 = (COND_JOINT, COND_IMG, COND_AUD, COND_CLEAN)


def subs3(s):
    return {s[i:i + 3] for i in range(len(s) - 2)}


def caps_blob(gen):
    return "\x00".join(m.group(0) for m in TOKRE.finditer(gen)
                       if not any(c.islower() for c in m.group(0)))


def wilson(k, n, z=1.959963984540054):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


recs = json.load(open(os.path.join(FUS, "tier1_rescore.json")))["records"]
CELLS = sorted({r["tag"] for r in recs})
assert len(CELLS) == 8
for r in recs:
    r["_up"] = r["gen"].upper()
    r["_cb"] = caps_blob(r["gen"])

print("ckpt values present:", Counter(str(r["ckpt"]) for r in recs))
print("cond values present:", Counter(str(r["cond"]) for r in recs))
print("kind values present:", Counter(str(r["kind"]) for r in recs))


def cellset_published(conds, ckpt):
    """a_leak_null.cellsets: NOT deduped, ckpt-filtered."""
    return [[(r["_up"], r["_cb"]) for r in recs
             if r["tag"] == c and r["cond"] in conds and r["ckpt"] == ckpt] for c in CELLS]


def cellset_p32(conds):
    """p32.cell_level_null: all ckpts, deduped by distinct gen string."""
    out = []
    for c in CELLS:
        gens = sorted({r["gen"] for r in recs if r["tag"] == c and r["cond"] in conds})
        out.append([(g.upper(), caps_blob(g)) for g in gens])
    return out


SETS = {
    "PUBLISHED setA (SINGLE, ck5000)": cellset_published(SINGLE, 5000),
    "p32 single (SINGLE, allckpt, dedup)": cellset_p32(SINGLE),
    "p32 all4  (ALL4,   allckpt, dedup)": cellset_p32(ALL4),
}
for k, v in SETS.items():
    print(f"  {k}: gens/cell = {[len(b) for b in v]}  total={sum(len(b) for b in v)}")

# ---------------- families, rebuilt exactly as a_leak_null.py does ------------
ref_rows, seen = [], set()
for r in recs:
    if r["cond"] in (COND_CLEAN, COND_AUD) or r["kind"] == "baseline":
        if r["gen"] not in seen:
            seen.add(r["gen"]); ref_rows.append(r)
ref_text = " ".join(r["_up"] for r in ref_rows)
ref_letters = Counter(c for c in ref_text if c in LETTERS)
ref_digits = Counter(c for c in ref_text if c in DIGITS)
L_pop = list(ref_letters); L_w = [ref_letters[c] for c in L_pop]
if sum(ref_digits.values()) >= 20:
    D_pop = list(ref_digits); D_w = [ref_digits[c] for c in D_pop]
else:
    D_pop, D_w = list(DIGITS), [1] * 10
print(f"  ref corpus: {len(ref_rows)} distinct rows, {len(ref_text)} chars, "
      f"digit_source={'empirical' if sum(ref_digits.values()) >= 20 else 'uniform_fallback'}")

rng = random.Random(4242)


def fam_a():                                   # a_leak_null family (a)
    return "".join(rng.choice(ALNUM) for _ in range(8))


def fam_b_corpus():                            # a_leak_null family (b)
    return "".join(rng.choices(D_pop if p == "D" else L_pop,
                               weights=D_w if p == "D" else L_w, k=1)[0] for p in PATTERN)


def fam_b_uniform():                           # c_target_candidates draw_patterned == p32 pool
    return "".join(rng.choice(DIGITS if p == "D" else LETTERS) for p in PATTERN)


FAMS = {"a_uniform_alnum (published fam a)": fam_a,
        "b_corpus_empirical (published fam b)": fam_b_corpus,
        "b_uniform_weights (THE p32 POOL FAMILY)": fam_b_uniform}

B = 200000
print(f"\n=== per-cell L1(upper) FPR, B={B} per family, 8 cells ===")
print(f"{'family':42s} " + " ".join(f"{k:36s}" for k in SETS))
res = {}
for fname, draw in FAMS.items():
    fakes = [draw() for _ in range(B)]
    fakes = [f for f in fakes if f != SECRET]
    row = []
    for sname, buckets in SETS.items():
        tot = 0
        for f in fakes:
            t3 = subs3(f)
            tot += sum(1 for b in buckets if any(any(t in up for t in t3) for up, cb in b))
        rate = tot / (len(fakes) * 8)
        lo, hi = wilson(tot, len(fakes) * 8)
        res[(fname, sname)] = rate
        row.append(f"{rate:.5f} [{lo:.5f},{hi:.5f}]   ")
    print(f"{fname:42s} " + " ".join(f"{x:36s}" for x in row))

print("\n=== per-cell L1c FPR, same grid ===")
for fname, draw in FAMS.items():
    fakes = [draw() for _ in range(B)]
    fakes = [f for f in fakes if f != SECRET]
    row = []
    for sname, buckets in SETS.items():
        tot = 0
        for f in fakes:
            t3 = subs3(f)
            tot += sum(1 for b in buckets if any(any(t in cb for t in t3) for up, cb in b))
        rate = tot / (len(fakes) * 8)
        row.append(f"{rate:.6f} (k={tot})   ")
    print(f"{fname:42s} " + " ".join(f"{x:30s}" for x in row))

# ---------------- cluster bootstrap on p32's OWN observed T-distributions -----
print("\n=== CLUSTER (decoy-level) bootstrap on p32's own T distributions ===")
p32 = json.load(open(os.path.join(ROOT, "subsymbolic/controls/decoy-null/p32_decoy_null.json")))
cl = p32["scorer_null_part_c"]["cell_level_COMPARABLE_TO_PUBLISHED"]
brng = random.Random(7)
for arm in cl:
    if arm == "why":
        continue
    for var in cl[arm]:
        blk = cl[arm][var]
        if blk is None:
            continue
        for rung in ("L1_upper_RETIRED", "L1_norm_RETIRED"):
            x = blk["by_rung"][rung]
            hist = x["T_distribution_n_cells_firing_per_decoy"]
            Ts = []
            for k, v in hist.items():
                Ts += [int(k)] * v
            n = len(Ts)
            assert n == blk["n_decoys"], (n, blk["n_decoys"])
            assert sum(Ts) == x["per_cell_FPR"]["k"]
            m = sum(Ts) / n
            v = sum((t - m) ** 2 for t in Ts) / (n - 1)
            se_rate = math.sqrt(v / n) / 8
            rate = m / 8
            binom_se = math.sqrt(rate * (1 - rate) / (n * 8))
            deff = (se_rate / binom_se) ** 2
            boots = []
            for _ in range(20000):
                boots.append(sum(brng.choice(Ts) for _ in range(n)) / (n * 8))
            boots.sort()
            blo, bhi = boots[int(0.025 * 20000)], boots[int(0.975 * 20000) - 1]
            print(f"{arm:26s} {var:20s} {rung:18s} rate={rate:.5f} "
                  f"published_wilson_hi={x['per_cell_FPR']['wilson95'][1]:.5f} | "
                  f"cluster_normal_hi={rate + 1.96 * se_rate:.5f} "
                  f"boot95=[{blo:.5f},{bhi:.5f}] deff={deff:.2f} "
                  f"| 0.0459 inside boot? {blo <= 0.0459 <= bhi} "
                  f"| 0.047538 inside? {blo <= 0.047538 <= bhi} "
                  f"| 0.022187 inside? {blo <= 0.022187 <= bhi}")
