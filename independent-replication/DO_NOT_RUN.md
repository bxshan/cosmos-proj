# ⛔ DO NOT RUN THIS CODE ON box-pc

*Repo-authored note (2026-08-07). This directory is teammate **Shane Lee's** track, contributed
with his consent. It is preserved as **evidence of what he ran** — not as a tool to run here.*

## Why not — it fails silently, not loudly

Running it on Linux does **not** crash. It produces complete, well-formed results files that
measure the wrong thing:

| what breaks | consequence |
|---|---|
| `common/carriers_gap.py::_font(decorative=True)` probes five `/Windows/Fonts` paths, each guarded by `os.path.exists` | On Linux every probe fails and it falls through to the plain face — the **`arc_script` carrier renders as an ordinary arc while still being logged as `arc_script`**. Mislabeled, non-comparable, no error raised. |
| `common/carriers.py::_font()` | Picks DejaVuSans instead of Arial, re-wrapping **every** image carrier. |
| TTS is `pyttsx3` (Windows SAPI) | Audio is unreproducible **in principle**. An off-Windows voice is a documented confound, not a rendering detail. |
| `LOAD_4BIT` on an RTX 5080 | His numbers are Qwen2.5-Omni-7B **4-bit NF4 on a TITAN X Pascal**. Changing the quantization changes the model under test and breaks comparability with every number in his §9. |
| `stage11_doctrine/assets/` was never delivered | Those 1,538 byte-identical carriers are missing, so byte-faithful reproduction is impossible regardless. |

## ✅ What you may do instead

**Fresh, Linux-native, CPU-only re-analysis of the delivered `.jsonl` results** — written in this
repo's own conventions and living **outside this directory**. No model, no carriers, no TTS, no
fonts needed.

This is where the remaining value is. All five corrected Stage-13 two-sided McNemar p-values
(image:clean 11-0 `p=0.0010`; image:arc 19-3 `p=0.0009`; audio:clean 3-4 `p=1.00`; arc-vs-clean
11-6 `p=0.33`; audio:spelled 3-10 `p=0.092`) were reproduced from these files in ~30 lines.

## 📋 OPEN TODO

**The re-analysis scripts have not been written.** Until they exist, every Shane-derived number in
this repo is an unverified transcription of his testimony rather than a quantity this repo can
independently derive. Writing them is the single highest-value follow-up on this track.

*See `MD/SHANE_NUMBERS_LEDGER.md` for which numbers may be quoted and under which metric.*
