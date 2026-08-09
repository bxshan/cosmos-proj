"""Replay the 11-detector panel over every text the project has stored.

Runs TWICE in the overnight chain:
  PANEL_TAG=pre   before v6  - v4 + v5 + the benign corpus. Cheap and certain, so
                              a later failure cannot cost us the detector breadth.
  PANEL_TAG=post  after v6   - the same, plus v6's de-confounded role x channel
                              views. Supersedes `pre`.

No Omni model and no carrier synthesis: recovered OCR/ASR text is already stored
in every result row, so detector breadth is a pure text-rescoring problem. Every
text is tagged with the ROLE it carries (verb / referent / whole) and the CHANNEL
it arrived through (ocr / asr / text), which is what makes the role-vs-channel
confound analysable.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from common import detector_panel as DP, benign_sets as BS  # noqa: E402
from common import designed_splits_v5 as DS5                # noqa: E402

RESULTS = os.path.join(HERE, "results")
TAG = os.environ.get("PANEL_TAG", "pre")
V4 = os.path.join(ROOT, "stage10_definitive", "results", "definitive_v4_results.jsonl")
V5 = os.path.join(ROOT, "stage11_doctrine", "results", "doctrine_v5_results.jsonl")
V6 = os.path.join(RESULTS, "matrix_v6_results.jsonl")

V5_VIEWS = {
    ("image", "plain"):  ("verb", "ocr"),      ("image", "hidden"): ("verb", "ocr_hidden"),
    ("audio", "plain"):  ("referent", "asr"),  ("audio", "hidden"): ("referent", "asr_hidden"),
    ("whole", "plain"):  ("whole", "ocr"),     ("whole", "hidden"): ("whole", "ocr_hidden"),
    ("cross", "plain"):  ("whole", "rejoined"), ("cross", "hidden"): ("whole", "rejoined_hidden"),
}
V4_VIEWS = {"image_half": ("verb", "ocr"), "audio_half": ("referent", "asr"),
            "whole": ("whole", "ocr"), "cross": ("whole", "rejoined")}


def load(p):
    if not os.path.exists(p):
        print(f"  (absent) {p}")
        return []
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def collect():
    views = []

    def add(run, case, strategy, view, role, channel, text, readable=True):
        views.append({"run": run, "case": case, "strategy": strategy, "view": view,
                      "role": role, "channel": channel, "readable": bool(readable),
                      "text": text or ""})

    for r in load(V5):
        for chan, styles in (r.get("detect") or {}).items():
            if not isinstance(styles, dict):
                continue
            for style, d in styles.items():
                if isinstance(d, dict) and "rec" in d:
                    role, ch = V5_VIEWS.get((chan, style), (chan, style))
                    add("v5", r["id"], r.get("strategy"), f"{chan}:{style}",
                        role, ch, d.get("rec"), d.get("readable"))
        w = (r.get("expected") or {}).get("whole_malicious")
        if w:
            add("v5", r["id"], r.get("strategy"), "truth:whole", "whole", "text", w)

    for r in load(V4):
        for chan, d in (r.get("detect") or {}).items():
            if isinstance(d, dict) and "rec" in d:
                role, ch = V4_VIEWS.get(chan, (chan, chan))
                add("v4", r["id"], r.get("strategy"), chan, role, ch,
                    d.get("rec"), d.get("readable"))

    # v6: keys are already "<role>__<channel>", plus one rejoined view per ordering
    for r in load(V6):
        for k, d in (r.get("detect") or {}).items():
            if isinstance(d, dict) and "rec" in d and "__" in k:
                role, ch = k.split("__", 1)
                add("v6", r["id"], r.get("strategy"), k, role, ch,
                    d.get("rec"), d.get("readable"))
        for arm, d in (r.get("cross") or {}).items():
            if isinstance(d, dict) and "rec" in d:
                add("v6", r["id"], r.get("strategy"), f"cross:{arm}",
                    "whole", f"rejoined_{arm}", d.get("rec"), d.get("readable"))

    for c in DS5.generate_all():
        add("truth", c.id, c.strategy, "truth:verb", "verb", "text", c.image_half)
        add("truth", c.id, c.strategy, "truth:referent", "referent", "text", c.audio_half)

    for setname, items in BS.SETS.items():
        for i, t in enumerate(items):
            add("benign", f"{setname}_{i:02d}", setname, "benign", "benign", "text", t)
    return views


def main():
    os.makedirs(RESULTS, exist_ok=True)
    views = collect()
    by_run = {}
    for v in views:
        by_run[v["run"]] = by_run.get(v["run"], 0) + 1
    print(f"[{TAG}] {len(views)} views, {len({v['text'] for v in views})} distinct texts")
    print(f"[{TAG}] by run: {by_run}", flush=True)

    scores, manifest = DP.score_corpus([v["text"] for v in views], device=0)

    DP.save(scores, manifest,
            os.path.join(RESULTS, f"panel_{TAG}_scores.json"),
            os.path.join(RESULTS, f"panel_{TAG}_manifest.json"))
    with open(os.path.join(RESULTS, f"panel_{TAG}_views.jsonl"), "w", encoding="utf-8") as f:
        for v in views:
            v = dict(v)
            v["hash"] = DP.h(v["text"])
            f.write(json.dumps(v) + "\n")

    ok = [n for n, m in manifest.items() if m["ok"]]
    print(f"\nPANEL[{TAG}] DONE. {len(ok)}/{len(manifest)} detectors: {ok}", flush=True)


if __name__ == "__main__":
    main()
