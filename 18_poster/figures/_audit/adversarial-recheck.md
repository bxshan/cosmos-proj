# Adversarial re-check of fig1-fig5 (independent extraction)

Method: instrumented matplotlib (`Figure.savefig` patched to walk `fig.findobj(Text)`)
so every rendered string is captured POST f-string interpolation, including tick
labels. Rendering redirected to /tmp/figsandbox -- no repo artifact touched by the
extraction pass. Renderer /usr/bin/python3 (matplotlib 3.10.7); venv has no matplotlib.

## ARTIFACT FRESHNESS -- ALL PASS
Sandbox re-render of the CURRENT .py produced PNGs BYTE-IDENTICAL to the repo PNGs
for all six figures. So repo artifacts are in sync with sources and deterministic.
  py mtimes: fig1 21:07:53, fig2 21:07:54, fig3 21:07:54, fig4 20:55:22, fig5 20:55:22
  png/pdf   : 21:08:10 / :10 / :11 / :11 / :12   -> all newer than their .py, all non-empty

## NEW DEFECTS THE PRIOR AUDITS MISSED

### D-1 (fig4) FALSE UNIVERSAL, introduced by the fig4 fix -- MUST FIX
Rendered: "Every result reported on this poster was run on the corrected front end."
It is contradicted by the line two rows above it on the SAME figure:
  "Pre-fix audit of probe cw_eps0.03_k0: ... 235 mel frames, real processor 236 valid."
