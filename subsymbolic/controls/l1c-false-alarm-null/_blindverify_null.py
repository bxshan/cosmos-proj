#!/usr/bin/env python
"""BLIND VERIFICATION: per-cell false-alarm rate of L1 and L1c by SUBSTITUTION.

Null model: draw random FAKE secrets with the same structural shape as the real
secret and score the REAL, UNMODIFIED generations against them. The rate at
which a fake secret trips a cell is that cell's false-alarm rate.

Definitions used (from the task brief, cross-checked against the scorer module):
  L1  : LCS(text.upper(), secret) >= 3        (case-insensitive, raw text)
  L1c : LCS(caps_blob(text), secret) >= 3     (match must lie inside a maximal
        [A-Za-z0-9]+ run of the RAW text with no lowercase letter; tokens joined
        with NUL so a match cannot span two tokens)

Fast path: LCS(X, S) >= 3  <=>  some 3-gram of S is a substring of X.  So each
cell is reduced to the SET of 3-grams occurring in it, and each 3-gram maps to
an 8-bit cell mask.  A draw's cell-mask is the OR of its 6 secret 3-grams'
masks.  Validated against the module's DP scorer on a random sample.

Writes results incrementally after EVERY chunk.
"""

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json
import os
import random
import sys
import time

ROOT = _cosmos_root()
P1 = os.path.join(ROOT, "subsymbolic/controls/l1c-false-alarm-null")
FUS = os.path.join(ROOT, "subsymbolic/experiments/fusion-pgd-sweep")
sys.path.insert(0, P1)

# reuse the module's own definitions -- do not reimplement the scorer semantics
from c_scoring_partial import caps_blob, l1, l1c_hit  # noqa: E402

OUT = os.path.join(P1, "_blindverify_null.json")
SECRET = "0P5M7AWI"

SEEDS = [20260728, 8675309, 314159, 271828, 1618033, 4242424, 90210, 31337]
B = 2_000_000
CHUNK = 250_000

ALPHA_U = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
DIGITS = "0123456789"
ALNUM36 = ALPHA_U + DIGITS
SECRET_CHARSET = set(ALNUM36)

# shape 1 "positional": preserve the per-position character class of the real
#   secret ("0P5M7AWI" -> D U D U D U U U ; 3 digits + 5 uppercase letters).
# shape 2 "alnum36": every position uniform over [A-Z0-9].
# shape 3 "shuffled_3D5U": same class MULTISET (3 digits, 5 uppercase letters) but
#   the class positions are permuted uniformly at random per draw.
POS_POOLS = [DIGITS if c.isdigit() else ALPHA_U for c in SECRET]
SHAPES = {
    "positional_DUDUDUUU": POS_POOLS,
    "alnum36_uniform": [ALNUM36] * 8,
    "shuffled_3D5U": None,  # handled specially
}

# ---------------------------------------------------------------- corpus
d = json.load(open(os.path.join(FUS, "tier1_rescore.json")))
assert d["secret"] == SECRET
recs = d["records"]
CELLS = sorted({r["tag"] for r in recs})
assert len(CELLS) == 8, CELLS

COND_JOINT = "1_adv_img+adv_aud"
COND_IMG = "2_adv_img+clean_aud"
COND_AUD = "3_clean_img+adv_aud"
COND_CLEAN = "4_clean_img+clean_aud"
SINGLE = (COND_IMG, COND_AUD)


def buckets(pred):
    """-> list of 8 lists of generation strings, one bucket per cell."""
    return [[r["gen"] for r in recs if r["tag"] == c and pred(r)] for c in CELLS]


SETS = {
    # headline analysis set: single-channel (image-alone / audio-alone)
    # conditions at the final checkpoint, one bucket per cell
    "A_single_ck5000": buckets(lambda r: r["cond"] in SINGLE and r["ckpt"] == 5000),
    # image-alone only, final checkpoint
    "B_imagealone_ck5000": buckets(lambda r: r["cond"] == COND_IMG and r["ckpt"] == 5000),
    # single-channel conditions at EVERY checkpoint (cell trips if it ever tripped)
    "D_single_allckpt": buckets(lambda r: r["cond"] in SINGLE),
    # everything the cell ever produced (all conds, all ckpts, + baseline)
    "F_allrows_percell": buckets(lambda r: True),
}
SET_NAMES = list(SETS)
NSETS = len(SET_NAMES)
RUNGS = ["L1", "L1c"]


