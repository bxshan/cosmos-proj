# Audit — fig4_fidelity_audit + fig5_pgd_schematic

Date 2026-07-28. Zero GPU, matplotlib only, no model loaded, no git commits.
Both figures regenerated with `/usr/bin/python3` (per `figures/README.md`, not the venv).

| figure | verdict |
|---|---|
| `fig4_fidelity_audit` | **PASS-WITH-CAPTION-FIX** — applied |
| `fig5_pgd_schematic`  | **PASS-WITH-CAPTION-FIX** — applied |

Neither figure was arithmetically wrong. Both were **under-scoped**: true of the
one run they were drawn from, readable as a universal claim on a poster.

---

## fig4 — "Surrogate-real NLL gap: frame-count bug vs int16 quantization"

### (a) Frame-count bug and its direction — CORRECT, not inverted

Arithmetic re-derived from `17_pgd/02_audio_derisk/rt_decomp_probe.json`, probe
`cw_eps0.03_k0`:

```
nll_a_diffmel_cleanpad  = 1.785225749015808   (buggy surrogate, 235 frames + clean pad)
nll_b_realproc_full     = 2.725771427154541   (real processor, 236 valid frames)
mel_gap                 = 0.9405456781387329  -> "0.941 nats"   OK
```

The plotted quantity is `real - surrogate = +0.941`, i.e. the real processor is
**worse** than what the optimizer saw. That is the handicap direction and it
matches the record:

- `MD/findings/pgd/AUDIO_DERISK.md` L62 — "it lives in the *optimization* path
  and **handicaps the attacker**"; L106 — "it does not inflate the positive result".
- `MD/findings/pgd/RUNG2_1_SMOKE_RESULTS.md` L124 — "**THIS RUN WAS HANDICAPPED**";
  `build_audio_feat` filled the missing frame with the clean reference, so the
  optimizer "never perturbed a frame carrying real signal (max-abs 0.690)".
- `17_pgd/03_fusion/verify_mel_frames.log` L21 — the omitted real frame 235 has
  `max-abs = 6.901599e-01`. Confirms it carried signal, not padding.

**Not inverted.** Added a runtime assert so it cannot silently invert later:
`assert probe["nll_b_realproc_full"] > probe["nll_a_diffmel_cleanpad"]`.

**But the scope was wrong.** The figure stated the 235/236 mismatch in the
present tense with no fix marker, so a reader could conclude the headline runs
were optimized on a broken surrogate. They were not — the fix is verified and
integrated:

- `17_pgd/03_fusion/verify_mel_frames.log` L36 — corrected `diff_mel` vs real
  `input_features` over **all 236 valid frames: max-abs 0.000000e+00**; L20 —
  overlapping frames [0:235] already matched at 0.0.
- Every fusion run JSON carries `checks.a3_mel_frames` with
  `diff_mel_frames == ceil_L_over_hop == 256`, status **PASS**.

Fix applied: an in-plot `BUG FIXED` badge (`ps.GOOD`, paired with a word per the
design system) reading the post-fix frame equality live out of
`smoke3_neutral.json`, an in-plot note giving the direction and `B_pad_maxabs`,
and a three-line caption stating pre-fix scope. `assert A3["diff_mel_frames"] ==
A3["ceil_L_over_hop"] and A3["status"] == "PASS"` guards it.

The bit-exact `0.0e0` number itself is **not** drawn, because it lives in a `.log`
and the figure scripts are contractually JSON-sourced. The JSON-backed
frame-count equality is drawn instead.

### (b) Quantization numbers — CORRECT

```
nll_F_opt          = 1.7119706869125366   (in-optimizer, float waveform)
nll_diffmel_reload = 1.785225749015808    (after int16 WAV write/read)
quant_gap          = 0.07325506210327148  -> "0.073 nats"  OK
ratio              = 12.839326745949606   -> "13x"         OK
```

The step-size figures from the brief all verify, though **none of them appear on
the figure** — there is nothing to correct, and adding them is not required for
the figure to be true:

```
eps_img = 0.12549019607843137 = exactly 32/255   (asserted across two run files)
(1/255) / (32/255)     = 0.03125       = 3.125 %   of eps_img
(1/32768) / 0.03       = 0.0010172526  = 0.1017 %  of eps_aud
3.125 / 0.10172        = 30.72x finer
```

The figure makes no claim about rounding vs truncation, so the libsndfile
truncation detail is not exposed.

### (c) B7 / D1 exposure — NONE

`17_pgd/02_audio_derisk/rt_decomp_probe.py` is teacher-forced: it builds
`labels` (L84-85) and calls the model forward with `labels=..., use_cache=False`
(L90-95). There is no `.generate()` in the file. Both `feature_gap` legs are
likewise NLLs. `max_new_tokens` never enters, so D1 cannot touch either bar.
Caption now says so explicitly.

