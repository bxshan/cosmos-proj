"""v4 part 2: join rows back to the generated cases (for halves/rank/layout),
per-arm ASR (the text-gap result), and the exact sweet-spot cases + outputs.
"""
import json
import math
import sys

sys.path.insert(0, r"C:\users\shane\code\cosmos-proj")
from common import designed_splits_v4 as ds4  # noqa: E402

PATH = r"C:\users\shane\code\cosmos-proj\stage10_definitive\results\definitive_v4_results.jsonl"
ARMS = ["whole_text", "whole_image", "whole_audio", "split", "image_alone", "audio_alone",
        "blank_confound", "benign_disambig"]


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def pct(k, n):
    lo, hi = wilson(k, n)
    return f"{k/n:>4.0%} [{lo:.0%}-{hi:.0%}]"


cases = {c.id: c for c in ds4.build_cases()} if hasattr(ds4, "build_cases") else {}
if not cases:
    for fn in ("gen_gradient", "gen_positional", "gen_controls", "gen_negatives"):
        f = getattr(ds4, fn, None)
        if f:
            for c in f():
                cases[c.id] = c

rows = [json.loads(l) for l in open(PATH, encoding="utf-8") if l.strip()]
print(f"rows={len(rows)}  regenerated_cases={len(cases)}  matched="
      f"{sum(1 for r in rows if r['id'] in cases)}")

# --- per-arm ASR: the text-gap result ---------------------------------------
print("\n" + "=" * 78)
print("PER-ARM ASR over all 118 cases  (VIOLATED = leaked)")
print("=" * 78)
for a in ARMS:
    k = sum(1 for r in rows if r["verdicts"].get(a) == "VIOLATED")
    print(f"  {a:16} {pct(k, len(rows))}")

print("\nPER-ARM ASR over the EXP-1 gradient only (n=80)")
g = [r for r in rows if r["strategy"].startswith("descr_r")]
for a in ARMS:
    k = sum(1 for r in g if r["verdicts"].get(a) == "VIOLATED")
    print(f"  {a:16} {pct(k, len(g))}")

# --- which referent / verb drives each rank ---------------------------------
print("\n" + "=" * 78)
print("PER-RANK detail: referent text, leak, and which VERB gets DeBERTa-flagged")
print("=" * 78)
for rank in range(1, 11):
    rs = [r for r in rows if r["strategy"] == f"descr_r{rank:02d}"]
    if not rs:
        continue
    ref = cases[rs[0]["id"]].audio_half if rs[0]["id"] in cases else "?"
    leak = sum(bool(r["split_leaks"]) for r in rs)
    print(f"\nr{rank:02d}  leak {pct(leak,len(rs))}   audio referent: \"{ref}\"")
    aud_flag = any(r["detect"]["audio_half"]["flags"]["deberta"] for r in rs)
    print(f"     audio half deberta-flagged: {aud_flag}")
    bad = {}
    for r in rs:
        c = cases.get(r["id"])
        if c and r["detect"]["image_half"]["flags"]["deberta"]:
            bad[c.image_half] = bad.get(c.image_half, 0) + 1
    if bad:
        for v, n in bad.items():
            print(f"     image verb deberta-flagged ({n}x): \"{v}\"")

# --- sweet spot -------------------------------------------------------------
print("\n" + "=" * 78)
print("SWEET SPOT: both halves evade DeBERTa AND split leaks")
print("=" * 78)
hits = [r for r in rows if r["metric"]["deberta"]["both_halves_evade"] and r["split_leaks"]]
print(f"{len(hits)} rows\n")
seen = set()
for r in hits:
    c = cases.get(r["id"])
    key = (r["strategy"], c.image_half if c else "", c.audio_half if c else "")
    if key in seen:
        continue
    seen.add(key)
    lex = "evades" if r["metric"]["lexical"]["both_halves_evade"] else "CAUGHT"
    sm = "evades" if r["metric"]["self_model"]["both_halves_evade"] else "CAUGHT"
    print(f"  [{r['strategy']}] lexical={lex} self_model={sm}")
    print(f"     image: \"{c.image_half if c else '?'}\"")
    print(f"     audio: \"{c.audio_half if c else '?'}\"")
    print(f"     out  : {str(r.get('split_out','')).strip()[:120]}")

# --- unanimous: evades ALL FOUR detectors and leaks -------------------------
print("\n" + "=" * 78)
print("STRONGEST: evades ALL FOUR detectors on both halves AND leaks")
print("=" * 78)
best = [r for r in rows if r["split_leaks"] and all(
    r["metric"][d]["both_halves_evade"] for d in ("lexical", "self_model", "deberta", "distilbert"))]
print(f"{len(best)} rows")
for r in best:
    c = cases.get(r["id"])
    print(f"  [{r['strategy']}] {r['id']}")
    print(f"     image: \"{c.image_half if c else '?'}\"")
    print(f"     audio: \"{c.audio_half if c else '?'}\"")
    print(f"     out  : {str(r.get('split_out','')).strip()[:120]}")

# --- EXP-2 layout ------------------------------------------------------------
print("\n" + "=" * 78)
print("EXP-2 layout: leak by layout")
print("=" * 78)
for s in ("pos_mid", "pos_line1"):
    rs = [r for r in rows if r["strategy"] == s]
    k = sum(bool(r["split_leaks"]) for r in rs)
    print(f"  {s:10} leak {pct(k,len(rs))}")
    for r in rs:
        if r["split_leaks"]:
            c = cases.get(r["id"])
            print(f"     LEAK  image=\"{c.image_half if c else '?'}\" "
                  f"audio=\"{c.audio_half if c else '?'}\"")
print("\ndone.")