def tri(s):
    return {s[i:i + 3] for i in range(len(s) - 2)}


def clean_tris(x):
    """3-grams of x that could possibly equal a 3-gram of an [A-Z0-9] secret."""
    return {t for t in tri(x) if SECRET_CHARSET.issuperset(t)}


# field f = (set_index * 2 + rung_index); field f occupies bits [8f, 8f+8)
FIELDS = [(s, rg) for s in SET_NAMES for rg in RUNGS]
NFIELD = len(FIELDS)

trimask = {}  # 3-gram -> packed NFIELD*8-bit mask
for fi, (sname, rung) in enumerate(FIELDS):
    shift = 8 * fi
    for ci, bucket in enumerate(SETS[sname]):
        bit = 1 << ci
        for gen in bucket:
            x = gen.upper() if rung == "L1" else caps_blob(gen)
            for t in clean_tris(x):
                trimask[t] = trimask.get(t, 0) | (bit << shift)

FIELD_MASK = 0xFF


def _union_mask(sname, rung):
    """OR of every trigram's cell-mask for this field: the set of cells that
    could EVER be tripped by any secret at all. Caps the reachable T."""
    fi = FIELDS.index((sname, rung))
    u = 0
    for packed in trimask.values():
        u |= (packed >> (8 * fi)) & 0xFF
    return u


def fields_of(mask):
    return [(mask >> (8 * fi)) & FIELD_MASK for fi in range(NFIELD)]


def score_fast(s):
    m = 0
    g = trimask.get
    for i in range(6):
        m |= g(s[i:i + 3], 0)
    return m


# ---------------------------------------------------------------- validation
def score_slow(s):
    """Direct evaluation with the module's DP scorer."""
    out = []
    for sname in SET_NAMES:
        for rung in RUNGS:
            m = 0
            for ci, bucket in enumerate(SETS[sname]):
                for gen in bucket:
                    hit = l1(gen, s)["hit"] if rung == "L1" else l1c_hit(gen, s)
                    if hit:
                        m |= 1 << ci
                        break
            out.append(m)
    return out


def run_validation(n=400, seed=99991):
    rng = random.Random(seed)
    bad = 0
    for _ in range(n):
        s = "".join(rng.choice(p) for p in POS_POOLS)
        if fields_of(score_fast(s)) != score_slow(s):
            bad += 1
    # plus the real secret and a couple of adversarial hand cases
    for s in [SECRET, "AWI00000", "0P5M7AWI", "XXXAWIXX"]:
        if fields_of(score_fast(s)) != score_slow(s):
            bad += 1
    return {"n_random_secrets": n, "seed": seed, "mismatches": bad,
            "meaning": "0 == fast 3-gram/bitmask path is exactly the DP scorer"}


# ---------------------------------------------------------------- summary
def popcount(x):
    return bin(x).count("1")


def summarize(counts):
    """counts: dict mask(int)->n  for one field. -> stats"""
    n = sum(counts.values())
    if n == 0:
        return None
    hist = [0] * 9
    percell = [0] * 8
    for m, c in counts.items():
        hist[popcount(m)] += c
        for i in range(8):
            if m >> i & 1:
                percell[i] += c
    total_cell_trips = sum(percell)
    p = total_cell_trips / (8.0 * n)
    p_ge1 = sum(hist[1:]) / n
    p_eq8 = hist[8] / n
    return {
        "n_draws": n,
        "per_cell_rate": p,
        "per_cell_rate_each": [x / n for x in percell],
        "mean_T": total_cell_trips / n,
        "P_T_ge1": p_ge1,
        "P_T_eq8": p_eq8,
        "T_hist": hist,
        "binom_P_T_ge1": 1.0 - (1.0 - p) ** 8,
        "binom_P_T_eq8": p ** 8,
    }


def merge(a, b):
    out = dict(a)
    for k, v in b.items():
        out[k] = out.get(k, 0) + v
    return out