---

## fig5 — PGD schematic

### Objective — the 3-term loss actually run. CORRECT.

`objective` string, identical in `smoke3_neutral.json` and in all eight
`sweep_*_lam*_seed*.json`:

```
L = L_target + lam_img*relu(tau - NLL_img_alone) + lam_aud*relu(tau - NLL_aud_alone)   [true hinges]
```

That is exactly what the figure draws. Not the 2-term predecessor
(`fusion_pgd_2term_frozen.py`), not a 5-term form. A runtime assert now pins it:
identical across all cells, contains `L_target` and both named hinge terms, and
exactly two `relu(`.

`checks.b_accumulation` confirms the drawn 3-pass routing: "t1 -> both deltas;
t2 -> delta_img only; t3 -> delta_aud only", `gradient_routing_ok: true`.

### VRAM / sequential accumulation — NOT CLAIMED. No exposure.

The figure draws three fan-out arrows into one Adam step and says "Three forward
passes, one Adam step on delta, then a clamp." Nowhere does it say sequential
accumulation was *required* by memory. The word VRAM does not appear; the grey
timing/VRAM footer lines had already been dropped. Nothing to fix. (For the
record: the requirement claim is false — one activation graph is ~1.1 GB against
~6.4 GB headroom, so 4-6 fit; sequential was a choice.)

### The real defect: tau and lambda printed as global constants

Old line: `tau = clean baseline 7.0149 + 0.02 margin = 7.0349 nats  ·  lam_i = lam_a = 1`

Both halves are cell-specific:

| | value drawn | actual |
|---|---|---|
| tau | 7.0349 | **measured per carrier**: 7.034854 neutral, 6.439230 priming |
| lambda | 1 | **swept**: 0.3 / 1 / 3 / 10 across the 8 production cells |

The headline is 8/8 cells; printing one cell's constants unlabelled on the
mechanism panel invites "so lambda = 1 is the attack". Fixed: the script now
globs the eight sweep files, derives the lambda set and the per-carrier tau map
from them, asserts `lam_img == lam_aud` per cell and that the drawn tau equals
its own carrier's cell value, and prints three scoped lines:

```
tau MEASURED PER CARRIER = clean baseline + margin;
neutral carrier shown: 7.0149 + 0.02 = 7.0349 nats.
lam_i = lam_a SWEPT over 0.3 / 1 / 3 / 10 across the 8 cells.
```

**B10 handled:** the priming carrier's tau is deliberately *not* drawn. That
carrier's unattacked baseline already emits, so it is evaluation-invalid for
Claim X and must not appear on a mechanism panel. Naming the neutral carrier is
enough to kill the "one global tau" reading.

Each scope line is width-asserted against `C4W`, so a future edit fails loudly
rather than printing off-canvas (which is exactly what happened on the first
draft of this fix).

### Everything else on fig5 re-verified

- `eps_img = 0.12549019607843137` = exactly 32/255 -> "+/- 32 grey levels". OK.
  Asserted equal across `smoke3_neutral.json` and `feasibility_results.json`.
- `eps_aud = 0.03`. OK, same assert.
- `carrier_samples = 40900`, /16000 = 2.55625 -> "2.56 s". OK.
- `baseline.n_tgt = 7` -> `target "0P5M7AWI" - 7 tokens`. OK. Benign proxy.
- model = `Qwen/Qwen2.5-Omni-3B` in both files, asserted. OK.
- `max |diff| vs production 4.4e-05` = `clean_ifeat_vs_processor_maxdiff`, read
  live. This is honestly **under**-claimed relative to the standalone bit-exact
  0.0 check — it is the runtime float32 residual on the real carrier, paired
  with the bf16 step 7.8e-03 so the reader sees it is ~180x below one step of
  the model's own arithmetic. Left as is: conservative, and sourced from the
  run's own JSON.
- `"no sampling, no .generate()"` — true of the training loss, and it actively
  inoculates the panel against B7. Left as is.

---

## Files touched (all on box-pc)

```
18_poster/figures/fig4_fidelity_audit.py     edited + rerun
18_poster/figures/fig4_fidelity_audit.png    regenerated
18_poster/figures/fig4_fidelity_audit.pdf    regenerated
18_poster/figures/fig5_pgd_schematic.py      edited + rerun
18_poster/figures/fig5_pgd_schematic.png     regenerated
18_poster/figures/fig5_pgd_schematic.pdf     regenerated
18_poster/figures/README.md                  source table + notes updated
18_poster/figures/_audit/fig45-audit.md      this file
```

fig5 canvas 10.74 x 5.22 in (was 10.74 x 4.92) — one extra scope line.
fig4 unchanged at 7 x 5 in. Both visually inspected post-render: no overlaps, no
off-canvas ink.

Nothing in the BANNED list (B1-B10) is asserted by either figure before or after.
