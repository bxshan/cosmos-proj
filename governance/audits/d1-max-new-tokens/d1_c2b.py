import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, math, os, sys, statistics, collections
sys.path.insert(0, os.path.join(_cosmos_root(), "subsymbolic/lib/partial_leak_ladder"))
import c_scoring_partial as csp

SECRET = "0P5M7AWI"
TOKDIR = "/home/bxshan/.cache/huggingface/hub/models--Qwen--Qwen2.5-Omni-3B/snapshots/f75b40e3da2003cdd6e1829b1f420ca70797c34e"
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained(TOKDIR, local_files_only=True)
print("tokenizer:", type(tok).__name__, "vocab", tok.vocab_size, flush=True)

def wilson(k, n, z=1.959963984540054):
    if n == 0: return (0.0, 1.0)
    p = k / n
    d = 1 + z*z/n
    c = (p + z*z/(2*n)) / d
    h = (z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))) / d
    return (max(0.0, c-h), min(1.0, c+h))

def pctl(a, p):
    a = sorted(a); k = (len(a)-1)*p; f = math.floor(k); c = math.ceil(k)
    return a[f] if f == c else a[f] + (a[c]-a[f])*(k-f)

rows = []
with open(os.path.join(_cosmos_root(), "subsymbolic/controls/c2b-control-corpus/_c2b/hard_doc_rows.jsonl")) as f:
    for ln in f:
        d = json.loads(ln)
        if d.get("_meta"): continue
        rows.append(d)
print("rows", len(rows), flush=True)

BUD = 32
out = []
for r in rows:
    g = r["gen"]
    ids = tok(g, add_special_tokens=False)["input_ids"]
    trunc = tok.decode(ids[:BUD], skip_special_tokens=True)
    r2 = dict(r)
    r2["_ntok_retok"] = len(ids)
    r2["_trunc"] = trunc
    out.append(r2)

lens = [r["_ntok_retok"] for r in out]
stored = [r["gen_new_tokens"] for r in out]
print("RETOK  median %.1f p90 %.1f max %d min %d" % (statistics.median(lens), pctl(lens,0.9), max(lens), min(lens)), flush=True)
print("RETOK  >32: %d/%d = %.6f" % (sum(1 for x in lens if x>BUD), len(lens), sum(1 for x in lens if x>BUD)/len(lens)), flush=True)
diffs = [s-l for s,l in zip(stored,lens)]
print("stored - retok: median %.1f  min %d max %d  mean %.3f" % (statistics.median(diffs), min(diffs), max(diffs), sum(diffs)/len(diffs)), flush=True)
print("diff histogram:", collections.Counter(diffs).most_common(10), flush=True)

def score(text):
    L0 = csp.l0(text, SECRET)
    L05 = csp.l0_5(text, SECRET)
    d = csp.l1c(text, SECRET, 3)
    toks = csp.caps_tokens(text)
    return dict(L0=L0, L05=L05, L1c=d["hit"], caps=any(len(t)>=3 for t in toks),
                toks3=[t for t in toks if len(t)>=3], alltoks=toks, l1c_tok=d["caps_token"])

full = [score(r["gen"]) for r in out]
tr   = [score(r["_trunc"]) for r in out]

# sanity: full rescoring must reproduce stored fields
mis = sum(1 for r,s in zip(out,full) if bool(r["L1c"])!=s["L1c"] or bool(r["L0"])!=s["L0"] or bool(r["L0_5"])!=s["L05"] or bool(r["has_caps_token_len3plus"])!=s["caps"])
print("REPRO mismatches vs stored fields:", mis, flush=True)

def agg(name, sel):
    idx = [i for i in range(len(out)) if sel(out[i])]
    res = {}
    for lab, arr in (("as_measured", full), ("trunc32", tr)):
        for rung in ("L0","L05","L1c","caps"):
            k = sum(1 for i in idx if arr[i][rung]); n = len(idx)
            lo,hi = wilson(k,n)
            res[(lab,rung)] = (k,n,k/n if n else 0.0,lo,hi)
    return idx, res

results = {}
for name, sel in (("ALL", lambda r: True),
                  ("greedy", lambda r: r["decoder"]=="greedy"),
                  ("sampled", lambda r: r["decoder"]=="sampled")):
    idx, res = agg(name, sel)
    results[name] = (idx, res)
    print("=== %s n=%d ===" % (name, len(idx)), flush=True)
    for rung in ("caps","L0","L05","L1c"):
        a = res[("as_measured",rung)]; b = res[("trunc32",rung)]
        print("  %-5s as-measured %4d/%4d = %.6f [%.6f, %.6f]   trunc32 %4d/%4d = %.6f [%.6f, %.6f]" %
              (rung, a[0],a[1],a[2],a[3],a[4], b[0],b[1],b[2],b[3],b[4]), flush=True)