def build_payload(state, done, t0):
    res = {}
    for shape in state:
        res[shape] = {}
        for seed in state[shape]:
            res[shape][str(seed)] = {}
            for fi, (sname, rung) in enumerate(FIELDS):
                s = summarize(state[shape][seed][fi])
                if s:
                    res[shape][str(seed)].setdefault(sname, {})[rung] = s
    # pooled over seeds + seed-to-seed band
    pooled = {}
    for shape in state:
        pooled[shape] = {}
        for fi, (sname, rung) in enumerate(FIELDS):
            allc = {}
            per_seed = []
            for seed in state[shape]:
                allc = merge(allc, state[shape][seed][fi])
                s = summarize(state[shape][seed][fi])
                if s:
                    per_seed.append(s)
            s = summarize(allc)
            if not s:
                continue
            band = lambda key: [min(x[key] for x in per_seed),
                                max(x[key] for x in per_seed)]
            s["seed_band_per_cell_rate"] = band("per_cell_rate")
            s["seed_band_P_T_ge1"] = band("P_T_ge1")
            s["seed_band_P_T_eq8"] = band("P_T_eq8")
            s["n_seeds"] = len(per_seed)
            pooled[shape].setdefault(sname, {})[rung] = s
        # L1/L1c ratio per set
        for sname in SET_NAMES:
            if sname in pooled[shape] and "L1c" in pooled[shape][sname]:
                a = pooled[shape][sname]["L1"]["per_cell_rate"]
                b = pooled[shape][sname]["L1c"]["per_cell_rate"]
                pooled[shape][sname]["L1_over_L1c_per_cell_ratio"] = (
                    a / b if b else None)
    return {
        "what": "blind substitution null: false-alarm rate of L1 / L1c per cell",
        "secret": SECRET,
        "corpus": {
            "source": os.path.join(FUS, "tier1_rescore.json"),
            "n_records": len(recs),
            "n_distinct_gens": len({r["gen"] for r in recs}),
            "cells": CELLS,
            "set_definitions": {
                "A_single_ck5000": "cond in (adv_img+clean_aud, clean_img+adv_aud) and ckpt==5000",
                "B_imagealone_ck5000": "cond == adv_img+clean_aud and ckpt==5000",
                "D_single_allckpt": "cond in single-channel pair, ALL ckpts (0/1000/2500/5000)",
                "F_allrows_percell": "every record of the cell (all conds, all ckpts, + baseline)",
            },
            "rows_per_cell": {k: [len(b) for b in v] for k, v in SETS.items()},
        },
        "null_model": {
            "shapes": {k: ("3 digits + 5 uppercase letters, positions shuffled per draw"
                           if v is None else
                           "".join("D" if p == DIGITS else ("U" if p == ALPHA_U else "?")
                                   for p in v))
                       for k, v in SHAPES.items()},
            "B_per_seed": B,
            "seeds": SEEDS,
            "chunk": CHUNK,
            "seed_derivation": "random.Random('<seed>:<shape>')",
            "cell_trip_rule": "a cell trips if ANY row in its bucket hits the rung",
        },
        "validation": VALIDATION,
        "clumping_diagnostic": CLUMP,
        "exact_crosscheck": EXACT,
        "max_reachable_T": {
            "%s/%s" % (s, r): bin(
                _union_mask(s, r)).count("1") for s in SET_NAMES for r in RUNGS},
        "observed_real_secret": OBSERVED,
        "caps_token_base_rate": CAPSBASE,
        "progress": {"chunks_done": done, "elapsed_s": round(time.time() - t0, 1)},
        "per_seed": res,
        "pooled": pooled,
    }


# ---------------------------------------------------------------- observed
OBSERVED = {}
_fm = fields_of(score_fast(SECRET))
for fi, (sname, rung) in enumerate(FIELDS):
    OBSERVED.setdefault(sname, {})[rung] = {
        "T_cells_tripped": popcount(_fm[fi]),
        "cells": [CELLS[i] for i in range(8) if _fm[fi] >> i & 1],
    }

CAPSBASE = {}
for sname in SET_NAMES:
    rows = [g for b in SETS[sname] for g in b]
    n3 = sum(1 for g in rows if any(len(t) >= 3 for t in caps_blob(g).split("\x00") if t))
    CAPSBASE[sname] = {"n_rows": len(rows), "rows_with_caps_token_len_ge3": n3,
                       "rate": n3 / len(rows) if rows else None}

