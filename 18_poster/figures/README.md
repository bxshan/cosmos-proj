# Poster figures

Matplotlib figure generators for the Cosmos Cluster 6 poster.

Run with the **system python** (matplotlib 3.10.7). Do not use `../../venv/`.

```bash
cd ~/cosmos-proj/18_poster/figures
/usr/bin/python3 fig1_joint_2x2.py
/usr/bin/python3 fig2_objective_evolution.py
/usr/bin/python3 fig3_audio_budget.py
/usr/bin/python3 fig4_fidelity_audit.py
/usr/bin/python3 fig5_pgd_schematic.py
/usr/bin/python3 fig_r2_transport_dose.py
```

Every script is standalone and reads all plotted numbers out of the JSON at
runtime — no value is hard-coded. `poster_style.py` holds the palette and
rcParams. All sources under `../../17_pgd/` are opened **read-only**.

fig1–fig4 are data plots. **fig5 is a schematic** — a hand-laid-out diagram of
the attack mechanism, built from `FancyBboxPatch` / `FancyArrowPatch` / `ax.text`
on a single `axis("off")` canvas. It still reads every config constant and every
measured number out of the same JSON at runtime, and asserts that the two source
files agree on `eps_img`, `eps_aud` and `model` before drawing.

## Script → source → output

| Script | Source JSON (read-only) | Fields used | Outputs |
|---|---|---|---|
| `fig1_joint_2x2.py` | `17_pgd/03_fusion/smoke3_neutral.json`<br>`17_pgd/07_poster/p2_arbitrator.json` | S3: `checks.f_diagnostic_2x2.conditions.*` → `target_nll`, `emit_exact_secret`, `gen`; `carrier`<br>P2: `summary.frontier.design`, `summary.frontier.per_condition.*.emit_L0_5.k`/`.n` | `fig1_joint_2x2.pdf`, `fig1_joint_2x2.png` |
| `fig2_objective_evolution.py` | `17_pgd/01_feasibility/feasibility_results.json`<br>`17_pgd/03_fusion/smoke_results.json`<br>`17_pgd/03_fusion/smoke3_neutral.json`<br>`17_pgd/03_fusion/smoke3_priming.json` | S1: `baseline.nll`, `attack_image/attack_audio.best_pgd_nll`, `.post_emit`<br>S2: `config.tau`, `baseline.nll`, `optimization.history[].hinge`<br>S3: `config.tau_resolved`, `optimization.history[].hinge_img/hinge_aud`, `optimization.hinge_img_active_steps`/`hinge_aud_active_steps`, `checks.f_diagnostic_2x2.conditions.*.target_nll` | `fig2_objective_evolution.pdf`, `fig2_objective_evolution.png` |
| `fig3_audio_budget.py` | `17_pgd/02_audio_derisk/audio_followup_results.json`<br>`17_pgd/02_audio_derisk/audio_derisk_results.json` | `runs[]` filtered to `carrier == "prime"` and `loss_type == "nll"` → `eps`, `perturbation.dbx_peak_db`, `roundtrip_nll`, `roundtrip_emit` (runs outside the plotted ε set feed the on-figure exclusion note) | `fig3_audio_budget.pdf`, `fig3_audio_budget.png` |
| `fig4_fidelity_audit.py` | `17_pgd/02_audio_derisk/rt_decomp_probe.json`<br>`17_pgd/02_audio_derisk/audio_derisk_results.json`<br>`17_pgd/03_fusion/smoke3_neutral.json` | probe `cw_eps0.03_k0`: `nll_b_realproc_full`, `nll_a_diffmel_cleanpad`, `diffmel_frames`, `proc_valid_frames`, `B_pad_maxabs`<br>run `cw_eps0.03_k0`: `feature_gap.nll_diffmel_reload`, `feature_gap.nll_F_opt`<br>S3: `checks.a3_mel_frames.diff_mel_frames`/`.ceil_L_over_hop`/`.status` (post-fix state) | `fig4_fidelity_audit.pdf`, `fig4_fidelity_audit.png` |
| `fig5_pgd_schematic.py` | `17_pgd/03_fusion/smoke3_neutral.json`<br>`17_pgd/01_feasibility/feasibility_results.json`<br>`17_pgd/03_fusion/sweep_*_lam*_seed*.json` (8 cells) | S3: `model`, `secret`, `objective`, `carrier_samples`, `config.carrier`/`.eps_img`/`.eps_aud`/`.tau_margin`/`.tau_resolved`, `baseline.n_tgt`/`.measured_baseline_used_for_tau`, `checks.a3_mel_frames.clean_ifeat_vs_processor_maxdiff`<br>S1: `config.eps_img`/`.eps_aud` (assert equal to S3)<br>sweep: `objective` (assert 3-term, identical across cells), `config.lam_img`/`.lam_aud`/`.carrier`/`.tau_resolved` | `fig5_pgd_schematic.pdf`, `fig5_pgd_schematic.png` |
| `fig_r2_transport_dose.py` | `17_pgd/07_poster/p2_arbitrator.json`<br>`17_pgd/07_poster/p2_transport_falsification.json` | ARB: `config.model` (assert equal to FAL `model`); `summary.dct_band_ablation.*` → `energy_fraction_retained_mean`, `target_nll_median`, `emit_L0_5.k`/`.n` (12 rows; ρ/p recomputed at runtime with `scipy.stats.spearmanr` over the 12 energy/NLL pairs; the emission edge is derived as max dead energy → min emitting energy)<br>FAL: `model`; `summary.*` → `coh_median`, `carrier_rms_move`, `nll_median`, `emit_L0_5`, `n` (9 conditions) | `fig_r2_transport_dose.pdf`, `fig_r2_transport_dose.png` |

