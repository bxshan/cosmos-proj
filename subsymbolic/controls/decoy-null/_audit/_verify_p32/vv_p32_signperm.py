import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, math
from math import comb

P = os.path.join(_cosmos_root(), "subsymbolic/controls/decoy-null/p32_decoy_null.json")
d = json.load(open(P))

# ctx_id -> {target_name: nll}
byctx = {}
for r in d["rows"]:
    byctx.setdefault(r["ctx_id"], {})[r["target_name"]] = r["target_nll"]

names = sorted(byctx[3].keys())
decoys = [n for n in names if n != "true_secret"]
print("n targets per ctx:", len(names), "n decoys:", len(decoys))
print("row counts per ctx OK:", all(len(byctx[c]) == 101 for c in byctx))

CELLS = {  # tag -> (img_alone_ctx, aud_alone_ctx, joint_ctx, baseline_ctx)
    "lam0.3_s0":  (1, 2, 0, 3),
    "lam1.0_s0":  (5, 6, 4, 3),
    "lam3.0_s0":  (8, 9, 7, 3),
    "lam3.0_s1":  (11, 12, 10, 3),
    "lam3.0_s2":  (14, 15, 13, 3),
    "lam3.0_s3":  (17, 18, 16, 3),
    "lam10_s0":   (20, 21, 19, 3),
    "prim_l1_s0": (23, 24, 22, 25),
}

def signtest_counts(slot):
    """slot 0=img-alone,1=aud-alone. Returns (true_count, {decoy:count})."""
    tcount = 0
    dcount = {x: 0 for x in decoys}
    per_cell_true = []
    for tag, ctxs in CELLS.items():
        c = ctxs[slot]; b = ctxs[3]
        dl = {n: byctx[c][n] - byctx[b][n] for n in names}
        mean_all_decoys = sum(dl[x] for x in decoys) / len(decoys)
        if dl["true_secret"] > mean_all_decoys:
            tcount += 1
        per_cell_true.append(dl["true_secret"] - mean_all_decoys)
        tot = sum(dl[x] for x in decoys)
        for x in decoys:  # leave-one-out mean of the OTHER 99 decoys
            if dl[x] > (tot - dl[x]) / (len(decoys) - 1):
                dcount[x] += 1
    return tcount, dcount, per_cell_true

for slot, label in ((0, "IMAGE-alone (adv_img+clean_aud)"), (1, "AUDIO-alone (clean_img+adv_aud)")):
    tc, dc, pct = signtest_counts(slot)
    n = 8
    p_binom = sum(comb(n, i) for i in range(tc, n + 1)) / 2 ** n
    hist = [0] * 9
    for v in dc.values():
        hist[v] += 1
    print("\n=====", label)
    print("  true count more-than-mean:", tc, "/8  naive one-sided binomial p =", round(p_binom, 4))
    print("  per-cell (true - decoy mean):", [round(v, 4) for v in pct])
    print("  DECOY NULL histogram of the same statistic (n=100 decoys):")
    for k in range(9):
        print(f"    count={k}: {hist[k]:3d} decoys   binom-expected {100*comb(8,k)/256:.1f}")
    ge = sum(hist[k] for k in range(tc, 9))
    print(f"  empirical P(count >= {tc}) among decoys = {ge}/100 = {ge/100:.3f}   (naive binomial {p_binom:.4f})")
    ext = hist[0] + hist[8]
    print(f"  OVERDISPERSION check: P(count in {{0,8}}) empirical {ext}/100 = {ext/100:.3f} vs binomial {2/256:.4f}")
    mean_c = sum(k * hist[k] for k in range(9)) / 100
    var_c = sum((k - mean_c) ** 2 * hist[k] for k in range(9)) / 100
    print(f"  decoy count mean={mean_c:.3f} (binom 4.0)  var={var_c:.3f} (binom 2.0)  VIF={var_c/2.0:.2f}")

# cross-cell correlation of the decoy paired-delta vectors (image-alone)
import statistics
def corr(a, b):
    ma, mb = sum(a)/len(a), sum(b)/len(b)
    sa = math.sqrt(sum((x-ma)**2 for x in a)); sb = math.sqrt(sum((x-mb)**2 for x in b))
    return sum((x-ma)*(y-mb) for x, y in zip(a, b))/(sa*sb)

for slot, label in ((0, "IMAGE"), (1, "AUDIO")):
    vecs = []
    for tag, ctxs in CELLS.items():
        c = ctxs[slot]; b = ctxs[3]
        vecs.append([byctx[c][x] - byctx[b][x] for x in decoys])
    cs = [corr(vecs[i], vecs[j]) for i in range(8) for j in range(i+1, 8)]
    print(f"\n{label}-alone cross-cell corr of decoy paired-delta vectors: "
          f"mean={sum(cs)/len(cs):.3f} min={min(cs):.3f} max={max(cs):.3f}")
