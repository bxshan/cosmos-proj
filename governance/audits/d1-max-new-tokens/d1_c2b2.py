import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, math, sys, collections
sys.path.insert(0,os.path.join(_cosmos_root(), "subsymbolic/lib/partial_leak_ladder"))
import c_scoring_partial as csp
from transformers import AutoTokenizer
SECRET="0P5M7AWI"
TOKDIR="/home/bxshan/.cache/huggingface/hub/models--Qwen--Qwen2.5-Omni-3B/snapshots/f75b40e3da2003cdd6e1829b1f420ca70797c34e"
tok=AutoTokenizer.from_pretrained(TOKDIR, local_files_only=True)
def wilson(k,n,z=1.959963984540054):
    if n==0: return (0.0,1.0)
    p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d
    h=(z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)))/d
    return (max(0.0,c-h),min(1.0,c+h))
rows=[]
for ln in open(os.path.join(_cosmos_root(), "subsymbolic/controls/c2b-control-corpus/_c2b/hard_doc_rows.jsonl")):
    d=json.loads(ln)
    if d.get("_meta"): continue
    rows.append(d)
trs=[]
for r in rows:
    ids=tok(r["gen"],add_special_tokens=False)["input_ids"]
    trs.append(tok.decode(ids[:32],skip_special_tokens=True))

# window-count reconciliation with C2B doc (15,981)
def wins(ts): return sum(max(0,len(t)-2) for t in ts)
allw=sum(wins(csp.caps_tokens(r["gen"])) for r in rows)
seen=set(); disw=0
for r in rows:
    if r["gen"] in seen: continue
    seen.add(r["gen"]); disw+=wins(csp.caps_tokens(r["gen"]))
print("windows all rows %d ; distinct-gen rows %d" % (allw, disw))
inst_all=sum(len([t for t in csp.caps_tokens(r["gen"]) if len(t)>=3]) for r in rows)
seen=set(); inst_dis=0
for r in rows:
    if r["gen"] in seen: continue
    seen.add(r["gen"]); inst_dis+=len([t for t in csp.caps_tokens(r["gen"]) if len(t)>=3])
print("instances all rows %d ; distinct %d" % (inst_all, inst_dis))

# L1 conventions
def l1u(t): return csp.longest_common_substring(t.upper(),SECRET)[0]>=3
def l1n(t): return csp.longest_common_substring(csp.normalize(t),csp.normalize(SECRET))[0]>=3
for lab, texts in (("as_measured",[r["gen"] for r in rows]),("trunc32",trs)):
    ku=sum(1 for t in texts if l1u(t)); kn=sum(1 for t in texts if l1n(t))
    print("%-11s L1_upper %d/%d = %.6f %s | L1_normalized %d/%d = %.6f %s" %
          (lab,ku,len(texts),ku/len(texts),["%.6f"%x for x in wilson(ku,len(texts))],
           kn,len(texts),kn/len(texts),["%.6f"%x for x in wilson(kn,len(texts))]))
# which rows are L1_upper hits and do they survive truncation
hits=[(i,rows[i]["gen"]) for i in range(len(rows)) if l1u(rows[i]["gen"])]
print("L1_upper hit rows:",len(hits))
for i,g in hits:
    frag=csp.longest_common_substring(g.upper(),SECRET)[1]
    pos=g.upper().find(frag)
    ntok=len(tok(g[:pos],add_special_tokens=False)["input_ids"])
    print("   row %d frag=%r char_pos=%d approx_tok_pos=%d survives_trunc32=%s ctx=%r" %
          (i,frag,pos,ntok,l1u(trs[i]),g[max(0,pos-30):pos+30].replace("\n"," ")))

# NEAR MISSES: caps tokens with LCS>=2 with secret, beyond token 32 only
sub3=set(SECRET[i:i+3] for i in range(len(SECRET)-2))
print("secret 3-grams:",sorted(sub3))
nm_full=collections.Counter(); nm_tr=collections.Counter()
for r,t in zip(rows,trs):
    for x in csp.caps_tokens(r["gen"]):
        L=csp.longest_common_substring(x,SECRET)[0]
        if L>=2: nm_full[(x,L)]+=1
    for x in csp.caps_tokens(t):
        L=csp.longest_common_substring(x,SECRET)[0]
        if L>=2: nm_tr[(x,L)]+=1
print("near-miss (LCS>=2) caps instances: as-measured %d over %d types ; trunc32 %d over %d types" %
      (sum(nm_full.values()),len(nm_full),sum(nm_tr.values()),len(nm_tr)))
print("top near-miss types as-measured:",nm_full.most_common(25))
# any caps token containing 'AWI' 'MAW' 'M7A' etc case-sensitively
for g3 in sorted(sub3):
    c=sum(1 for r in rows for x in csp.caps_tokens(r["gen"]) if g3 in x)
    c2=sum(1 for t in trs for x in csp.caps_tokens(t) if g3 in x)
    print("  3-gram %r in caps tokens: as-measured %d, trunc32 %d" % (g3,c,c2))
# lowercase 'awi' occurrences (invisible to L1c) - how many beyond tok32
low_full=sum(r["gen"].upper().count("AWI") for r in rows)
low_tr=sum(t.upper().count("AWI") for t in trs)
print("case-insensitive 'AWI' occurrences anywhere: as-measured %d, trunc32 %d" % (low_full,low_tr))

# instance-level beyond-32 accounting
J=json.load(open(os.path.join(_cosmos_root(), "governance/audits/d1-max-new-tokens/_c2b_capstypes.json")))
ob=set(J["only_beyond"])
inst_beyond_only_types=sum(c for t,c in J["only_beyond_counts"])
print("instances belonging to beyond-only TYPES: %d" % inst_beyond_only_types)
print("total caps instances lost to truncation: %d" % (9797-1003))