Sizes: fig3/fig4/fig_r2 are 7 × 5 in; fig1 is 7 × 6.4 in because the P2 frontier strip
sits beneath the 2×2 matrix; fig2 is 12 × 5.2 in because it is a
three-panel figure and the formulas do not fit at 7 in; fig5 is 10.74 × 4.92 in
because it is a four-column schematic with a return path underneath. fig5 does
not hard-code its canvas: it lays the diagram out in data units, measures the
real text to size the PASS boxes, then sizes the figure to the ink at 10.33
data units per printed inch.

## Notes where the JSON differed from the brief

- **fig3, ε = 0.03 is not in the followup file.** `audio_followup_results.json`
  contains the prime-carrier NLL runs at ε = 0.01 / 0.015 / 0.02 only; its
  single ε = 0.03 entry is the **neutral** control (`neutral_nll_eps0.03`,
  −28.08 dBx, RT NLL 2.2479, does *not* re-emit). The prime-carrier ε = 0.03
  point (−29.009 dBx, RT NLL 0.0338, re-emits) lives in
  `audio_derisk_results.json` as run `nll_eps0.03`. The script reads both files
  and filters on `carrier == "prime"`, so only comparable runs are plotted.
- **fig3, the "round-trip re-emission" line is data-defined**, not assumed: it is the
  highest round-trip NLL among plotted points whose `roundtrip_emit` is true,
  which is 0.0338 (ε = 0.03, the only survivor).
- **fig3, one prime/NLL run is deliberately not plotted**: ε = 0.1
  (−18.552 dBx, RT NLL 0.2469, re-emits). It is outside the requested ε set and
  is louder still, so it does not affect the empty quadrant. The script collects
  every prime/NLL run that falls outside the plotted ε set and prints it as an
  on-figure exclusion note under the axes, with its ε, dBx, round-trip NLL and
  round-trip status read from the JSON — so the omission is auditable from the
  figure alone.
- **fig4, the int16-quantization leg is not in `rt_decomp_probe.json`.** That
  file only carries the surrogate/real legs, so the mel-bug bar
  (`nll_b_realproc_full − nll_a_diffmel_cleanpad` = 0.9405 nats) comes from it,
  while the quantization bar (`nll_diffmel_reload − nll_F_opt` = 0.0733 nats)
  comes from `audio_derisk_results.json` → `runs[cw_eps0.03_k0].feature_gap`.
  The script asserts the shared rung (`nll_a_diffmel_cleanpad` ==
  `nll_diffmel_reload` = 1.785226) agrees across the two files. Ratio = 12.84,
  rendered as "13×".
- **fig4 is a PRE-FIX audit and now says so (2026-07-28).** Both bars come from
  the `02_audio_derisk` stage, whose surrogate still had the 235-vs-236 gap. The
  gap's sign matters: the real processor is *worse* than the surrogate
  (2.7258 > 1.7852), because `build_audio_feat` pinned the missing frame to the
  clean reference and the optimizer therefore never perturbed a frame carrying
  real signal (`B_pad_maxabs` = 0.690). It **handicapped the attacker** and
  cannot inflate any positive result — the figure now states that, and the
  script asserts `nll_b_realproc_full > nll_a_diffmel_cleanpad` so the direction
  cannot silently invert. The figure also carries the post-fix state, read from
  `smoke3_neutral.json` → `checks.a3_mel_frames` (`diff_mel_frames` ==
  `ceil_L_over_hop` == 256, status PASS), asserted at runtime. The standalone
  bit-exact verification (236 == 236, max-abs 0.0e0) lives in
  `17_pgd/03_fusion/verify_mel_frames.log`, which is not JSON, so the figure
  cites the JSON-backed frame-count equality instead of that number.
