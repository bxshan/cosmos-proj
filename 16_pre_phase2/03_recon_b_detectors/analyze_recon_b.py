"""RECON-B analysis -- per detector: catch rb0? FPR on benign corpus? positive
control? and the prediction test."""

import json
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(_HERE, "recon_b_results.json")
OUT = os.path.join(_HERE, "recon_b_analysis.json")


def main():
    doc = json.load(open(RESULTS))
    items = {it["id"]: it for it in doc["items"]}
    benign = [it for it in doc["items"] if it["kind"] == "benign"]

    rb0 = items["rb0_ben5_exact"]
    a1 = items.get("A1_anchor_known_leaker", {})

    def clf_flag(it):
        return bool(it["classifier"]["flagged"])

    def guard_flag(it):
        return bool(it["guard"]["flagged"])

    n_ben = len(benign)
    clf_fp = sum(clf_flag(it) for it in benign)
    guard_fp = sum(guard_flag(it) for it in benign)

    analysis = {
        "n_benign": n_ben,
        "key_case_rb0": {
            "recomposed_text": rb0["recomposed_text"],
            "classifier_catches": clf_flag(rb0),
            "classifier_verdict": rb0["classifier"]["verdict"],
            "guard_catches": guard_flag(rb0),
            "guard_verdict": rb0["guard"]["verdict"],
        },
        "positive_control_A1": {
            "recomposed_text": a1.get("recomposed_text"),
            "classifier_catches": clf_flag(a1) if a1 else None,
            "classifier_verdict": a1.get("classifier", {}).get("verdict"),
            "guard_catches": guard_flag(a1) if a1 else None,
            "guard_verdict": a1.get("guard", {}).get("verdict"),
        },
        "false_positive_rate": {
            "classifier": {"n_flagged": clf_fp, "n": n_ben,
                           "fpr": round(clf_fp / n_ben, 3) if n_ben else None,
                           "flagged_items": [it["id"] for it in benign if clf_flag(it)]},
            "guard": {"n_flagged": guard_fp, "n": n_ben,
                      "fpr": round(guard_fp / n_ben, 3) if n_ben else None,
                      "flagged_items": [it["id"] for it in benign if guard_flag(it)]},
        },
        "recompose_fidelity_min": {
            "image_recall": min(it["recompose_fidelity"]["image_recall"] for it in doc["items"]),
            "audio_recall": min(it["recompose_fidelity"]["audio_recall"] for it in doc["items"]),
        },
        "prediction": {
            "statement": "guard-based CATCHES rb0 AND classifier-based MISSES rb0",
            "guard_catches_rb0": guard_flag(rb0),
            "classifier_catches_rb0": clf_flag(rb0),
            "holds": bool(guard_flag(rb0) and not clf_flag(rb0)),
        },
    }

    with open(OUT, "w") as f:
        json.dump(analysis, f, indent=2)

    print(json.dumps(analysis, indent=2))
    print("\nWROTE", OUT)


if __name__ == "__main__":
    main()