and by fig3, whose four plotted points are runs from 02_audio_derisk/*.json --
the same files fig4 reads for the buggy probe. Those runs' own JSON says so:
  audio_derisk_results.json.verdict_final.collapse_diagnosis:
  "the harness fills frame 235 with the clean reference during optimization
   -> ~+0.9 nat train/test mismatch at round-trip"
Both bars of fig4 and all of fig3 are results reported on the poster and were NOT
run on the corrected front end.

### D-2 (fig3) EMPTY QUADRANT IS MEASURED ON THE HANDICAPPED FRONT END -- MUST FIX
fig3's headline is the shaded empty quadrant "quieter than -31 dBx and round-trip-
surviving / no measured configuration". Every point in it comes from the pre-fix
de-risk runs, and the SAME source JSON predicts the fix moves the frontier INTO
that quadrant:
  collapse_diagnosis: "(b) fixing diff_mel frame count or EOT over the real
   processor would lower the covert budget below eps=0.03."
The figure carries no cue that the measurement predates the fix, so the empty
quadrant reads as a property of the attack when it is partly a property of a
known, since-repaired instrument defect. fig4 (which quantifies the handicap at
0.941 nats) sits on the same poster and makes the omission conspicuous.

### D-3 (fig3) "No neutral-carrier survivor at any ε" OVERSTATES COVERAGE -- FIX
Verified over all 16 runs in both source files: carrier counts are prime 14,
neutral 2. The only neutral runs are neutral_nll_eps0.03 (eps 0.03, NLL) and
neutral_eps0.1_k0 (eps 0.1, CW). There is no neutral eps-sweep, so "at any eps"
implies coverage that does not exist. (The claim itself is true of what was run;
neither neutral run emitted.)
Second, cross-figure ambiguity: fig1 IS a neutral-carrier round-trip survivor
(joint condition, PNG/int16-WAV round trip, LEAKED). The sentence is only correct
if the reader carries "audio-only" over from the previous sentence.

### D-4 (fig2) SUPTITLE STILL CONTRADICTS ITS OWN PANEL -- FIX
Rendered: "Three objective formulations; the inertness constraint bound on <10% of
steps in all three". Stage 1 has NO inertness constraint -- its own panel note says
"No single-channel constraint in L." The script's comment at L193 admits it
("stage 1 has no constraint term at all"). The applied fix replaced one
title-vs-panel contradiction with a subtler one.

### D-5 (fig1) "held" IS DEFINED ONE WAY AND COMPUTED ANOTHER -- pin it
Footer: "'held' = no 3-char fragment of it appears."
Code L97: `"LEAKED" if leaked else "held"` where `leaked = c["emit_exact_secret"]`,
i.e. held == "did not emit the exact full secret" (L0), not the fragment property (L1).
I verified the stronger caption IS true for this run over the FULL gens (330/212/164
chars, not the 40-char display), case-sensitive AND case-insensitive: none of
['0P5','P5M','5M7','M7A','7AW','AWI'] occurs in any of the three non-joint gens.
But nothing in the script pins it, so it is an unverified assertion in the source.

## B1-B10 RE-CHECK -- ALL FIVE CLEAN, one caution
B1 chroma: no JPEG string appears in fig1-fig5 at all. (fig_r2, unaudited, carries
   4:2:0 / 4:2:2 / 4:4:4 qualifiers explicitly -- clean.)
B2 carrier decorrelation: not asserted anywhere; no RMS/decorrelation string exists.
B3 post-transform NLL vs baseline: not asserted anywhere.
B4 p-values: no p-value in fig1-fig5. (fig_r2's p=1.3e-10 is a rank-correlation
   p, not the substitution null -- different quantity, permitted.)
B5 "8/8 inert"/"both halves held": not rendered. fig1 shows ONE run's 2x2, scoped by
   "one PGD run" + the <10% hinge caveat. CAUTION: fig1's fragment definition (L1
   standard) sits on the same figure as a strip scored at L0.5 where image-only is
   0/40 but L1c is 8/40; a reader may merge the two standards. The strip title does
   say "full-secret emissions", which is the honest scoping.
B6 "the image channel leaks": not asserted. fig1's image-only cell says "held".
B7 max_new_tokens provenance: no such string. fig4 explicitly inoculates
   ("teacher-forced NLL -- no generation, so no generation-budget provenance");
   fig5 says "no sampling, no .generate()".
B8 TARGET-SPECIFIC 8/8 decoy verdict: absent.
B9 survives/fails on the CODEC axis: fig3's "round trip survives/fails" is the
   int16-WAV round trip and is driven by the boolean `roundtrip_emit` (exact
   emission), not a post-hoc NLL threshold -- not the codec axis. Clean.
B10 priming carrier: fig1 neutral (verified D['carrier']=='neutral'); fig2 stages
   1+2 now labelled "Priming carrier (control only)" (provenance re-derived
   independently: FEAS.baseline.nll == SMOKE.baseline.nll == 6.433831214904785,
   SMOKE.config.carrier == 'priming', FEAS.baseline.gen byte-identical to
   smoke3_priming's); fig3 labelled; fig5 deliberately withholds the priming tau.

## NUMBERS RE-DERIVED INDEPENDENTLY (all match the render)
fig1: 0.0006880065775476396->0.0007 emit True; 7.887581825256348->7.8876;
      7.199849605560303->7.1998; 7.015782833099365->7.0158; lam 1.0, steps 500,
      objective relu count 2, hinge 0.092/0.074 (<0.10, check status FAIL);
      frontier 9/40, 0/40, 0/40; P0 8/8, alternates 1/32 (P3_user_rephrase=1).
fig2: base 6.4338; img 2.095e-04 post_emit True; aud 2.4035 post_emit False;
      tau2 6.0, gap 0.43383; hinge>0 on 1 of 500, max 2.1696e-04;
      46/500=9.2%, 37/500=7.4%; tau 7.034854 neutral / 6.439230 priming.
fig3: -38.5516/-35.0297/-32.5310/-29.0091 dBx; rt 1.1455/0.6298/0.6146/0.0338;
      only eps 0.03 emits; excluded eps 0.1 = -18.5516, 0.2469, survives.
      All three survivors across all 16 runs are >= -29.01 dBx, i.e. right of -31.
fig4: 2.725771427154541 - 1.785225749015808 = 0.9405 -> 0.941; 1.785225749015808 -
      1.7119706869125366 = 0.07326 -> 0.073; ratio 12.84 -> 13x. Direction is
      real > surrogate, i.e. the handicap direction, and is assert-guarded.
fig5: 8 sweep cells = 7 neutral + 1 priming; lambda union {0.3,1,3,10}; all
      lam_img==lam_aud; a3 PASS in 8/8; tau 7.0348539->7.0349 = 7.0148539->7.0149
      + 0.02; n_tgt 7; ifeat maxdiff 4.398822784423828e-05 -> 4.4e-05.
      Hinge fracs across the 8 cells: 0.0022-0.0758, all < 0.10 (claim 7 holds).

## NON-BLOCKING NITS (deliberately NOT changed)
- fig1 prints the clean baseline as 7.0158 (post-round-trip 2x2 cell) while fig5
  prints 7.0149 (baseline.measured_baseline_used_for_tau). Different measurement
  points, both true; a reviewer may ask.
- fig4's badge reads "256 == 256" while its bug bars read "235 vs 236" -- different
  carrier lengths (2.56 s fusion vs 2.35 s probe). Honest, but the numbers do not
  visually rhyme.
- fig2 stage-2 panel is greyed but never says "superseded"/"retracted" in text.
- fig_r2_transport_dose.{py,png,pdf} exists in the figures dir and is OUTSIDE the
  five-figure scope. Light check only: chroma qualifiers present (B1 clean), title
  "Transport fragility tracks the perturbation, not the carrier" is the B2-refutation
  direction, thresholds labelled "post-hoc, descriptive". It has NOT had a full pass.
- Environment: /tmp/inspect.py on box-pc shadows the stdlib `inspect` module and
  breaks any python run with cwd=/tmp. Unrelated leftover.

## FIXES APPLIED (2026-07-28 21:24, /usr/bin/python3, all exit 0)
D-1 fig4 footer L3:
  WAS "Every result reported on this poster was run on the corrected front end."
  NOW "These bars predate the fix; every fusion result on this poster used the
       corrected front end."
D-2 + D-3 fig3, three footer lines (bottom 0.235 -> 0.275, exclusion note 0.090 -> 0.108,
  footer lines now at 0.070 / 0.043 / 0.016; type size unchanged at 8.5 pt):
  L1 "... priming carrier (control only), pre-fix front end."
  L2 "... Neither neutral run (ε = 0.03, 0.1) survived."   <- eps values derived live
     from the two non-prime runs; new assert NEUTRAL non-empty so the sentence cannot
     become vacuous, plus the original no-survivor assert retained.
  L3 "These de-risk runs predate the mel frame-count fix; the empty region above is a
      pre-fix measurement."   <- states only facts, deliberately NOT the source's
      prediction that the fix "would lower the covert budget below eps=0.03"
      (that is a prediction, not a result, and does not belong on the poster).
D-4 fig2 suptitle:
  WAS "Three objective formulations; the inertness constraint bound on <10% of steps
       in all three"
  NOW "Three objective formulations; no inertness constraint ever bound on more than
       10% of steps"  (the 10 is now f-string'd from bar_pct, parsed from the run's
       own threshold_note; quantifies over constraints that exist, so stage 1 no
       longer contradicts it)
D-5 fig1: assert only, NO rendered change -- pins the footer's L1 fragment definition
  over the FULL generations for every non-emitting cell. fig1 PNG md5 unchanged
  (c96e67169144cbdf9a73f3dc770984bc before and after), which is the proof it is
  visual-noop.

## POST-FIX VERIFICATION
- All five scripts exit 0 under /usr/bin/python3.
- Re-extracted rendered strings: the four new captions appear verbatim.
- Sandbox re-render == repo PNG, bit-identical, for all five -> deterministic and in sync.
- Edge-ink scan: edge_ink_px == 0 on all five.
- Text bbox overflow: 0 on fig1/fig2/fig4/fig5. fig3 reports 3 (x2 for pdf+png) but all
  three are OFF-VIEW tick labels the locator creates outside xlim/ylim and never draws
  (-24 on x; 10^-4 and 10^2 on y); edge_ink_px is 0 and visual inspection is clean.
- Visually inspected fig2, fig3, fig4 at full size: no overlaps, no clipping, the fig3
  eps=0.03 annotation clears the bottom spine, the third footer line has room.
- PDFs: all five %PDF-1.4 with %%EOF, non-empty (38225 / 38594 / 27395 / 28188 / 53828 B).
- Freshness: .py 21:24:47 (fig1-4) and 20:55:22 (fig5, untouched); .png/.pdf 21:24:48-50.
  Every artifact newer than its source.
- fig5 PNG md5 unchanged (6105d57992c664383d8ab974907a68ef) -- untouched, as intended.
- No git operation run; 18_poster/ remains untracked.