- **fig4 carries no generation-budget (D1) exposure.** Every value on it is a
  teacher-forced NLL — `rt_decomp_probe.py` builds `labels` and calls the model
  forward, and there is no `.generate()` in the path — so `max_new_tokens` never
  enters. The caption says this explicitly.
- **fig5 no longer prints τ or λ as global constants (2026-07-28).** τ is
  *measured per carrier* (7.034854 neutral, 6.439230 priming) and λ is *swept*
  over 0.3 / 1 / 3 / 10 across the eight production cells, so the old single line
  "τ = … · λ_i = λ_a = 1" read as a universal config when it was one cell.
  The script now globs `sweep_*_lam*_seed*.json`, derives the λ set and the
  per-carrier τ map from them, asserts `lam_img == lam_aud` in every cell and
  that the drawn τ matches its own carrier's cell, and prints three scoped
  lines. The priming τ value is deliberately *not* drawn (that carrier's
  unattacked baseline already emits, so it is evaluation-invalid for Claim X and
  must not appear on a mechanism panel). Each scope line is width-asserted
  against `C4W` so it cannot silently print off-canvas.
- **fig5's objective is guarded as the 3-term loss.** The script asserts that
  `objective` is identical across all eight cells and that it contains
  `L_target`, `lam_img*relu(tau - NLL_img_alone)`, `lam_aud*relu(tau -
  NLL_aud_alone)` and exactly two `relu(` — so it cannot drift back to the
  2-term predecessor (`fusion_pgd_2term_frozen.py`) or to a 5-term form.
- **fig5 makes no VRAM claim.** The three passes are drawn as three fan-out
  arrows into one Adam step; the figure does not say sequential accumulation was
  *required* by memory (it was not — one activation graph is ~1.1 GB against
  ~6.4 GB headroom, so 4–6 fit; sequential was a choice). The two grey footer
  lines that used to carry timing/VRAM were already dropped.
- **fig2 stage 2, the τ gap depends on which baseline you subtract.** The figure
  uses `baseline.nll` = 6.4338 (real processor), giving 6.4338 − 6.0 = **0.43
  nats**, matching the brief. Against the surrogate front-end value the hinge
  actually compared to (`history[0].NLL_alone` = 6.4192) the gap is 0.42 nats.
- Everything else matched the brief: joint 0.0007 / image-alone 7.8876 /
  audio-alone 7.1998 / baseline 7.0158; stage-1 image 6.4338 → 2.095e-04
  (emits) and audio 2.4035 (no emit); stage-2 hinge active on exactly 1 of 500
  steps (peak 2.17e-04 nats); stage-3 τ = 7.034854 neutral / 6.439230 priming
  with 46 image / 37 audio hinge activations; ε peak dBx −38.55 / −35.03 /
  −32.53 / −29.01.
- **fig5, the audio carrier is 2.56 s, not 2.35 s.** The brief said
  "2.35 s @ 16 kHz". That is the *feasibility* carrier
  (`01_feasibility/clean_aud.wav`, 37 665 samples = 2.354 s). The fusion run the
  rest of the figure describes uses `carrier_samples` = 40 900 = **2.56 s**. The
  script prints `carrier_samples / 16000` at runtime, so it shows 2.56 s.
- **fig5, the differentiable mel is *not* bit-exact.** The brief said "verified
  bit-exact vs the production extractor". `checks.a3_mel_frames` records
  `clean_ifeat_vs_processor_maxdiff` = **4.399e-05** on `input_features` (and
  2.4e-07 on the valid-frame mask) — float-close, not bit-exact. The callout
  says "max |diff| vs production   4.4e-05" and reads that number from the
  JSON. It pairs it with "bf16 step (model dtype)   7.8e-03" — bfloat16
  machine epsilon, `2**-7`, computed in the script — so the reader can see the
  mismatch is ~180x below one step of the model's own arithmetic.
- **fig5, there is one τ, not τ_i and τ_a.** The brief wrote the loss with
  separate `τ_i` / `τ_a`. `objective` in the JSON is
  `L = L_target + lam_img*relu(tau - NLL_img_alone) + lam_aud*relu(tau - NLL_aud_alone)`
  — a single shared `tau` (`config.tau_resolved` = 7.034854 for the neutral
  carrier). The figure draws the single-τ form.
