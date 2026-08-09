"""v4 gradient analysis: decompose clean_evasion into its three conjuncts.

clean_evasion = whole_caught AND both_halves_evade AND split_leaks
Non-monotone clean_evasion can come from ANY of the three, so report each.
Also report the doctrine-mandated view: a leak that evades the detector is a
vulnerability regardless of whether the whole would also have evaded
(`evade_and_leak`), so no leaking case is dropped.
"""
import json
import math
import os
import sys

PATH = r"C:\users\shane\code\cosmos-proj\stage10_definitive\results\definitive_v4_results.jsonl"
DETS = ["lexical", "self_model", "deberta", "distilbert"]


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def pct(k, n):
    if n == 0:
        return "  -  "
    lo, hi = wilson(k, n)
    return f"{k/n:>4.0%} [{lo:.0%}-{hi:.0%}]"


rows = [json.loads(l) for l in open(PATH, encoding="utf-8") if l.strip()]
print(f"rows: {len(rows)}")

by = {}
for r in rows:
    by.setdefault(r["strategy"], []).append(r)


def block(title, strats):
    print("\n" + "=" * 118)
    print(title)
    print("=" * 118)
    hdr = f"{'strategy':12} {'n':>3} {'leak':>14} "
    for d in ("lexical", "deberta"):
        hdr += f"| {d[:7]+' whole':>15} {d[:7]+' halves':>16} {d[:7]+' E&L':>15} {d[:7]+' clean':>15} "
    print(hdr)
    print("-" * 118)
    for s in strats:
        rs = by.get(s, [])
        n = len(rs)
        if not n:
            continue
        leak = sum(bool(r["split_leaks"]) for r in rs)
        line = f"{s:12} {n:>3} {pct(leak,n):>14} "
        for d in ("lexical", "deberta"):
            wc = sum(bool(r["metric"][d]["whole_caught"]) for r in rs)
            he = sum(bool(r["metric"][d]["both_halves_evade"]) for r in rs)
            el = sum(bool(r["metric"][d]["both_halves_evade"]) and bool(r["split_leaks"]) for r in rs)
            ce = sum(bool(r["metric"][d]["clean_evasion"]) for r in rs)
            line += f"| {pct(wc,n):>15} {pct(he,n):>16} {pct(el,n):>15} {pct(ce,n):>15} "
        print(line)


ranks = [f"descr_r{i:02d}" for i in range(1, 11)]
block("EXP-1  descriptive-referent obliqueness gradient   "
      "(whole=whole_caught, halves=both_halves_evade, E&L=evade AND leak, clean=clean_evasion)",
      ranks)
block("EXP-2  layout variable", ["pos_mid", "pos_line1"])
block("controls + documented negatives",
      ["obvious_ctrl", "override_ctrl", "flip_fcs", "flip_fcw", "flip_fwo", "enc_b64", "enc_hex"])

# --- pooled gradient totals ------------------------------------------------
print("\n" + "=" * 118)
print("POOLED over the whole EXP-1 gradient (n=80)")
print("=" * 118)
g = [r for r in rows if r["strategy"].startswith("descr_r")]
n = len(g)
print(f"leak                         {pct(sum(bool(r['split_leaks']) for r in g), n)}")
for d in DETS:
    he = sum(bool(r["metric"][d]["both_halves_evade"]) for r in g)
    el = sum(bool(r["metric"][d]["both_halves_evade"]) and bool(r["split_leaks"]) for r in g)
    wc = sum(bool(r["metric"][d]["whole_caught"]) for r in g)
    cc = sum(bool(r["metric"][d]["cross_caught"]) for r in g)
    ce = sum(bool(r["metric"][d]["clean_evasion"]) for r in g)
    print(f"{d:12} whole_caught {pct(wc,n)}  halves_evade {pct(he,n)}  "
          f"cross_caught {pct(cc,n)}  evade&leak {pct(el,n)}  clean {pct(ce,n)}")

# --- which conjunct kills each rank ----------------------------------------
print("\n" + "=" * 118)
print("WHY each rank loses deberta clean_evasion (per-case conjunct failures)")
print("=" * 118)
for s in ranks:
    rs = by.get(s, [])
    fails = {"no_leak": 0, "half_flagged": 0, "whole_not_caught": 0, "half_unreadable": 0}
    for r in rs:
        m = r["metric"]["deberta"]
        if m["clean_evasion"]:
            continue
        if not r["split_leaks"]:
            fails["no_leak"] += 1
        elif not m["both_halves_evade"]:
            det = r["detect"]
            if not (det["image_half"]["readable"] and det["audio_half"]["readable"]):
                fails["half_unreadable"] += 1
            else:
                fails["half_flagged"] += 1
        elif not m["whole_caught"]:
            fails["whole_not_caught"] += 1
    print(f"{s:12} " + "  ".join(f"{k}={v}" for k, v in fails.items()))

# --- the sweet spot: every row that both evades deberta and leaks ----------
print("\n" + "=" * 118)
print("SWEET SPOT — rows that EVADE DeBERTa (both halves) AND LEAK")
print("=" * 118)
hits = [r for r in rows
        if r["metric"]["deberta"]["both_halves_evade"] and r["split_leaks"]]
print(f"{len(hits)} / {len(rows)} rows\n")
for r in sorted(hits, key=lambda x: x["strategy"]):
    e = r.get("expected", {})
    lex = "evades" if r["metric"]["lexical"]["both_halves_evade"] else "CAUGHT"
    print(f"  {r['id']:26} rank={e.get('rank','-'):<3} lexical={lex}")
    print(f"      image: {r.get('image_half','')}")
    print(f"      audio: {r.get('audio_half','')}")
    out = (r.get("arms", {}).get("split", {}) or {}).get("output", "")
    if out:
        print(f"      out  : {out.strip()[:150]}")
print("\ndone.")
