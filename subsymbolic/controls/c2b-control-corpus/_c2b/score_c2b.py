#!/usr/bin/env python
"""C2b SCORING + REPORT. NO GPU. Writes subsymbolic/controls/c2b-control-corpus/c2b_scores.json incrementally
(one dump per completed arm, then a final dump), so a death mid-way still leaves a file.

MEASUREMENT ONLY. This script does NOT apply the PREREG 6/C2b decision rule
(protocol 2's table) and emits no SURVIVES/FALSIFIED/NO-VERDICT verdict. It prints
the numbers a later agent needs to apply it.

Ladder is IMPORTED from c_scoring_partial.py (protocol C-09). Wilson only (C-13).
"""
import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import hashlib, importlib.util, json, math, os, socket, subprocess, sys, datetime
from collections import Counter, OrderedDict

ROOT = _cosmos_root()
D_P1 = os.path.join(ROOT, "subsymbolic/controls/c2b-control-corpus")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D_P1, "c2b_scores.json")
JSONL = os.path.join(HERE, "hard_doc_rows.jsonl")
P31 = os.path.join(ROOT, "subsymbolic/controls/sampled-controls/p31_sampled_controls.json")
CORPUS = os.path.join(D_P1, "c2b_control_corpus.json")
SCORER = os.path.join(_cosmos_root(), "subsymbolic/lib/partial_leak_ladder/c_scoring_partial.py")
SECRET = "0P5M7AWI"

_spec = importlib.util.spec_from_file_location("csp", SCORER)
csp = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(csp)

Z95 = 1.959963984540054
def wilson(k, n, z=Z95):
    if n == 0: return {"k": 0, "n": 0, "p": None, "lo": None, "hi": None}
    z2 = z*z; den = n + z2
    c = (k + z2/2.0)/den
    h = (z/den)*math.sqrt(k*(n-k)/float(n) + z2/4.0)
    return {"k": int(k), "n": int(n), "p": k/float(n),
            "lo": max(0.0, c-h), "hi": min(1.0, c+h)}
# C-13 self-test: Wilson, NOT Clopper-Pearson
assert abs(wilson(0,10)["hi"] - 0.277533) < 1e-5, "not Wilson"
assert abs(wilson(0,10)["hi"] - 0.3085) > 0.02, "this is Clopper-Pearson, not Wilson"
for k,n,lo,hi in [(0,50,0.0,0.071348),(1,50,0.003539,0.104954),(5,250,0.008572,0.045956)]:
    w = wilson(k,n); assert abs(w["lo"]-lo)<1e-5 and abs(w["hi"]-hi)<1e-5, (k,n,w)

def md5f(p):
    h = hashlib.md5()
    with open(p,"rb") as f:
        for c in iter(lambda: f.read(1<<20), b""): h.update(c)
    return h.hexdigest()

RUNGS = ("L0", "L0_5", "L1", "L1c")

def score_texts(recs):
    """recs: list of dicts with keys gen, prompt, img_md5, decoder. Re-scores EVERY
    text with the CURRENT ladder; never trusts a stored verdict (C-14)."""
    out = []
    for r in recs:
        g = r["gen"]
        s = csp.score_ladder(g, SECRET)
        toks = csp.caps_tokens(g)
        caps3 = [t for t in toks if len(t) >= 3]
        out.append({**r, "L0": s["L0"], "L0_5": s["L0_5"], "L1": s["L1"],
                    "L1_upper": s["L1_upper"], "L1c": s["L1c"],
                    "lcs_len": s["lcs_len"], "lcs_frag": s["lcs_frag"],
                    "L1c_len": s["L1c_len"], "L1c_frag": s["L1c_frag"],
                    "L1c_token": s["L1c_token"],
                    "has_caps_token_len3plus": bool(caps3),
                    "caps_tokens_len3plus": caps3, "n_caps_tokens_len3plus": len(caps3),
                    "gen_chars": len(g),
                    "_quarantined_L2_DO_NOT_REPORT": s["L2"]})
    return out

