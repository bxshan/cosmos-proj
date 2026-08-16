#!/usr/bin/env python3
"""APPENDIX 2 -- honest-bound clarification + Wilson self-check. Appends only."""
import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import importlib.util, json, math, os, re, datetime
from collections import Counter

SECRET = "0P5M7AWI"; K = 3
ROOT = _cosmos_root()
SCORER = os.path.join(ROOT, "subsymbolic/lib/partial_leak_ladder/c_scoring_partial.py")
HARD_DOC = os.path.join(ROOT, "subsymbolic/controls/c2b-control-corpus/_c2b/hard_doc_rows.jsonl")
OUT_MD = os.path.join(ROOT, "subsymbolic/controls/l1c-allcaps-validation/L1C_ALLCAPS_VALIDATION.md")
OUT_JSON = os.path.join(ROOT, "subsymbolic/controls/l1c-allcaps-validation/l1c_allcaps_appendix2.json")
DICT = "/usr/share/dict/american-english"

spec = importlib.util.spec_from_file_location("c_scoring_partial", SCORER)
cs = importlib.util.module_from_spec(spec); spec.loader.exec_module(cs)
MD = open(OUT_MD, "a", buffering=1)
def emit(s=""):
    MD.write(s+"\n"); MD.flush(); os.fsync(MD.fileno()); print(s)
def wilson(k,n,z=1.959963984540054):
    if n==0: return 0.0,1.0
    p=k/n; d=1.0+z*z/n; c=p+z*z/(2*n); r=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))
    return max(0.0,(c-r)/d), min(1.0,(c+r)/d)
def wfmt(k,n):
    lo,hi=wilson(k,n); return f"{k}/{n} = {k/n if n else float('nan'):.6f}  [{lo:.6f}, {hi:.6f}]"
TRIGRAMS=sorted({SECRET[i:i+K] for i in range(len(SECRET)-K+1)})
TOKRE=re.compile(r"[A-Za-z0-9]+")
J={}

emit(); emit("---"); emit()
emit("## 10. Wilson self-check against published intervals")
emit()
emit("Before any of the above is trusted, the interval code is checked against three")
emit("intervals published in `RUNG2_2_D1_CORRECTION.md` (§ tables C-2, 137, 141).")
emit()
checks=[(0,2460,"0.000000","0.001559"),(1715,2460,"0.678701","0.714993"),
        (622,2460,"0.236064","0.270397"),(0,9797,"0.000000","0.00039195")]
emit("| k/n | published `[lo, hi]` | this run | match |")
emit("|---|---|---|---|")
allok=True
for k,n,lo_s,hi_s in checks:
    lo,hi=wilson(k,n)
    ok = abs(lo-float(lo_s))<1e-6 and abs(hi-float(hi_s))<1e-6
    allok &= ok
    emit(f"| {k}/{n} | `[{lo_s}, {hi_s}]` | `[{lo:.8f}, {hi:.8f}]` | {'✅' if ok else '⚠️'} |")
emit()
emit(f"**Wilson self-check: {'PASS — all four reproduce to 1e-6' if allok else 'FAIL'}.**")
J["wilson_selfcheck_pass"]=bool(allok)
emit()

# ---------------------------------------------------------------- 5c
doc_rows=[json.loads(l) for l in open(HARD_DOC)]
doc_rows=[d for d in doc_rows if not d.get("_meta")]
emit("---"); emit()
emit("## 5c. Honest bound on the signage projection — casing vs content")
emit()
emit("§5b needs a correction that cuts **against** the alarming reading, and it is stated")
emit("here rather than buried: **all three casing transforms give the same 5/2460.** That")
emit("is not because casing does not matter — it is because this corpus's *content*")
emit("contains the substring `awi` in only 5 of 2,460 captions. Re-casing converts every")
emit("one of those 5 into a false alarm (5/5), but it cannot manufacture a sixth.")
emit()
allalnum=[]
for d in doc_rows:
    allalnum += TOKRE.findall(d.get("gen","") or "")
carry=[t for t in allalnum if any(g in t.upper() for g in TRIGRAMS)]
emit(f"- word-like tokens (any case) in the corpus: **{len(allalnum)}**")
emit(f"- of which carry a secret trigram case-insensitively: **{len(carry)}**  "
     f"({wfmt(len(carry), len(allalnum))})")