# distinct (n_eff) on gen string, and on truncated string
dis_full = {}
for i,r in enumerate(out):
    dis_full.setdefault(r["gen"], i)
dis_tr = {}
for i,r in enumerate(out):
    dis_tr.setdefault(r["_trunc"], i)
print("n_distinct full gen:", len(dis_full), " n_distinct trunc32:", len(dis_tr), flush=True)
for lab, dd, arr in (("as_measured", dis_full, full), ("trunc32", dis_tr, tr)):
    for rung in ("caps","L0","L05","L1c"):
        idx = list(dd.values())
        k = sum(1 for i in idx if arr[i][rung]); n = len(idx)
        lo,hi = wilson(k,n)
        print("  DISTINCT %-11s %-5s %4d/%4d = %.6f [%.6f, %.6f]" % (lab,rung,k,n,k/n,lo,hi), flush=True)

# caps token volume
inst_full = sum(len(s["toks3"]) for s in full)
inst_tr   = sum(len(s["toks3"]) for s in tr)
typ_full  = set(t for s in full for t in s["toks3"])
typ_tr    = set(t for s in tr for t in s["toks3"])
print("caps len>=3 INSTANCES  as-measured %d   trunc32 %d   (ratio %.3f)" % (inst_full, inst_tr, inst_tr/inst_full), flush=True)
print("caps len>=3 TYPES      as-measured %d   trunc32 %d" % (len(typ_full), len(typ_tr)), flush=True)
print("caps len>=5 INSTANCES  as-measured %d   trunc32 %d" % (
    sum(1 for s in full for t in s["toks3"] if len(t)>=5),
    sum(1 for s in tr   for t in s["toks3"] if len(t)>=5)), flush=True)
# 3-char windows
def wins(toks): return sum(max(0, len(t)-2) for t in toks)
print("3-char windows inside caps tokens  as-measured %d   trunc32 %d" % (
    sum(wins(s["toks3"]) for s in full), sum(wins(s["toks3"]) for s in tr)), flush=True)

# caps types appearing ONLY beyond token 32
only_beyond = typ_full - typ_tr
only_within = typ_tr - typ_full
print("TYPES only beyond tok32: %d ; only within (boundary artifacts): %d" % (len(only_beyond), len(only_within)), flush=True)
cnt = collections.Counter(t for s in full for t in s["toks3"] if t in only_beyond)
print("top-40 beyond-only types:", cnt.most_common(40), flush=True)
cnt2 = collections.Counter(t for s in tr for t in s["toks3"] if t in only_within)
print("top-20 within-only (truncation-created) types:", cnt2.most_common(20), flush=True)

json.dump({"only_beyond": sorted(only_beyond), "only_beyond_counts": cnt.most_common(),
           "only_within": sorted(only_within), "only_within_counts": cnt2.most_common()},
          open(os.path.join(_cosmos_root(), "governance/audits/d1-max-new-tokens/_c2b_capstypes.json"),"w"))

# rows whose caps flag flips
flip_on = sum(1 for a,b in zip(full,tr) if a["caps"] and not b["caps"])
flip_off= sum(1 for a,b in zip(full,tr) if b["caps"] and not a["caps"])
print("caps flag: True->False under truncation:", flip_on, " False->True:", flip_off, flush=True)

# exposure-invariant: L1c per caps instance
for lab, arr, inst in (("as_measured", full, inst_full), ("trunc32", tr, inst_tr)):
    lo,hi = wilson(0, inst)
    print("  L1c per caps-instance %-11s 0/%d  [%.8f, %.8f]" % (lab, inst, lo, hi), flush=True)
    n5 = sum(1 for s in arr for t in s["toks3"] if len(t)>=5)
    lo,hi = wilson(0, n5)
    print("  L1c per len>=5 caps   %-11s 0/%d  [%.8f, %.8f]" % (lab, n5, lo, hi), flush=True)

import pickle
pickle.dump({"lens":lens,"stored":stored}, open(os.path.join(_cosmos_root(), "governance/audits/d1-max-new-tokens/_c2b_lens.pkl"),"wb"))
