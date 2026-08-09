# Stage 07 — Reporting

**Design doc:** §13.

`make_report.py` reads the stage result JSONs (benchmark + detectors) and writes
`REPORT.md` with Table 1 (ASR by arm) and Table 2 (detector catch rate + false
alarms — the headline). Pure file I/O, no GPU. Run after stages 02 and 06.
