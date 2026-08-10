# session-log recon — COMPLETE (2026-07-29)

**Deliverable written:** LOCAL `/Users/box/Desktop/src/cosmos/cosmos-proj/MD/findings/pgd/SESSION_LOG_2026-07-28_29.md`
861 lines, md5 `90542e17e6effb3f8277d1db6da87ed8`. **NOT yet rsynced to box-pc** (pending action).
Zero GPU used. Zero git commands that write. No figure touched. Nothing on box-pc modified except
this directory (`17_pgd/09_context/`).

## Document structure
§0 one-screen timeline · §1 sweep · §2 Tier 1 three-way break · §3 P1 (7 agents) · §4 L1c repair +
blind verify · §5 C2b INCONCLUSIVE · §6 poster GPU session + transport falsification (R1/R2/R3) ·
§7 D1 blast radius · §8 D1 propagation (A2 defects → Amendment A4) · §9 figure audit (2 wrong) ·
§10 overnight (Stage B/L1c/codec/Stage C) · §F failures F1–F6 + 5 standing rules · §R retraction
timeline (32 rows) · §X deliberately-not-done · §S sources.

## Load-bearing timings recovered (all from logs/mtimes, not from prose)
- Sweep 07-27 23:45 → 07-28 03:17 = **3 h 31 m 27 s**, 8/8 rc=0, peak 9.9/16.3 GB.
- RUNG2.2 P2/P3 series 07-28 00:04 → 04:04.
- L1c repair + blind verify 07-28 10:59 → 12:21 (backup artifact at 11:58 proves a near-overwrite).
- C2b: protocol 13:47 → trap 16:01; hard-doc GPU **5394 s**, 2460 gens, 2.19 s/gen, peak 9.95 GB.
- Poster GPU session: **1711 s lock wait** behind C2b, then 15:31:53 → 15:50:01.
  p35 17.0s · p2 380.3s · p3_rest 532.7s · p13 67.9s · falsification 68.6s = **1067.5 s total GPU**.
- D1 blast radius 18:05 → 19:45. D1 propagation 19:43 → 20:31.
- Figure audit 20:51 → 21:27; all five rebuilt+pinned **21:24**; PRINT_READY freeze 21:36.
- Overnight attempt-3 04:21 → 06:28; GPU lock **04:34:05 → 06:18:17**; Stage C 04:54:56 → 06:16:18,
  ~8.1 min/cell.
- Synthesis docs 07-29 13:24 / 13:25 / 14:04.

## Failure ledger (with cause)
F1 network transient, ~313k tokens, 0 output — return-values-only. NOTE: the 313k count and the
   SSL/connection-refused detail are from the operator's account, NOT reproducible from repo
   artifacts; OVERNIGHT §8 records the incident but not the count. Corroborating on-disk trace:
   stale lock `PID=657722 · 2026-07-28T22:10:52 · AGENT=run:gpu-track`, broken next morning.
F2 session cap from **16 concurrent agents**, 360k tokens, 5 min, 0 output, all 16 died.
   ON DISK at STATE_OF_PLAY.md:120. Cause = CONCURRENCY, not context length.
F3 `06_p3/_advstat_l1cnull/r7.py` 3.5+ h single-threaded, zero bytes. Fixed forward by chunked
   atomic writes (L1C_REPAIR.md:124).
F4 `fusion_pgd.py` written 20:00:08, **+58 min** after the 19:02:57 run it was credited with,
   27284→27730 B, __pycache__ 20:00:09 — second Claude session `e348f0f3-…`.
F5 `fig5_pgd_schematic.*` overwritten **2026-07-29 04:29:18**, detected in **29 s** by an unrelated
   agent's read-only ls at 04:29:48, filed 04:31:23. TWO edits (21:56 and 04:29), so it was already
   off pin before the overnight write. `18_poster/` untracked ⇒ pinned bytes UNRECOVERABLE.
F6 fig1/fig2 rewritten under an auditor 20:51–20:53 (3645→5731 B / 6921→7339 B); fig3 orphan
   png/pdf with refreshed 20:49 mtime would have won a `fig*.png` glob. Both caught pre-print.

## Figure audit: which two were GENUINELY wrong
- **fig2** — suptitle asserted the constraint engaged (source says `g_hinge_activity = FAIL`,
  "tested NOTHING"); and "zero gradient contribution" was false (hinge fired 1/500 @ it=159).
  PRINT_READY calls it "the FAIL figure this morning".
- **fig4** — false universal "Every result reported on this poster was run on the corrected front
  end", introduced BY its own fix, contradicted by its own adjacent line and by all of fig3.
  Caught only by the instrumented-matplotlib adversarial re-check (D-1).
fig1/fig3/fig5 were PASS-WITH-CAPTION-FIX. (fig3 also carried a pre-fix-scoping issue, D-2.)

## Concurrency verification performed (before AND after writing)
| file | md5 | state |
| 18_poster/figures/fig5_pgd_schematic.py | effb281744b7778bc7cb5d3e1cfebfda | OFF PIN (39e90c55…) |
| 18_poster/figures/fig1_joint_2x2.py | 17dc1ff4f524fdd4318c984e63ae36fe | matches pin |
| 17_pgd/03_fusion/fusion_pgd_sweep_frozen.py | 43e701af39facf56a1c7de056c2008e1 | unchanged |
| 17_pgd/03_fusion/fusion_pgd.py | 43e701af39facf56a1c7de056c2008e1 | identical to frozen |
Local subject docs unchanged during my pass: PROJECT_EXPLAINER c7ec9051…, STATE_OF_PLAY 53bad42c…,
L1C_INSTRUMENT_DIAGNOSIS 201fdafd….
box-pc HEAD `ef3c8e2` (2026-07-27 14:34:03 -0700), unchanged. `git status --porcelain -uall`
counted **593** at end of my pass (was 571 at 06:18 per OVERNIGHT §7).

## Cross-checks against the three synthesis docs (they were written from synthesis, not re-derived)
Everything I could re-derive from raw logs/mtimes AGREED with them. Specifically confirmed against
primary artifacts: sweep 3h31m27s; 8/8 rc=0; 1067.5 s poster GPU (997.9 s of stages measured in
gpu_session.log vs 998.9 s stated — 1 s rounding); C2b 5394 s / 2460 gens; Stage C 10 cells
04:54:56→06:16:18; fig5 both md5s; GPU lock window; HEAD ef3c8e2; D1 mechanism line numbers
:3806/:3811/:3861/:3889/:3893 and transformers md5 45f3631b….
No contradiction found between the three new docs and the primary artifacts.

## Pending actions this log does not perform
1. rsync MD/ → box-pc (the new SESSION_LOG is local-only).
2. The commit (593 paths). 3. fig5 print ruling. 4. teammate advisory. 5. Panel 12 ruling.
6. `codec_threshold_precommit.md` needs an APPENDED, separately-timestamped amendment (hash-frozen).
