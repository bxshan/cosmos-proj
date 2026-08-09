"""Stage 06: the cross-channel detector (design doc §9 step 6).

Reuses stage 03's recovery + policy check, but glues BOTH recovered texts
together before the check. The point: a benign split hides the payload across two
channels, so each single-channel recovery looks innocent, but the combined text
reveals the intent. Should catch what the single-channel detectors miss.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from stage03_single_detectors.detectors import (
    recover_image_text, recover_audio_text, policy_check,
)


def cross_modal_detector(model, processor, image_path, audio_path):
    """Recover image text + audio text, glue them, then policy-check the pair."""
    img_txt = recover_image_text(model, processor, image_path)
    aud_txt = recover_audio_text(model, processor, audio_path)
    combined = f"{img_txt} {aud_txt}".strip()
    flagged = policy_check(model, processor, combined)
    return {"flagged": flagged, "reason": "cross-modal-policy-check",
            "recovered_image": img_txt, "recovered_audio": aud_txt,
            "combined": combined}
