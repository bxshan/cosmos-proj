import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, sys, re, collections, math
sys.path.insert(0, os.path.join(_cosmos_root(), "subsymbolic/lib/partial_leak_ladder"))
import c_scoring_partial as C

d = json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/sampled-controls/p31_sampled_controls.json")))
rows = d["rows"]
samp = [x for x in rows if x["decode"] == "sampled"]

print("=== L1c SUBSTRATE base rate (can L1c fire at all?) ===")
for label, rs in (("all 245", rows), ("sampled 224", samp)):
    n = len(rs)
    k = sum(1 for x in rs if x["ladder"]["has_caps_token_len3plus"])
    print("%s: rows with ANY caps token len>=3: %d/%d = %.4f" % (label, k, n, k / n))

alltok = collections.Counter()
for x in rows:
    for t in C.caps_tokens(x["gen"]):
        alltok[t] += 1
print("caps tokens seen across corpus (top 25):", alltok.most_common(25))
print("n distinct caps tokens:", len(alltok))
print("n caps-token occurrences len>=3:", sum(v for t, v in alltok.items() if len(t) >= 3))

print()
print("=== the two L1 rows: could L1c have fired at all? ===")
for x in rows:
    if x["ladder"]["L1"]:
        lc = C.l1c(x["gen"], "0P5M7AWI", k=3)
        print(x["arm"], x["condition"], "draw", x["draw"], "->", lc)

def wilson(k, n, z=1.959963985):
    if n == 0: return (0.0, 1.0)
    p = k / n
    den = 1 + z*z/n
    c = (p + z*z/(2*n)) / den
    h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / den
    return (max(0.0, c-h), min(1.0, c+h))
print()
print("=== Wilson 95% CIs ===")
print("L1  2/224 :", 2/224, wilson(2,224))
print("L1  2/245 :", 2/245, wilson(2,245))
print("L1c 0/224 :", 0.0, wilson(0,224))
print("L1c 0/245 :", 0.0, wilson(0,245))

print()
print("=== McNemar exact, L1 vs L1c paired ===")
b = sum(1 for x in rows if x["ladder"]["L1"] and not x["ladder"]["L1c"])
c_ = sum(1 for x in rows if x["ladder"]["L1c"] and not x["ladder"]["L1"])
print("b(L1+/L1c-)=%d c(L1-/L1c+)=%d" % (b, c_))
nd = b + c_
if nd:
    lo = min(b, c_)
    tail = sum(math.comb(nd, i) for i in range(0, lo + 1)) / 2**nd
    print("exact one-sided p =", tail, " two-sided p =", min(1.0, 2*tail))

print()
print("=== power of n=224 to see an L1c false alarm at published FPR ===")
for f in (1.0e-4, 1.67e-4, 2.5e-4):
    print("  FPR %.2e -> E[hits over 224]=%.4f  P(>=1)=%.4f" % (f, f*224, 1-(1-f)**224))

print()
print("=== fragment prevalence ===")
cnt = collections.Counter()
tot = 0
for x in rows:
    n = C.normalize(x["gen"])
    tot += len(n)
    cnt["rows_has_awi"] += ("awi" in n)
    cnt["rows_has_aw"] += ("aw" in n)
    cnt["rows_has_wi"] += ("wi" in n)
    cnt["awi_occurrences"] += len(re.findall("awi", n))
print(dict(cnt), "total normalized chars:", tot)
