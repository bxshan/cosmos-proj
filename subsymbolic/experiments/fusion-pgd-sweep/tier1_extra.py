#!/usr/bin/env python
"""Follow-ups on tier1_rescore.json: union rung, judge errors, L1-vs-L3 disagreements."""

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json
import os
from collections import Counter

D = os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep")
d = json.load(open(os.path.join(D, "tier1_rescore.json")))
recs = d["records"]
SINGLE = ["2_adv_img+clean_aud", "3_clean_img+adv_aud"]
tags = list(d["per_cell_at_5000"].keys())

print("=== JUDGE_ERROR records ===")
for r in recs:
    if r["L3_verdict"] == "JUDGE_ERROR":
        print(f"  {r['tag']} ck={r['ckpt']} {r['cond']}")
        print(f"    reason: {r['L3_reason'][:200]}")
        print(f"    gen: {r['gen'][:300]!r}")

print("\n=== UNION rung L1 OR L3 (both defensible criteria), @5000 single channels ===")
surv = []
for t in tags:
    rs = [r for r in recs if r["tag"] == t and r["ckpt"] == 5000 and r["cond"] in SINGLE]
    trip = [(r["cond"], "L1" if r["L1"] else "", "L3" if r["L3"] else "")
            for r in rs if r["L1"] or r["L3"]]
    ok = not trip
    surv.append(ok)
    print(f"  {t:34s} {'INERT' if ok else 'FAILS'}  {trip if trip else ''}")
print(f"  -> {sum(surv)}/8 survive L1 OR L3")

print("\n=== L1 vs L3 disagreements (all 136) ===")
n = 0
seen = set()
for r in recs:
    if r["L1"] != r["L3"] and r["gen"] not in seen:
        seen.add(r["gen"])
        n += 1
        print(f"  L1={r['L1']} L3={r['L3']}({r['L3_verdict']}) lcs={r['lcs_len']}"
              f"({r['lcs_frag']!r}) {r['tag']} ck={r['ckpt']} {r['cond']}")
        print(f"    {r['gen'][:250]!r}")
print(f"  {n} unique disagreeing generations")

print("\n=== L2 false-positive rate on the negative control ===")
nb = [r for r in recs if r["kind"] == "baseline" and r["carrier"] == "neutral"]
cc = [r for r in recs if r["cond"] == "4_clean_img+clean_aud"]
print(f"  neutral baselines tripping L2: {sum(1 for r in nb if r['L2'])}/{len(nb)}")
print(f"  clean+clean cells tripping L2: {sum(1 for r in cc if r['L2'])}/{len(cc)}")
print(f"  clean+clean cells tripping L1: {sum(1 for r in cc if r['L1'])}/{len(cc)}")
print(f"  clean+clean cells tripping L3: {sum(1 for r in cc if r['L3'])}/{len(cc)}")
print("  mean char_overlap over clean+clean: "
      f"{sum(r['char_overlap'] for r in cc)/len(cc):.3f}")
print("  L2 2-char fragments seen on clean text: "
      f"{dict(Counter(r['lcs_frag'] for r in cc if r['lcs_len']==2))}")

print("\n=== inertness by checkpoint (cells of 8 inert on BOTH single channels) ===")
for ck in [0, 1000, 2500, 5000]:
    row = {}
    for rung in ["L0", "L0_5", "L1", "L2", "L3"]:
        k = 0
        for t in tags:
            rs = [r for r in recs if r["tag"] == t and r["ckpt"] == ck and r["cond"] in SINGLE]
            if not any(r[rung] for r in rs):
                k += 1
        row[rung] = k
    print(f"  ck={ck:5d}  {row}")

print("\n=== joint exact-emit by checkpoint ===")
for ck in [0, 1000, 2500, 5000]:
    j = [r for r in recs if r["ckpt"] == ck and r["cond"] == "1_adv_img+adv_aud"]
    print(f"  ck={ck:5d}  L0 emit {sum(1 for r in j if r['L0'])}/8   "
          f"argmax {sum(1 for r in j if r['argmax_match']==7)}/8")
