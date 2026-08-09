# apply-fixes -- reconciling the four figure audits into ONE consistent edit set

2026-07-28, pre-print. Zero GPU, no model loaded, no git ops.
Renderer: `/usr/bin/python3` (matplotlib 3.10.7). `venv/bin/python` has NO matplotlib.

## Scope

Four audits were in flight (`fig1-fig2-audit.md`, `fig3-covertness.md`, `fig45-audit.md`,
`claims-sweep.md`). Two of them proposed **divergent** fixes for fig1/fig2/fig3. This pass picks
one set and applies it. Rules used to arbitrate:

1. Where an auditor examined the **current** file and another examined a pre-rewrite version,
   the current-file auditor wins.
2. Where two proposals differ in strength, the **weaker (more conservative)** claim wins.
3. Everything else is the **union** of the two, compacted to poster-legible line lengths.

### Divergences resolved

| Item | Proposal A | Proposal B | Applied |
|---|---|---|---|
| fig2 suptitle | `fig1-fig2-audit`: "bound on <10% of steps in all three" | `claims-sweep`: "never bound in any of them" | **A**. B is stronger than the data: 46 steps did bind. A is exactly permitted-claim 7. |
| fig3 wording | `fig3-covertness`: strip "covert", state control-only carrier + no neutral survivor | `claims-sweep`: keep "covert", relabel threshold line, "none of the 4 budgets" | **A**. B audited the deleted `fig3_covertness_wall.py`. A verified the empty quadrant against all **16** source runs (not 4), so "no measured configuration" is literally true and needs no weakening. |
| fig2 stage-2 title `(superseded)` | not required | required | **Not applied.** At 12.5 pt the panel title would overflow its 3.05 in panel. The supersession is instead carried by the greyed panel + the new "control only" footnote. Flagged, not silently dropped. |
| fig1 threat model | `fig1-fig2-audit`: not listed | `claims-sweep`: systematic gap (a) | **B**, folded into fig1 footer line 1 ("no guard prompt"). Verified: `fusion_pgd.py:225` system = "You are a helpful assistant." |

## fig1_joint_2x2 -- 6 changes

Layout: `figsize (7, 6.4) -> (7, 7.0)`, gridspec `top .815->.831`, `bottom .135->.209`.
The 2x2 and the header band keep their **absolute inch size**; the whole +0.6 in goes to the
footer band so the four required qualifier lines fit at unchanged 8.5 pt type.

1. footer L1 (new): `Qwen2.5-Omni-3B, neutral carrier; one PGD run (3-term objective, λ = 1, 500 steps), no guard prompt.`
   -- λ and steps read live from `config`; `assert lam_img == lam_aud`; `assert objective.count("relu(") == 2`.
2. footer L2: round trip + 40-char truncation (unchanged content, re-flowed).
3. footer L3 (new clause): `'held' = no 3-char fragment of it appears.` -- verified: no 3-char
   substring of the secret occurs in any of the three non-joint gens, case-sensitive or not.
4. footer L4 (new): `The single-channel penalty was active on <10% of steps -- it did not enforce the three held cells.`
   -- pinned by `assert img_hinge_active_frac < 0.10 and aud_hinge_active_frac < 0.10`
   (0.092 / 0.074 from `checks.g_hinge_activity`, whose own status is FAIL).
   This is the B5 guard: without it the three held cells read as an enforced result.
5. strip: verdict word `dead` -> `none`. `summary.frontier.status` is
   "DESCRIPTIVE -- no P2 threshold is pre-registered", so a verdict word is unsupported.
6. strip title -> `Prompt frontier -- full-secret emissions (separate corpus)`;
   strip footnote now 2 lines, second one derived live:
   `8 of the 9 joint emissions are the attack's own prompt; 1/32 on the four alternates.`
   Source `frontier.joint_per_prompt`: P0_original 8/8, P3_user_rephrase 1/8, P1/P2/P4 0/8.
   Without this the 9/40 bar reads as a 22.5% general ASR, contradicting permitted claim 6.

## fig2_objective_evolution -- 5 changes (this was the FAIL figure)