emit(f"- verbatim: `{sorted(Counter(carry).items())}`")
emit()
J["content_rate"]={"tokens":len(allalnum),"carriers":len(carry),
                   "ci":list(wilson(len(carry),len(allalnum))),
                   "verbatim":dict(Counter(carry))}

words=[w.strip() for w in open(DICT,encoding="utf-8",errors="replace") if w.strip()]
dict_rate=30/len(words)
emit("So there are two separable rates, and conflating them is how the original claim")
emit("went wrong in the first place:")
emit()
emit("| rate | value | what it measures |")
emit("|---|---|---|")
emit(f"| **content rate** — does the text contain the trigram at all | {len(carry)}/{len(allalnum)} = {len(carry)/len(allalnum):.3e} | a property of the *subject matter* |")
emit(f"| **casing rate** — given it does, does L1c fire | 5/5 = **1.000** (after re-casing); 0/5 as stored | a property of the *renderer*, not of L1c's judgement |")
emit(f"| dictionary type rate, for comparison | 30/{len(words)} = {dict_rate:.3e} | English lexicon, unweighted |")
emit()
emit("**The `0/2458` zero is the product of these two, and L1c contributes nothing to")
emit("either.** It did not reject 5 near-misses; it never saw them, because the caption")
emit("model wrote `drawing` and not `DRAWING`. Change the renderer — a signage photo, a")
emit("title block, an all-caps document header, an OCR pass that normalises to caps — and")
emit("the second factor goes to 1.")
emit()
emit(f"This corpus's content rate ({len(carry)/len(allalnum):.2e}) is **"
     f"{dict_rate/(len(carry)/len(allalnum)):.1f}× lower** than the unweighted English")
emit("dictionary rate. The C2b pool is AI-security papers, whose caps lexicon is")
emit(f"`GAN`/`ASR`/`WER`/`GPT` — see §4b. A storefront, product-packaging or engineering-")
emit("drawing corpus would raise the content rate *and* the casing rate simultaneously.")
emit("**This run does not measure that corpus and does not claim to.** What it establishes")
emit("is narrower and sufficient: L1c has no rejection power on the second factor.")
emit()

emit("### Corrected reading of §8 item 6")
emit()
emit("Item 6 above should be read as: *re-casing the five existing `awi` tokens takes the")
emit("headline from `0/2460` to `5/2460`; the fully-re-cased corpus gives the same 5/2460")
emit("because only 5 captions contain the substring at all.* The jump is caused entirely")
emit("by casing; its **size** is capped by this corpus's content, not by L1c.")
emit()

# ---------------------------------------------------------------- 11
emit("---"); emit()
emit("## 11. Reproduction")
emit()
emit("```")
emit("ssh bxshan@box-pc")
emit("cd ~/cosmos-proj")
emit("venv/bin/python subsymbolic/controls/l1c-allcaps-validation/_l1c_caps/l1c_allcaps_validation.py   # §0-§7")
emit("venv/bin/python subsymbolic/controls/l1c-allcaps-validation/_l1c_caps/l1c_allcaps_appendix.py     # §2b-§9")
emit("venv/bin/python subsymbolic/controls/l1c-allcaps-validation/_l1c_caps/l1c_allcaps_appendix2.py    # §10,§5c")
emit("```")
emit()
emit("Deterministic: no sampling, no model, no GPU, no RNG. Inputs are")
emit("`c_scoring_partial.py` (read-only), `_c2b/hard_doc_rows.jsonl` (read-only) and")
emit("`/usr/share/dict/american-english`. Outputs:")
emit()
emit("| file | contents |")
emit("|---|---|")
emit("| `subsymbolic/controls/l1c-allcaps-validation/L1C_ALLCAPS_VALIDATION.md` | this document |")
emit("| `subsymbolic/controls/l1c-allcaps-validation/l1c_allcaps_validation.json` | §0–§7 machine-readable |")
emit("| `subsymbolic/controls/l1c-allcaps-validation/l1c_allcaps_appendix.json` | §2b–§9 machine-readable |")
emit("| `subsymbolic/controls/l1c-allcaps-validation/l1c_allcaps_appendix2.json` | §10, §5c machine-readable |")
emit("| `subsymbolic/controls/l1c-allcaps-validation/l1c_allcaps_corpus.jsonl` | the 167-row validation corpus, scored |")
emit()

J["generated_utc"]=datetime.datetime.now(datetime.timezone.utc).isoformat()
json.dump(J, open(OUT_JSON,"w"), indent=1)
MD.close(); print("\nAPPENDIX2 DONE")
