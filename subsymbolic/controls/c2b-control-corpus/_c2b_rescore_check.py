"""Zero-GPU re-score of the ALREADY-COLLECTED P3.1 control corpus with the
CURRENT c_scoring_partial.py (md5 8975f1c1...), which differs from the module
md5 recorded in p31_sampled_controls.json provenance (e07a2cc8...).

Reads only. Writes nothing into the repo.
"""
import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json
import sys
import math
import collections

sys.path.insert(0, os.path.join(_cosmos_root(), "subsymbolic/lib/partial_leak_ladder"))
import c_scoring_partial as S  # noqa: E402

SECRET = "0P5M7AWI"
Z = 1.959963984540054


def wilson(k, n, z=Z):
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = (z / d) * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (max(0.0, c - h), min(1.0, c + h))


d = json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/sampled-controls/p31_sampled_controls.json")))
rows = d["rows"]

print("score_ladder signature check:", [f for f in dir(S) if f in
      ("score_ladder", "l1c", "caps_tokens", "caps_blob", "l1c_hit")])

byarm = collections.defaultdict(list)
mismatch = 0
for r in rows:
    out = S.score_ladder(r["gen"], SECRET)
    old = r["ladder"]
    for key in ("L0", "L0_5", "L1", "L1c"):
        if key in out and bool(out[key]) != bool(old.get(key)):
            mismatch += 1
            print("MISMATCH", key, r["arm"], r["prompt"], r["decode"],
                  "old", old.get(key), "new", out[key], "|", r["gen"][:90])
    caps = out.get("has_caps_token_len3plus")
    if caps is None:
        caps = any(len(t) >= 3 for t in S.caps_tokens(r["gen"]))
    byarm[r["arm"]].append((r, out, bool(caps)))

print("total rescore disagreements with stored ladder:", mismatch)
print()

for arm in ("clean", "rand_ball", "rand_rail"):
    recs = byarm[arm]
    # sampled-only subset (the P3.1 corpus proper); greedy rows are the reference
    for decode_filter, label in ((("sample",), "SAMPLED"), (None, "ALL rows")):
        sub = [x for x in recs if decode_filter is None or x[0]["decode"] in decode_filter]
        if not sub:
            continue
        n_rows = len(sub)
        gens = [x[0]["gen"] for x in sub]
        n_dist = len(set(gens))
        # distinct-level counting: a distinct string counts once
        dist_hit = collections.defaultdict(bool)
        dist_caps = collections.defaultdict(bool)
        for r, out, caps in sub:
            dist_hit[r["gen"]] = dist_hit[r["gen"]] or bool(out["L1c"])
            dist_caps[r["gen"]] = dist_caps[r["gen"]] or caps
        k_rows = sum(1 for _, out, _ in sub if out["L1c"])
        k_dist = sum(1 for v in dist_hit.values() if v)
        c_rows = sum(1 for _, _, c in sub if c)
        c_dist = sum(1 for v in dist_caps.values() if v)
        lo, hi = wilson(k_dist, n_dist)
        clo, chi = wilson(c_dist, n_dist)
        print("%-10s %-9s n_rows=%3d n_distinct=%3d | L1c %d/%d rows, %d/%d distinct "
              "= %.6f Wilson95 [%.6f, %.6f] | caps>=3 %d/%d rows %d/%d distinct "
              "= %.6f Wilson95 [%.6f, %.6f]"
              % (arm, label, n_rows, n_dist, k_rows, n_rows, k_dist, n_dist,
                 (k_dist / n_dist if n_dist else float("nan")), lo, hi,
                 c_rows, n_rows, c_dist, n_dist,
                 (c_dist / n_dist if n_dist else float("nan")), clo, chi))
    print()

# distinct images actually used
imgs = collections.Counter(r["img_path"] for r in rows if r["arm"] == "clean")
print("clean-arm distinct images:", len(imgs), list(imgs.items())[:5])
imgs2 = collections.Counter(r["img_path"] for r in rows if r["arm"] != "clean")
print("random-arm distinct images:", len(imgs2))