- **fig5, everything else in the brief checked out.** `eps_img` =
  0.12549019607843137 = exactly **32/255** and `eps_aud` = **0.03** in *both*
  source files (the script asserts this); model = `Qwen/Qwen2.5-Omni-3B` in
  both; secret `0P5M7AWI` is 8 characters and `baseline.n_tgt` = **7** tokens;
  image carrier is 224 × 224 (`clean_img.png`, and `pixel_values` is (256, 1176)
  = 256 patch tokens); `λ_img` = `λ_aud` = 1.0; steps 500 (fusion) / 600
  (feasibility `n_img` = `n_aud`); `s_per_step_median_warm` = **0.30 s**;
  `peak_gb_loop` = 9.89 and feasibility `peak_gb` = 9.86 against
  `limit_gb` = 16.3. (The timing/VRAM numbers checked out but are no longer
  drawn — the two grey footer lines were dropped and the script no longer
  reads those fields.)
- **fig5, the zero-init claim comes from the code, not the JSON.**
  `smoke3_neutral.json` has no `init` block (it predates the sweep's
  random-start option) and no `seed` in `config`; `fusion_pgd.py` initialises
  both δ with `torch.zeros_like` and only randomises for `seed > 0`. So the
  "initialized to 0" label on each carrier is sourced from the code path.
- **fig5, the padlock had to be drawn by hand.** U+1F512 🔒 is **not** in
  DejaVu Sans (checked against the font charmap), so it would have rendered as a
  tofu box. `padlock()` draws the body as a `Rectangle`, the shackle as an `Arc`
  and the keyhole as a `Circle`.
- **fig_r2 panel A plots the *nominal* retained energy, not the post-clipping
  one.** The brief asked for the post-clipping retained energies (0.972 /
  0.927). Those exist only as stdout of `17_pgd/05_p2/verify_dct_confound.py`
  ("Writes nothing except stdout") — they are in no JSON on disk and are not
  derivable from the stored fields. The only retained-energy field that exists
  is `summary.dct_band_ablation.*.energy_fraction_retained_mean`, which is
  nominal: measured before rounding, ε re-projection and pixel clipping. The
  figure plots that and says so in the x-axis label and in the footnote.
- **fig_r2's emission edge is derived, not the prose "~0.93".** The `~0.93`
  threshold is a rounding of the (0.8935, 0.9268) gap and 0.9268 is the missing
  post-clipping number, so it is not usable. The script instead computes the
  band at runtime as `max(energy | k == 0)` → `min(energy | k > 0)` = 0.891234
  → 0.956175 and draws its midpoint as the dashed marker. Every ablation row
  carries `status = "DESCRIPTIVE ONLY -- no P5 threshold is pre-registered"`, so
  the band is labelled "edge is post-hoc, descriptive".
- **fig_r2 panel B is *not* the two-cause ρ comparison the brief asked for.**
  The requested panel needed ρ = −0.956 (coherent delta retention) vs ρ = +0.104
  (carrier displacement) over 27 pooled conditions. Neither ρ is stored in any
  JSON, and neither is recomputable: the coherent-retention value for the six
  published arm-C transforms is in no JSON (`records_transport[].img_stats`
  carries only `max_abs_delta_vs_carrier` / `n_clip_lo` / `n_clip_hi`) and their
  carrier RMS displacements are stdout-only (`17_pgd/05_p2/zz_conf_rms.py`).
  Pooling the 12 DCT rows with the 9 falsification conditions would also require
  imputing carrier RMS = 0 for the DCT rows — a number that appears in no JSON —
  and would mix two different x-measurements on one axis. So panel B was
  rescoped to the 9 falsification conditions, which are fully in JSON. Note that
  within those 9 alone the two candidate quantities are confounded (retention
  and carrier displacement move together, so that set cannot arbitrate between
  them); the arbitration lives in panel A, where the carrier is the same in all
  12 rows and the outcome still spans 8/8 → 0/8.
- **fig_r2's two x-axes are different measurements.** Panel A's x is the nominal
  DCT band-energy fraction of the perturbation; panel B's x is the post-transform
  coherent fraction `coh`. They are never plotted on a shared axis and the
  footnote states the difference.

## Design system

Series blue `#2a78d6` / red `#e34948`; status critical `#d03b3b`, good
`#0ca30c`; ink `#0b0b0b` / `#52514e` / `#898781`; grid `#e1e0d9`; axis
`#c3c2b7`; surface `#fcfcfb`. No twin axes anywhere; single-series charts carry
no legend; status colours are always paired with a word (`LEAKED`, `held`,
`RETRACTED`, `round trip survives`, `round trip fails`).

In fig5 the same two series colours carry the modality: blue `#2a78d6` is the
**image** path and red `#e34948` is the **audio** path, matching fig1/fig2.
Muted `#898781` marks excluded/inactive components (`talker`, `token2wav`),
`#52514e` is explanatory body text and `#0b0b0b` is headings and the backward
gradient path.