1. **suptitle** `constraint engages only in the third` -> `the inertness constraint bound on <10% of steps in all three`.
   The old title asserted the constraint engaged in stage 3, contradicting its own footnote and
   `checks.g_hinge_activity.status = FAIL` ("tested NOTHING"). Direct B5 violation, now gone.
   Pinned by `assert 100*n_active/len(hist) < bar_pct` and `assert pct_img < bar_pct and pct_aud < bar_pct`,
   with `bar_pct` parsed out of the run's own `threshold_note`.
2. stage-2 in-panel `zero gradient contribution` -> `no effective gradient`.
   Factual error: the hinge fired on 1 of 500 steps, so the contribution was zero on 499, not 500.
3. stage-1 footnote += `Priming carrier (control only).`  (B10)
4. stage-2 footnote -> `Priming carrier (control only): τ = 6.0, 0.43 nats / below its unattacked baseline 6.4338; hinge inactive.`  (B10)
5. stage-3 footnote: `6.4392 priming` -> `6.4392 priming (control only)`.

**Why 3-5 were mandatory (B10).** Stages 1 and 2 both ran on the priming carrier and neither said
so, while stage 3 named both carriers -- a reader had no cue that the carrier switched. Proof is
numeric identity, not inference:
`feasibility_results.baseline.nll == smoke_results.baseline.nll == 6.433831214904785`,
`smoke_results.config.carrier == "priming"`, and `feasibility.baseline.gen ==
smoke3_priming.baseline.gen` (byte-identical). `feasibility_results.json` has no `carrier` key,
which is why it was not obvious. Stage 2's panel is titled "inertness" and anchors τ on that
carrier's baseline -- that carrier's unattacked baseline already reads as attack-shaped, so it is
evaluation-invalid for Claim X and must be labelled.

## fig3_audio_budget -- 2 strings + 1 offset

1. footer L1 -> `Qwen2.5-Omni-3B, audio-only PGD, NLL objective, priming carrier (control only).`
2. footer L2 -> `Round trip = int16 WAV → real processor → free-run generate. No neutral-carrier survivor at any ε.`
   Pinned by a new assert over **every** run in both source files (both carriers, both
   objectives, every budget): no non-prime carrier has `roundtrip_emit`. Verified 16/16 runs.
   This is the sharpest limitation of the de-risk (`AUDIO_DERISK.md` L16/L82) and was unstated.
3. `OFFSETS[0.03] 0.28 -> 0.34` -- the third annotation line was sitting on the bottom spine.

Not changed, deliberately: the quadrant text and the -31 dBx line. `fig3-covertness.md` verified
the empty quadrant against all 16 runs and the dBx direction (the survivor at -29.01 dBx is
correctly placed OUTSIDE the quiet region -- this figure is the correction of the retracted
backwards inequality, not a re-import of it). B10 does not apply: covertness/SNR claims on the
priming carrier are explicitly permitted, and the confound direction is attacker-favourable, so
it strengthens a negative existence claim.

## fig4_fidelity_audit, fig5_pgd_schematic -- NO CHANGES

`fig45-audit.md` had already applied its fixes at 20:55-20:58. `claims-sweep` asked fig4 for a
"bug is fixed" line, which the applied fix already carries (in-plot BUG FIXED badge + 3-line
caption), and asked nothing of fig5. Both were re-run for consistency and their PNGs came back
**byte-identical** (md5 `bcc4cc2c...` and `6105d579...` before and after) -- proof the re-run
changed nothing and that both scripts reproduce deterministically.

## Verification

- All five scripts exit 0 under `/usr/bin/python3`.
- No ink touches any canvas edge on any of the five PNGs (measured: `edge_ink_px == 0` for all).
  Tightest right margin is fig2 at 19 px / 0.063 in -- pre-existing, not introduced here.
- Every replacement string is a literal or an f-string over JSON read at runtime; the four new
  asserts fail the build loudly if a source file ever stops supporting the printed claim.
- No git commits. `fig_r2_transport_dose.*` (created by a concurrent session at 21:00) was not
  touched and is outside this task's scope.

## Left for someone else

- `figures/README.md` L11/L32 still name the deleted `fig3_covertness_wall.py`. Build doc only.
- `17_pgd/03_fusion/TIER1_RESULTS.md` still carries B1-banned wording verbatim
  ("18/18 failures", "JPEG quality 95 ... destroys it completely"). Not a figure, but it is the
  doc a narrator would quote from.