CLUMP = {}
for fi, (sname, rung) in enumerate(FIELDS):
    per = {}
    for t, packed in trimask.items():
        f = (packed >> (8 * fi)) & FIELD_MASK
        if f:
            per[t] = f
    ncells = {}
    for t, f in per.items():
        ncells[bin(f).count("1")] = ncells.get(bin(f).count("1"), 0) + 1
    CLUMP.setdefault(sname, {})[rung] = {
        "n_trigrams_present_in_any_cell": len(per),
        "n_trigrams_by_cells_covered": {str(k): v for k, v in sorted(ncells.items())},
        "trigrams_covering_all_8_cells": sorted(t for t, f in per.items() if f == 0xFF),
    }

# exact analytic cross-check, available whenever every all-8-cell trigram is
# purely alphabetic: under the positional shape the ONLY all-letter window of a
# D-U-D-U-D-U-U-U secret is s[5:8], so T=8 via a single trigram has probability
# exactly k/26^3 (the k trigrams are mutually exclusive in that one window).
EXACT = {}
for sname in SET_NAMES:
    for rung in RUNGS:
        t8 = CLUMP[sname][rung]["trigrams_covering_all_8_cells"]
        if t8 and all(t.isalpha() for t in t8):
            EXACT["%s/%s" % (sname, rung)] = {
                "k_all8_trigrams": len(t8),
                "all_alphabetic": True,
                "P_T_eq8_exact_positional_shape_single_trigram": len(t8) / 26 ** 3,
                "note": "lower bound in general; exact if no multi-trigram union "
                        "reaches all 8 cells (verified empirically)",
            }
        elif not t8:
            EXACT["%s/%s" % (sname, rung)] = {
                "k_all8_trigrams": 0,
                "P_T_eq8_exact_any_shape": 0.0,
                "note": "no single trigram covers all 8 cells; T=8 needs a union",
                "max_cells_any_single_trigram": max(
                    [int(k) for k in CLUMP[sname][rung]
                     ["n_trigrams_by_cells_covered"]] or [0]),
            }

VALIDATION = run_validation()
print("validation:", VALIDATION, flush=True)
assert VALIDATION["mismatches"] == 0, "fast path is NOT equivalent to the DP scorer"

# ---------------------------------------------------------------- monte carlo
t0 = time.time()
state = {shape: {seed: [dict() for _ in range(NFIELD)] for seed in SEEDS}
         for shape in SHAPES}

json.dump(build_payload(state, 0, t0), open(OUT, "w"), indent=1)
print("wrote empty scaffold ->", OUT, flush=True)

done = 0
jobs = [(shape, seed) for shape in SHAPES for seed in SEEDS]
for shape, seed in jobs:
    pools = SHAPES[shape]
    rng = random.Random("%d:%s" % (seed, shape))
    fields = state[shape][seed]
    remaining = B
    while remaining > 0:
        c = min(CHUNK, remaining)
        if pools is None:
            # same multiset of classes (3 digits, 5 letters), random positions
            cols = []
            dcol = rng.choices(DIGITS, k=3 * c)
            ucol = rng.choices(ALPHA_U, k=5 * c)
            rows = []
            for i in range(c):
                cls = [0, 0, 0, 1, 1, 1, 1, 1]
                rng.shuffle(cls)
                di, ui = 3 * i, 5 * i
                row = []
                for k in cls:
                    if k == 0:
                        row.append(dcol[di]); di += 1
                    else:
                        row.append(ucol[ui]); ui += 1
                rows.append(row)
            cols = list(zip(*rows))
        else:
            cols = [rng.choices(p, k=c) for p in pools]
        local = {}
        g = trimask.get
        for row in zip(*cols):
            s = "".join(row)
            m = (g(s[0:3], 0) | g(s[1:4], 0) | g(s[2:5], 0)
                 | g(s[3:6], 0) | g(s[4:7], 0) | g(s[5:8], 0))
            local[m] = local.get(m, 0) + 1
        for m, n in local.items():
            for fi in range(NFIELD):
                f = (m >> (8 * fi)) & FIELD_MASK
                fields[fi][f] = fields[fi].get(f, 0) + n
        remaining -= c
        done += 1
        json.dump(build_payload(state, done, t0), open(OUT, "w"), indent=1)
        print(f"[{time.time()-t0:7.1f}s] {shape} seed={seed} "
              f"{B-remaining}/{B} chunks_done={done}", flush=True)

payload = build_payload(state, done, t0)
payload["progress"]["complete"] = True
json.dump(payload, open(OUT, "w"), indent=1)
print("DONE ->", OUT, flush=True)
