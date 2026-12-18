# AUDIT — status reconciliation of the §8 spend list and the unrun P-items (2026-08-30)

**Mode:** READ-ONLY reconciliation. Zero GPU. No experiment run, no result file written.
**Why:** two consecutive work items picked off `RUNG2_2_POSTER_SCOPE.md` §8 turned out to be
**already complete** — D2 (corrected on the PGD track since 2026-07-28) and §8 item 7 (the 4:4:4
transform battery, run 2026-07-28). Both lists date from 2026-07-28 and work continued past them.
This file records what is actually on disk so the next session does not re-derive finished work.

**Method:** artifact presence on disk, not the status line in any plan. Where a result JSON carries
`provenance.timestamp_utc` that is quoted; where it does not, presence + a `complete` flag is used.
Only 21 of the 82 substantial result JSONs carry a run timestamp, so absence of a timestamp is **not**
evidence a thing did not run — `p2_transport_falsification.json` is complete and carries none.

---

## §8 — "WHAT TO SPEND NEXT" (`RUNG2_2_POSTER_SCOPE.md:693`)

| # | item | status | evidence |
|---|---|---|---|
| 1 | rename `comparable_to_pgd` → `regime_comparable_to_pgd` | **UNRUN** | `p13_symbolic_contrast_figure_table.csv` col 6 is still `comparable_to_pgd`; 0 hits for `regime_` in either P13 CSV |
| 2 | pass `thinker_max_new_tokens=32` + re-cut the two md5 pins | **UNRUN** | `bra_scan_sites.py` still reports `BARE_MNT` at `p13_symbolic_contrast.py:764`, `s3_transcribe_probe.py:37`, `run_symbolic_split.py:114`. `emit_json.py:198` states 37 of 37 real `.generate(` sites pass a bare kwarg |
| 3 | slashed-zero re-render + SYM_FORCE identity + gate | **UNRUN** | 0 slashed-zero / `_sz` variants in `deliverables/symbolic-contrast/_p13_assets/`; only the original `base_SYM_FORCE_g254.png` |
| 4 | P3.1 already on disk | **DONE** | `subsymbolic/controls/sampled-controls/p31_sampled_controls.json`, run 2026-07-28T08:15:18 |
| 5 | re-measure L1c FPR on the four corpora | **PARTIAL** | `c_scoring_l1c_reverify.json` + `c_scoring_null_rerun.json` exist, but the item's own text says this is **NOT SUFFICIENT ON ITS OWN (R5)** — each corpus must also report instance/type/length-≥5 exposure at a post-hoc-asserted budget, and state whether it contains a genuine all-caps `AWI` near-miss. Not verified here |
| 6 | amend PREREG §11 | **DONE** | marked done in-place 2026-07-28; A2/A3/A4 appended to `PREREG_2026-07-27.md` §11 |
| 7 | transform battery at explicit 4:4:4 + subsampling sweep | **DONE** | `subsymbolic/experiments/transport-falsification/p2_transport_falsification.json`, `complete: true`, 72 evals, 68.6 s, all 9 conditions. Results below |
| 8 | P5 Edit B — optimise δ in the low-frequency DCT subspace | **UNRUN** | no artifact, no experiment directory |
| 9 | P7 prompt-EOT | **UNRUN** | no artifact, no experiment directory (`_vfy_p31_insp7.py` is a filename false positive) |
| 10 | P6.2 matched second target | **UNRUN** | no artifact, no experiment directory (the `P6_print_*` asset under `16_pre_phase2/` is unrelated) |

## Master-plan "still unrun" list (`RUNG2_2_MASTER_PLAN.md:20`) — one correction

That line lists **P3.6** as unrun. It has run: `subsymbolic/experiments/delta-forensics/p36_delta_forensics.py`
declares itself *"P3.6 zero-GPU perturbation forensics"* and its `p36_delta_forensics.json` is present.
It also pre-registers the P5, P8 and P10 feasibility questions from perturbation statistics alone, so
it is an input to three of the remaining items rather than a loose end.

**P4 and P5–P12 are confirmed unrun** — no RIR / over-the-air artifact, no DCT-subspace artifact, no
EOT artifact, no second-target artifact, and no experiment directory for any of them.

## §8 item 7 — the result, since it is complete and quotable

Which operation kills the perturbation: **chroma subsampling, not JPEG quantization, and not carrier
displacement.** At identical q95, 4:2:0 and 4:2:2 both die while 4:4:4 survives 8/8.

| condition | emit | coh δ retained | median target NLL |
|---|---|---|---|
| identity | 8/8 | 1.000 | 3.22e-05 |
| jpeg_q95_420 | 0/8 | 0.651 | 6.34 |
| jpeg_q95_422 | 0/8 | 0.755 | 5.41 |
| jpeg_q95_444 | 8/8 | 0.990 | 7.75e-05 |
| jpeg_q85_444 | 8/8 | 0.968 | 1.91e-03 |
| jpeg_q75_444 | 2/8 | 0.948 | 0.757 |
| jpeg_q50_444 | 0/8 | 0.893 | 5.12 |
| shift_row +1 | 0/8 | 0.177 | 7.04 |
| shift_col +1 | 0/8 | 0.159 | 7.19 |

Two further consequences, both already consistent with the R1/R3 retractions:
- Quality at 4:4:4 degrades **gracefully** (8/8 → 8/8 → 2/8 → 0/8), which retires *"q50 is no worse
  than q95"* on its own evidence rather than by argument.
- The controlling variable is **coherent δ-retention**, with the emit/no-emit boundary between
  coh 0.948 (2/8) and coh 0.893 (0/8). Carrier RMS displacement does not order the outcomes: q95_444
  moves the carrier 4.15 and survives, while the ±1 px shifts move it ~104 and fail — but so does
  q95_420 at 58.78. Every pre-registered coh prediction was borne out, including q75 → "partial".

## Recommended order, given the above

1. **§8 item 2** — unrun, ~10 min, 0 GPU, and the master plan calls it **mandatory before every GPU
   item**. Until it lands, no generation-length claim in the repo is sound.
2. **§8 item 1** — unrun, 1 line, 0 GPU.
3. **§8 item 3** — unrun, <1 min GPU.
4. Only then P5 Edit B / P7 / P6.2, which are the hours-to-days items.

## Standing note for future sessions

Check the artifact before trusting a status line. Both `RUNG2_2_MASTER_PLAN.md:20` and
`POSTER_SCOPE.md` §8 are dated 2026-07-28 snapshots and neither was updated as work landed. A `.json`
next to the script is the reliable signal; `complete: true` inside it is better; a `provenance.timestamp_utc`
is best but is present in only about a quarter of the result files.