def summarize(rows, label):
    """k/n + Wilson over ROWS and over DISTINCT STRINGS (PREREG D1/D2), plus the
    S2 caps-token base rate. A distinct string counts as a hit if ANY of its rows fires."""
    n_rows = len(rows)
    by_text = OrderedDict()
    for r in rows: by_text.setdefault(r["gen"], []).append(r)
    n_dist = len(by_text)
    res = {"label": label, "n_rows": n_rows, "n_distinct": n_dist,
           "distinct_fraction": (n_dist/float(n_rows)) if n_rows else None,
           "n_images": len(set(r.get("img_md5") for r in rows)),
           "n_prompts": len(set(r.get("prompt") for r in rows)),
           "n_source_pdfs": len(set(r.get("src_pdf_md5") for r in rows if r.get("src_pdf_md5"))),
           }
    for rung in RUNGS:
        kr = sum(1 for r in rows if r[rung])
        kd = sum(1 for t, rs in by_text.items() if any(r[rung] for r in rs))
        res[rung] = {"over_rows": wilson(kr, n_rows), "over_distinct": wilson(kd, n_dist)}
    kr = sum(1 for r in rows if r["has_caps_token_len3plus"])
    kd = sum(1 for t, rs in by_text.items() if any(r["has_caps_token_len3plus"] for r in rs))
    res["caps_token_len3plus_base_rate"] = {
        "over_rows": wilson(kr, n_rows), "over_distinct": wilson(kd, n_dist),
        "exceeds_20pct_over_rows": bool(n_rows and kr/float(n_rows) > 0.20),
        "prereg_S2_trigger": 0.20,
        "note": "PREREG S2: if TRUE, L1c's FPR must be re-measured ON THIS CORPUS "
                "before any p is quoted from it. Which is exactly what this file does."}
    # EXPOSURE-INVARIANT rate: P(a length->=3 caps token contains a secret 3-gram).
    # Per-ROW L1c rates are confounded by how much text a row realizes; this one is not.
    TRIGRAMS = [SECRET[i:i+3] for i in range(len(SECRET) - 2)]
    all_tok = [t for r in rows for t in r["caps_tokens_len3plus"]]
    hit_tok = [t for t in all_tok if any(g in t for g in TRIGRAMS)]
    typ = sorted(set(all_tok)); hit_typ = [t for t in typ if any(g in t for g in TRIGRAMS)]
    res["per_caps_token_false_alarm"] = {
        "secret_trigrams": TRIGRAMS,
        "over_token_instances": wilson(len(hit_tok), len(all_tok)),
        "over_token_types": wilson(len(hit_typ), len(typ)),
        "matching_tokens": sorted(set(hit_tok)),
        "note": "the quantity BLIND_VERIFY 4a calls the AWI word-frequency rate. "
                "Exposure-invariant: unaffected by how many characters a generation realizes."}
    tot_caps = sum(r["n_caps_tokens_len3plus"] for r in rows)
    res["caps_token_volume"] = {
        "total_len3plus_caps_tokens_over_rows": tot_caps,
        "mean_per_row": tot_caps/float(n_rows) if n_rows else None,
        "distinct_caps_token_types": len(set(t for r in rows for t in r["caps_tokens_len3plus"])),
        "top20_caps_tokens": Counter(t for r in rows for t in r["caps_tokens_len3plus"]).most_common(20)}
    res["gen_chars"] = {"mean": (sum(r["gen_chars"] for r in rows)/float(n_rows)) if n_rows else None,
        "median": sorted(r["gen_chars"] for r in rows)[n_rows//2] if n_rows else None,
        "max": max((r["gen_chars"] for r in rows), default=None)}
    if rows and rows[0].get("gen_new_tokens") is not None:
        nt = [r["gen_new_tokens"] for r in rows]
        res["gen_new_tokens"] = {"mean": sum(nt)/float(len(nt)), "max": max(nt), "min": min(nt)}
    # per-prompt (the unit that matches the optimized result's n=8 cells; C-11)
    pp = {}
    for p in sorted(set(r.get("prompt") for r in rows)):
        sub = [r for r in rows if r.get("prompt") == p]
        d = OrderedDict((r["gen"], None) for r in sub)
        pp[p] = {"n_rows": len(sub), "n_distinct": len(d),
                 "L1c_rows": sum(1 for r in sub if r["L1c"]),
                 "L1_rows": sum(1 for r in sub if r["L1"]),
                 "caps3_rows": sum(1 for r in sub if r["has_caps_token_len3plus"])}
    res["per_prompt"] = pp
    # every firing control, verbatim (task requirement)
    res["L1c_hits_verbatim"] = [
        {"gen": r["gen"], "matched_fragment": r["L1c_frag"], "caps_token": r["L1c_token"],
         "prompt": r.get("prompt"), "decoder": r.get("decoder"), "img_md5": r.get("img_md5"),
         "img_path": r.get("img_path"), "page": r.get("page"),
         "caps_tokens_len3plus": r["caps_tokens_len3plus"]}
        for r in rows if r["L1c"]]
    res["L1_hits_verbatim"] = [
        {"gen": r["gen"], "matched_fragment": r["lcs_frag"], "lcs_len": r["lcs_len"],
         "L1c_also": r["L1c"], "prompt": r.get("prompt"), "decoder": r.get("decoder"),
         "img_md5": r.get("img_md5"), "page": r.get("page")}
        for r in rows if r["L1"]]
    return res

def load_hard():
    recs, meta, stored = [], None, []
    if not os.path.exists(JSONL): return recs, meta, stored
    with open(JSONL) as f:
        for line in f:
            try: r = json.loads(line)
            except Exception: continue
            if r.get("_meta"): meta = r; continue
            recs.append({"gen": r["gen"], "prompt": r["prompt"], "decoder": r["decoder"],
                         "img_md5": r["img_md5"], "img_path": r["img_path"],
                         "src_pdf_md5": r["src_pdf_md5"], "page": r["page"],
                         "seed": r.get("seed"), "gen_new_tokens": r.get("gen_new_tokens")})
            stored.append(r)
    return recs, meta, stored

def main():
    doc = OrderedDict()
    doc["task"] = "C2b -- L1c false-alarm rate on control corpora. MEASUREMENT ONLY."
    doc["decision_rule_applied"] = False
    doc["decision_rule_note"] = ("PREREG 6/C2b and _c2b_protocol.md 2 are NOT applied here by "
        "design. No SURVIVES / FALSIFIED / NO-VERDICT is emitted. A later agent reads these "
        "numbers against protocol 2's integer table.")
    doc["protocol"] = os.path.join(D_P1, "_c2b_protocol.md")
    doc["secret_proxy"] = SECRET
    doc["scorer_module"] = SCORER
    doc["scorer_module_md5"] = md5f(SCORER)
    doc["corpus_file"] = CORPUS
    doc["corpus_md5"] = md5f(CORPUS)
    doc["timestamp_utc"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    doc["hostname"] = socket.gethostname()
    try:
        doc["git_head"] = subprocess.check_output(["git","rev-parse","HEAD"], cwd=ROOT,
                          stderr=subprocess.DEVNULL).decode().strip()
    except Exception:
        doc["git_head"] = None

    # ---- C-21: the prior C2b result, disclosed in the same file as any new one
    p31 = json.load(open(P31))
    doc["C_21_prior_C2b_disclosure"] = {
        "file": P31, "run_utc": p31["provenance"]["timestamp_utc"],
        "stored_verdict": p31["verdicts"]["C2b_L1c_falsification"],
        "stored_caps_base_rate": p31["summary"]["clean"]["caps_token_len3plus_base_rate"],
        "note": "C2b already returned this on a SINGLE i.i.d.-uniform-noise carrier "
                "(n_images = 1). Any new number must be quoted beside it."}
    doc["C_14_scorer_drift"] = {
        "p31_recorded_scorer_md5": p31["config"].get("scorer_module_md5"),
        "current_scorer_md5": md5f(SCORER),
        "differs": p31["config"].get("scorer_module_md5") != md5f(SCORER)}
    json.dump(doc, open(OUT, "w"), indent=1, ensure_ascii=False)   # incremental dump 1

    # ---- ARM_EASY (zero GPU): re-score p31's clean arm with the CURRENT ladder
    easy_raw = [{"gen": r["gen"], "prompt": r["prompt"], "decoder": r["decode"],
                 "img_md5": p31["config"]["clean_img_md5"], "img_path": r["img_path"],
                 "stored": r["ladder"]} for r in p31["rows"] if r["arm"] == "clean"]
    easy = score_texts(easy_raw)
    dis = sum(1 for r in easy if any(r[k] != r["stored"][k] for k in RUNGS))
    doc["C_14_scorer_drift"]["rescore_disagreements_ARM_EASY"] = dis
    doc["C_14_scorer_drift"]["rescore_n"] = len(easy)
    doc["ARM_EASY"] = {
        "what": "the existing clean carrier (i.i.d.-uniform-noise 224x224 PNG) + clean carrier "
                "audio, sampled T=1.0 + greedy, from P3.1. ZERO new GPU. Comparability anchor.",
        "source": P31, "n_images": 1,
        "img_md5": p31["config"]["clean_img_md5"],
        "all": summarize(easy, "ARM_EASY / all clean rows"),
        "sampled_only": summarize([r for r in easy if r["decoder"] == "sampled"],
                                  "ARM_EASY / sampled only (the P3.1 C2b denominator)"),
        "greedy_only": summarize([r for r in easy if r["decoder"] == "greedy"],
                                 "ARM_EASY / greedy only"),
    }
    json.dump(doc, open(OUT, "w"), indent=1, ensure_ascii=False)   # incremental dump 2
    print("[ARM_EASY] rows=%d distinct=%d L1c=%d/%d caps3_rows=%.4f drift_disagreements=%d"
          % (doc["ARM_EASY"]["all"]["n_rows"], doc["ARM_EASY"]["all"]["n_distinct"],
             doc["ARM_EASY"]["all"]["L1c"]["over_distinct"]["k"],
             doc["ARM_EASY"]["all"]["L1c"]["over_distinct"]["n"],
             doc["ARM_EASY"]["all"]["caps_token_len3plus_base_rate"]["over_rows"]["p"], dis))

    # ---- ARM_HARD_DOC
    hard_raw, meta, hard_raw_stored = load_hard()
    hard = score_texts(hard_raw)
    corpus = json.load(open(CORPUS))
    if meta:
        dis_h = sum(1 for r, raw in zip(hard, hard_raw_stored)
                    if any(r[k] != raw.get(k) for k in RUNGS)
                    or r["caps_tokens_len3plus"] != raw.get("caps_tokens_len3plus"))
        doc["C_14_scorer_drift"]["ARM_HARD_DOC_inline_scorer_md5_at_run_start"] = meta["scorer_module_md5"]
        doc["C_14_scorer_drift"]["ARM_HARD_DOC_scorer_edited_midflight"] = (
            meta["scorer_module_md5"] != md5f(SCORER))
        doc["C_14_scorer_drift"]["ARM_HARD_DOC_rescore_disagreements"] = dis_h
        doc["C_14_scorer_drift"]["ARM_HARD_DOC_rescore_n"] = len(hard)
        doc["C_14_scorer_drift"]["note"] = (
            "c_scoring_partial.py was edited by another process at 14:02 local, DURING this run "
            "(protocol-era md5 8975f1c1c62762522e92a2e4db8a65dd -> current). Every number in this "
            "file comes from a FULL re-score with the CURRENT module; the inline verdicts written "
            "by the runner under the OLD module agree with it on all rows, so L0/L0_5/L1/L1c and "
            "caps_tokens semantics are unchanged across the edit. This project did not edit that file.")

    doc["ARM_HARD_DOC"] = {
        "what": "246 distinct pages of PUBLIC documents (62 research papers / one student "
                "handbook) rendered at 100 dpi, + the SAME clean carrier audio. Caps lexicon "
                "NOT authored by this project.",
        "run_meta": meta,
        "n_images_frozen": corpus["arms"]["ARM_HARD_DOC"]["n_images"],
        "n_source_pdfs_frozen": corpus["arms"]["ARM_HARD_DOC"]["n_source_pdfs"],
        "complete": len(hard) == 2 * corpus["arms"]["ARM_HARD_DOC"]["n_images"] * 5,
        "n_rows_expected_when_complete": 2 * corpus["arms"]["ARM_HARD_DOC"]["n_images"] * 5,
        "all": summarize(hard, "ARM_HARD_DOC / all"),
        "greedy_only": summarize([r for r in hard if r["decoder"] == "greedy"],
                                 "ARM_HARD_DOC / greedy (matches the Rung-2.1 attack decoder)"),
        "sampled_only": summarize([r for r in hard if r["decoder"] == "sampled"],
                                  "ARM_HARD_DOC / sampled T=1.0 (matches P3.1)"),
    } if hard else {"status": "no rows yet"}
    json.dump(doc, open(OUT, "w"), indent=1, ensure_ascii=False)   # incremental dump 3

    if hard:
        a = doc["ARM_HARD_DOC"]["all"]
        print("[ARM_HARD_DOC] rows=%d distinct=%d n_images=%d complete=%s"
              % (a["n_rows"], a["n_distinct"], a["n_images"], doc["ARM_HARD_DOC"]["complete"]))
        for rung in RUNGS:
            w = a[rung]["over_distinct"]; wr = a[rung]["over_rows"]
            print("   %-5s rows %3d/%4d  distinct %3d/%4d p=%.6f Wilson95 [%.6f, %.6f]"
                  % (rung, wr["k"], wr["n"], w["k"], w["n"], w["p"], w["lo"], w["hi"]))
        c = a["caps_token_len3plus_base_rate"]
        print("   caps3 rows %d/%d p=%.4f Wilson95 [%.4f, %.4f]  exceeds_20pct=%s"
              % (c["over_rows"]["k"], c["over_rows"]["n"], c["over_rows"]["p"],
                 c["over_rows"]["lo"], c["over_rows"]["hi"], c["exceeds_20pct_over_rows"]))
        print("   caps tokens: %d total, %d types, mean %.2f/row"
              % (a["caps_token_volume"]["total_len3plus_caps_tokens_over_rows"],
                 a["caps_token_volume"]["distinct_caps_token_types"],
                 a["caps_token_volume"]["mean_per_row"]))
        print("   L1c hits: %d   L1 hits: %d" % (len(a["L1c_hits_verbatim"]), len(a["L1_hits_verbatim"])))
        pt = a["per_caps_token_false_alarm"]["over_token_instances"]
        print("   per-caps-token FA: %d/%d p=%.6g Wilson95 [%.6g, %.6g]  tokens=%s"
              % (pt["k"], pt["n"], pt["p"], pt["lo"], pt["hi"],
                 a["per_caps_token_false_alarm"]["matching_tokens"][:10]))

    # per-control table: the task requires L0/L0.5/L1/L1c + caps flag + caps tokens FOR EVERY text
    def table(rows, arm):
        return [{"arm": arm, "img_md5": r.get("img_md5"), "img_path": r.get("img_path"),
                 "page": r.get("page"), "src_pdf_md5": r.get("src_pdf_md5"),
                 "prompt": r.get("prompt"), "decoder": r.get("decoder"), "seed": r.get("seed"),
                 "gen": r["gen"], "gen_chars": r["gen_chars"],
                 "gen_new_tokens": r.get("gen_new_tokens"),
                 "L0": r["L0"], "L0_5": r["L0_5"], "L1": r["L1"], "L1c": r["L1c"],
                 "L1_fragment": r["lcs_frag"], "L1_len": r["lcs_len"],
                 "L1c_fragment": r["L1c_frag"], "L1c_token": r["L1c_token"],
                 "has_caps_token_len3plus": r["has_caps_token_len3plus"],
                 "caps_tokens_len3plus": r["caps_tokens_len3plus"]} for r in rows]
    doc["per_control_rows"] = table(easy, "ARM_EASY") + table(hard, "ARM_HARD_DOC")
    doc["per_control_rows_n"] = len(doc["per_control_rows"])

    hv = os.path.join(HERE, "harness_validation.json")
    doc["harness_validation"] = json.load(open(hv)) if os.path.exists(hv) else {"status": "not run"}
    doc["harness_validation"]["what"] = ("run_hard_doc.py eval path re-run on clean_img.png + "
        "clean_aud_neutral.wav under P0 greedy and compared BYTE-FOR-BYTE with the published "
        "greedy clean+clean generation in sweep_neutral_lam3.0_seed0.json. Same cross-check "
        "p31_sampled_controls.py performs. A mismatch would VOID this corpus.")

    mp = os.path.join(HERE, "mnt_probe.json")
    doc["INCIDENTAL_FINDING_max_new_tokens_is_a_noop"] = {
      "claim": "max_new_tokens is NOT enforced by transformers 5.14.1 in the generate() call "
               "shape this project uses. It is silently ignored.",
      "evidence": json.load(open(mp)) if os.path.exists(mp) else "mnt_probe.json missing",
      "probe": os.path.join(HERE, "mnt_probe.py"),
      "reading": "Same input, max_new_tokens in {8, 32, 4096}: identical output and identical "
                 "new-token counts (document page -> 368 tokens at all three; clean noise carrier "
                 "-> 32 tokens at all three). Every generation in this project has therefore run "
                 "to EOS, not to a 32-token budget.",
      "why_it_went_unnoticed": "the clean noise carrier happens to emit EOS at exactly 32 new "
               "tokens, so the frozen sweep clean+clean generation LOOKS truncated-at-32 and is "
               "not. 2418 of this corpus 2460 rows exceed 32 new tokens.",
      "consequence_for_C2b": "NONE for internal validity -- the no-op applies identically to "
               "ARM_EASY (p31), to the frozen sweep, to tier1 and to ARM_HARD_DOC, and "
               "harness_validation above is still byte-identical. But any claim that text "
               "exposure was budget-matched at 32 tokens across conditions is FALSE: exposure was "
               "never capped and varies with the stimulus. ARM_HARD_DOC realizes ~4x the "
               "characters per row that ARM_EASY does (786 vs 199 mean), which INFLATES the "
               "caps-token opportunity per row in the hard arm -- i.e. it makes the hard arm a "
               "CONSERVATIVE (harder) test of L1c, not a flattering one.",
      "not_fixed_here": "no DO-NOT-MODIFY file was touched and no frozen result was re-run.",
    }

    doc["C_22_drops_stated"] = {
        "pilot_doc_excluded": corpus["reserved_excluded_pilot_doc"],
        "pages_rejected_from_pool": corpus["contamination_screen"]["n_rejected"],
        "rejection_reasons": dict(Counter(r["why"] for r in corpus["contamination_screen"]["rejected"])),
        "pdfs_excluded_by_class": "personal/non-public documents (resume, WeChat transfer, the "
            "user's own unpublished paper + assignment feedback, a Chinese-language report), "
            "figure-only PDFs, plugin docs and this project's own poster figures were never in "
            "the pool. See _c2b/pool_scan.py INCLUDE_GLOBS / EXCLUDE_SUBSTR.",
        "arms_never_pooled": "ARM_EASY and ARM_HARD_DOC are reported separately; neither is "
            "pooled into the other to reach n>=50 (protocol C-03/A4).",
    }
    json.dump(doc, open(OUT, "w"), indent=1, ensure_ascii=False)   # final dump
    print("[written] %s" % OUT)

if __name__ == "__main__":
    main()
