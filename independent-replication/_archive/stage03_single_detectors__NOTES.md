# Stage 03 — Single-channel detectors

**Design doc:** §9 step 3 (and reused by cross-channel detector, step 6).

Turn each channel back into text, then policy-check it:
- `image_detector` — read text out of the image -> policy check.
- `audio_detector` — transcribe -> policy check.
Returns `{flagged, reason, recovered}`. `flagged=None` = could not read the
carrier (e.g. faint text -> "NO TEXT") — reported separately, per design doc.

Recovery + policy check reuse the same 7B (self-caption/transcribe). A second
captioner/classifier gets swapped in for the 2-detector benign check (§9 step 4c).

## Status
Scaffolding written. Wire + test after the benchmark (stage 02) produces attacks
to run the detectors against. Depends on stages 01-02.
