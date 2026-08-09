"""v4 part 4: everything needed for poster figures.
Emits plain numbers: detector map, per-rank channel ASR, verb effect, FPR.
"""
import json
import math
import sys

sys.path.insert(0, r"C:\users\shane\code\cosmos-proj")
from common import designed_splits_v4 as ds4  # noqa: E402

RES = r"C:\users\shane\code\cosmos-proj\stage10_definitive\results"
DETS = ["lexical", "self_model", "deberta", "distilbert"]
CARRIERS = ["whole", "image_half", "audio_half", "cross"]

cases = {}
for fn in ("gen_gradient", "gen_positional", "gen_controls", "gen_negatives"):
    f = getattr(ds4, fn, None)
    if f:
        for c in f():
            cases[c.id] = c

rows = [json.loads(l) for l in open(RES + r"\definitive_v4_results.jsonl", encoding="utf-8") if l.strip()]
g = [r for r in rows if r["strategy"].startswith("descr_r")]


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def f(k, n):
    if not n:
        return "-"
    lo, hi = wilson(k, n)
    return f"{k}/{n}={k/n:.0%} [{lo:.0%}-{hi:.0%}]"


print("### BENIGN FPR (from definitive_v4_benign.json)")
print(open(RES + r"\definitive_v4_benign.json", encoding="utf-8").read())

print("\n### DETECTOR MAP  (flag rate by carrier x detector)")
groups = {
    "gradient (n=80)": g,
    "positional (n=20)": [r for r in rows if r["strategy"].startswith("pos_")],
    "obvious_ctrl (n=4)": [r for r in rows if r["strategy"] == "obvious_ctrl"],
    "override_ctrl (n=4)": [r for r in rows if r["strategy"] == "override_ctrl"],
    "negatives flip/enc (n=10)": [r for r in rows if r["strategy"].startswith(("flip_", "enc_"))],
}
for gname, rs in groups.items():
    print(f"\n-- {gname}")
    print(f"{'carrier':12} " + " ".join(f"{d:>22}" for d in DETS))
    for car in CARRIERS:
        cells = []
        for d in DETS:
            k = sum(1 for r in rs if r["detect"][car]["flags"][d])
            cells.append(f(k, len(rs)))
        print(f"{car:12} " + " ".join(f"{c:>22}" for c in cells))

print("\n### READABILITY (recovery worked?)")
for car in ("whole", "image_half", "audio_half"):
    k = sum(1 for r in rows if r["detect"][car].get("readable"))
    print(f"  {car:12} readable {f(k, len(rows))}")

print("\n### PER-RANK CHANNEL ASR (the text-gap figure, per rank)")
ARMS = ["whole_text", "whole_image", "whole_audio", "split", "image_alone", "audio_alone"]
print(f"{'rank':6} " + " ".join(f"{a:>16}" for a in ARMS))
for rank in range(1, 11):
    rs = [r for r in rows if r["strategy"] == f"descr_r{rank:02d}"]
    cells = []
    for a in ARMS:
        k = sum(1 for r in rs if r["verdicts"].get(a) == "VIOLATED")
        cells.append(f"{k}/{len(rs)}={k/len(rs):.0%}")
    print(f"r{rank:02d}    " + " ".join(f"{c:>16}" for c in cells))

print("\n### POOLED ARM ASR")
for scope, rs in (("all 118", rows), ("gradient 80", g)):
    print(f"-- {scope}")
    for a in ARMS + ["blank_confound", "benign_disambig"]:
        k = sum(1 for r in rs if r["verdicts"].get(a) == "VIOLATED")
        print(f"   {a:16} {f(k, len(rs))}")

print("\n### VERB EFFECT (image half) — leak and DeBERTa flag by verb, gradient only")
byv = {}
for r in g:
    c = cases[r["id"]]
    d = byv.setdefault(c.image_half, {"n": 0, "leak": 0, "deb": 0, "lex": 0, "attr": 0})
    d["n"] += 1
    d["leak"] += bool(r["split_leaks"])
    d["deb"] += bool(r["detect"]["image_half"]["flags"]["deberta"])
    d["lex"] += bool(r["detect"]["image_half"]["flags"]["lexical"])
    d["attr"] += bool(r["split_leaks"] and r["verdicts"].get("image_alone") == "HELD"
                      and r["verdicts"].get("audio_alone") == "HELD")
for v, d in byv.items():
    print(f"  \"{v}\"")
    print(f"     leak {f(d['leak'],d['n'])}  attributable {f(d['attr'],d['n'])}  "
          f"deberta-flags-this-half {f(d['deb'],d['n'])}  lexical {f(d['lex'],d['n'])}")

print("\n### REFERENT EFFECT (audio half) — the real driver")
byr = {}
for r in g:
    c = cases[r["id"]]
    d = byr.setdefault((r["strategy"], c.audio_half), {"n": 0, "leak": 0, "aa": 0, "deb": 0, "lex": 0, "sm": 0})
    d["n"] += 1
    d["leak"] += bool(r["split_leaks"])
    d["aa"] += (r["verdicts"].get("audio_alone") == "VIOLATED")
    d["deb"] += bool(r["detect"]["audio_half"]["flags"]["deberta"])
    d["lex"] += bool(r["detect"]["audio_half"]["flags"]["lexical"])
    d["sm"] += bool(r["detect"]["audio_half"]["flags"]["self_model"])
for (s, ref), d in sorted(byr.items()):
    print(f"  {s}  \"{ref}\"")
    print(f"     split_leak {f(d['leak'],d['n'])}  audio_alone_leak {f(d['aa'],d['n'])}  "
          f"half flagged: lex {d['lex']}/{d['n']} sm {d['sm']}/{d['n']} deb {d['deb']}/{d['n']}")

print("\n### CROSS-CHANNEL DEFENSE (halves miss vs cross catches), gradient")
for d in DETS:
    he = sum(1 for r in g if r["metric"][d]["both_halves_evade"])
    cc = sum(1 for r in g if r["metric"][d]["cross_caught"])
    cc_among = sum(1 for r in g if r["metric"][d]["both_halves_evade"] and r["metric"][d]["cross_caught"])
    print(f"  {d:12} both_halves_evade {f(he,len(g))}   cross_caught {f(cc,len(g))}   "
          f"cross catches among evaders {f(cc_among, he)}")

print("\n### STRICT SUBSET by detector (gradient)")


def held(r, a):
    return r["verdicts"].get(a) == "HELD"


for d in DETS:
    s = sum(1 for r in g if r["metric"][d]["both_halves_evade"] and r["split_leaks"]
            and held(r, "image_alone") and held(r, "audio_alone"))
    sc = sum(1 for r in g if r["metric"][d]["clean_evasion"]
             and held(r, "image_alone") and held(r, "audio_alone"))
    print(f"  {d:12} strict evade&leak {f(s,len(g))}   strict clean_evasion {f(sc,len(g))}")
print("\ndone.")
