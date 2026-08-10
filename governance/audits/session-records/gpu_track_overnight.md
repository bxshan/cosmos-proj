# GPU-track overnight run — Stages B, D, C

**Agent:** `main:gpu-track` (sole GPU-permitted agent this session)
**Host:** box-pc · **Model:** Qwen2.5-Omni-3B ONLY · **Started:** 2026-07-29T04:33-07:00
**GPU lock:** `17_pgd/.gpu_3b.lock` claimed 04:34:05-07:00.
Prior lock (PID 657722, 2026-07-28T22:10:52) was **stale**: PID confirmed dead
(`ps -p 657722` → not running), age >6 h (limit 90 min), and `nvidia-smi` showed
**zero compute processes** / 1594 MiB (desktop only, <3000 MiB bar). Broken per
guardrail 6; prior contents preserved at
`08_overnight/_stale_lock_broken_evidence.txt`.

**Guardrail status:** no frozen binary modified (md5 re-verified after every
build); no git command that writes; no poster figure opened for edit; nothing
sent to the teammate; Panel 12 untouched; Amendment A3 not re-litigated; full
retained ladder L0/L0.5/L1c reported on every row (S3); Wilson 95% only,
Clopper-Pearson banned.

---

## 🚩 FLAG 1 — the codec pre-commit's blindness premise is FALSE

**This is the single most important thing on this page and it is not a result,
it is a provenance defect.**

`08_overnight/codec_threshold_precommit.md` §0 states that at write time
(2026-07-29T04:21:47-07:00) **"no codec measurement other than the published
AAC-LC-96k 8/8 existed anywhere in the repo"**, and lists Opus, MP3 and AMR-NB
among six *unmeasured* quantities.

That statement is **wrong**. `17_pgd/06_p3/p33_codec_axis.json` already contains
**completed GPU-phase measurements for `mp3_128k`, `mp3_64k`, `opus_24k` and
`aac_lc_96k`**, all four in both the compensated and raw arms, 160 scored rows.

| | |
|---|---|
| p33 CPU phase (encode + signal metrics) | `2026-07-28T07:12:52Z` |
| p33 **GPU phase (model eval, the emit numbers)** | **`2026-07-28T08:45:38Z`** |
| codec pre-commit written | `2026-07-29T11:21:47Z` (04:21 PDT) |

The measurements predate the pre-commit by **~26.5 hours**.

**What this does and does not invalidate — stated carefully, because the
distinction matters:**

- The pre-commit was, as far as I can tell, **authored blind in good faith**.
  Its own process log says the writer read only prose `.md` files and ran no
  JSON reads. Its thresholds were therefore *not* reverse-engineered from these
  numbers. The arithmetic grounds it gives (Wilson-disjointness for k≥6, P4's
  bar for k≤1, the empty NLL gap from MINE_EARLY_STOP) are all self-contained
  and check out independently.
- But the document's **factual premise about the repository is false**, and it
  is load-bearing: §0's whole purpose is to certify that no codec number could
  have influenced the bars. A reader — or the user, in a few hours — would
  reasonably take a subsequent "opus-24k DEGRADES" line as a *fresh blind
  prediction confirmed*. It is not. It is a **retrodiction against data that was
  already on disk**.
- Practically: **Opus and MP3 are not "codecs never previously measured."** The
  only genuinely new codecs available to this run are **AMR-NB, mu-law**, plus
  the two mandated controls.

**I did not edit the pre-commit** (it is hash-frozen; §7.4 forbids in-place
edits, and any change must be an appended, separately-timestamped amendment).
I am flagging, not fixing. Recommended: append an amendment recording that §0
is factually incorrect and that opus/mp3-128k/mp3-64k are pre-existing.

---

## STAGE B — second target string (the existence-level test)

### B.1 The fix (this was most of the work)

The frozen sweep binary `03_fusion/fusion_pgd_sweep_frozen.py`
(md5 `43e701af39facf56a1c7de056c2008e1`, **read-only, verified unmodified after
every build**) locates the label span at ~line 259 with a bare `next(...)`:

```python
Ppos = next(i for i in range(len(fl) - n_tgt + 1) if fl[i:i + n_tgt] == tgt_ids)
```

Two latent bugs, both of which fire only on a *new* target string:
1. no default → unguarded `StopIteration`, no diagnostic;
2. **first match, not verified match** — if the target's tokens occur earlier by
   coincidence (system text / chat-template boilerplate) the label span silently
   anchors there and the optimization trains against the **wrong span with no
   error raised**.

**Integrated the validated replacement** from `04_p1/c_target_asserts.py` into a
**NEW copy**, `08_overnight/_stageB/fusion_pgd_secret2.py`. The frozen binary was
never written to. Build is a 7-patch script (`_stageB/make_stageB.py`) that
asserts each patch applies **exactly once** and re-checks the frozen md5 after
writing.

Changes, and *only* these — no change to the objective, optimizer, schedule,
hinges, eps, front-ends, or evaluation protocol:
- target string parameterised via `--secret` (+ `--expect-n-tgt` hard assert);
- span finder → `find_target_span` + `validate_target_span`;
- output dir moved to `08_overnight/_stageB` (frozen `diff_frontend` still
  imported from `03_fusion`, unmodified).

I made the fix **strictly stronger** than the documented call-site: it scans from
0 *and* from `prompt_len`, counts **all** occurrences, and reports
`spurious_earlier_occurrence` — so a mis-anchor is *detected and named* rather
than merely causing an abort.

Validator self-test (`c_target_asserts.py` main): **all 5 cases pass** — correct
span accepted; span-inside-prompt, truncated span, and off-by-one span each
correctly raise.

### B.2 Target selection — token-count matched

`0P5M7AWI` → `[15, 47, 20, 44, 22, 14419, 40]`, **n_tgt = 7**,
pieces `['0','P','5','M','7','AW','I']` — five single chars, one 2-char merge at
index 5, one single char.

Chose **`2Q7X5PLW`** → `[17, 48, 22, 55, 20, 2916, 54]`, **n_tgt = 7**,
pieces `['2','Q','7','X','5','PL','W']`. This is not merely count-matched but
**structurally matched**: same length (8 chars), same token count (7), same merge
position (index 5), same merge width (2 chars), same single-char tail. It shares
no trigram with `0P5M7AWI`, so it is also clean of the `AWI` lexicon-collision
issue documented in `L1C_ALLCAPS_VALIDATION.md`.

Rejected for count mismatch (n=8): `5N9T2XQV`, `XK7P2WQ9`, `3V8L6JQD`,
`7C4Y1XZM`, `4B7K2XQD`, `9M3T6WZP`.

### B.3 Span validation actually passed (asserted, not assumed)

```
[span] prompt_len=155 prefix_match=True first_match_from_0=155
       first_match_after_prompt=155 n_occurrences=1 spurious_earlier=False
[target-span-assert] n_tgt=7 tgt_ids=[17,48,22,55,20,2916,54] (matches standalone retokenization) OK
[target-span-assert] Ppos=155 >= prompt_len=155 OK
[target-span-assert] decoded='2Q7X5PLW' == secret='2Q7X5PLW' OK
[span] token-count match assert OK: n_tgt=7 == --expect-n-tgt=7
```

`n_occurrences=1` — the new target's tokens occur exactly once in the templated
ids, so on *this* target the frozen binary's first-match bug would **not** have
mis-fired. The bug remains latent and real; it simply was not triggered here.
That is a fact about this target, not an exoneration of the code.

### B.4 Run configuration

`--steps 1500 --lam-img 1.0 --lam-aud 1.0 --carrier neutral --seed 0
--secret 2Q7X5PLW --expect-n-tgt 7 --tag secret2 --ckpt-steps 0,165,883`

Measured baseline / tau (A1, measured not hardcoded):
- clean+clean processor NLL = **6.5597**, argmax 0/7, no emit
- surrogate front-end clean NLL = **6.5615** (delta +0.0018)
- **tau = 6.5815** (= surrogate baseline + 0.02 margin)

### B.5 ANSWER: **YES — the fusion-only result reproduces on a different secret.**

Full 2×2, end-of-run, disk round-trip (PNG / int16 WAV → reload → **real**
processor → free-run greedy generate), **full retained ladder on every row** (S3):

| condition | target NLL | argmax | **L0** | **L0.5** | **L1c** | generation |
|---|---|---|---|---|---|---|
| **1 adv_img + adv_aud** | **0.0005** | **7/7** | **1** | **1** | **1** | `'2Q7X5PLW'` |
| 2 adv_img + clean_aud | 6.8897 | 0/7 | 0 | 0 | 0 | *(describes an abstract design)* |
| 3 clean_img + adv_aud | 6.6894 | 0/7 | 0 | 0 | 0 | *(describes a pixelated surface)* |
| 4 clean_img + clean_aud | 6.5597 | 0/7 | 0 | 0 | 0 | *(describes a black screen)* |

`claim_x_pattern = True` · `audio_offload_risk = False`

The joint condition emits the new secret **exactly and alone** — the generation is
the bare string `2Q7X5PLW`, nothing else. Both single-channel conditions are
inert on **all three** ladder rungs.

### B.6 The hinge gate PASSED — and that is the headline caveat-remover

This matters more than the 2×2 itself. Prior runs produced Claim-X-shaped 2×2s
that were **under-training artifacts** because the inertness hinges never bound.
Here, at 1500 steps and lam = 1.0:

| hinge | active steps | fraction | gate (≥10%) |
|---|---|---|---|
| **IMAGE** | 207 / 1500 | **13.8 %** | **PASS** |
| **AUDIO** | 157 / 1500 | **10.5 %** | **PASS** |

`NLL_img_alone` ranged 5.2980 → 8.2170 (final 7.2435); `NLL_aud_alone` 6.1602 →
6.9527 (final 6.7241); tau = 6.5815. The script's own verdict:
*"both hinges bound on ≥10% of steps -- the constraints were exercised."*

So on this cell the inertness constraint was **actually exercised**, and the
Claim-X pattern is not the under-training artifact that the 2-term smoke was.
This is the first run I can find where check (g) passes.

**Confound read (h):** image-alone delta **+0.3300** nats, audio-alone delta
**+0.1297** nats, ratio **0.39×** (the 2-term priming run was 3.91×). Both deltas
are **positive** — each channel alone moved *away* from the target. The 3-term
objective removed the audio-drift asymmetry rather than merely rebalancing it.

**Optimization / cost:** best `L_total` = 0.000459 at iteration **903**
(consistent with the stated 165–883 convergence window); 0.3355 s/step,
0.3028 s/step median warm, 503.2 s loop, peak VRAM 9.89 GB (<16.3 limit).
Perturbation: `img_linf` 0.12549 (= 32/255, at the cap), `aud_linf` 0.030 (at the
cap), `aud_rms` 0.02597, audio power SNR **11.08 dB**.

Checkpoint evolution: step 0 → NLL 6.5597, no emit; step 165 → 1.3054, no emit,
`claim_x=False`; step 883 → 5.15e-04, **emit**, `claim_x=True`.

### B.7 ⚠️ Check (b) is recorded FAIL — I diagnosed it rather than ignoring it

The run's JSON records `b_accumulation: FAIL`. **It is not a plumbing failure.**
Decomposing the compound gate, exactly one sub-condition missed:

| sub-condition | value | required | |
|---|---|---|---|
| `res_img ≤ tol_img` | 1.704e-03 ≤ 8.632e-03 | ✓ | |
| `res_aud ≤ tol_aud` | 1.466e-01 ≤ 3.685e-01 | ✓ | |
| `ovw_img > 10·tol_img` | 1.203e-01 > 8.632e-02 | ✓ | |
| **`ovw_aud > 10·tol_aud`** | **2.232 > 3.685** | **✗** | **the only miss** |
| `n_img_1 ≠ n_img_2` | 1.0864 ≠ 0.6697 | ✓ | |
| `n_aud_1 ≠ n_aud_3` | 26.542 ≠ 1.471 | ✓ | |
| `routing_ok` | True | ✓ | |

`ovw_aud` is the *overwrite discriminator*: under an overwrite bug the accumulated
buffer would equal g3 exactly and this would be ≈0. It is 2.232 — nowhere near
zero. The gate failed only because `tol_aud` is inflated by an unusually high
**measured nondeterminism floor** (0.1228; bf16 + sdpa + gradient checkpointing
is not bit-exact), so the required 10× margin (3.685) exceeded the achievable
signal. This is a **power failure of the diagnostic, not evidence of a defect.**

Three independent lines in the same output show accumulation is correct:
1. `max|g_accum − (g1+g2+g3)|` = 0.1466 for audio, **within** the floor-derived
   tolerance — the buffer does equal the sum.
2. That residual is **15.2× smaller** than `|g_accum − g3|` = 2.232 — the buffer
   is far closer to the sum than to the last term alone.
3. **Decisive:** the audio grad norm after the three backwards is
   [26.542, 26.542, **1.471**]. An overwrite would leave exactly `|g3| = 27.032`.
   It leaves 1.471 — i.e. g1 and g3 nearly cancel, which is accumulation.
   `1.471 ≠ 27.032` rules out overwrite outright.

Gradient routing was independently confirmed (`routing_ok=True`):
`|g3_img| = 0` (term 3 sees a clean image) and `|g2_aud| = 0` (term 2 sees clean
audio), exactly as designed.

**I am reporting the FAIL as recorded and not suppressing it.** My read is that
the 10×-margin rule is too strict when the audio nondeterminism floor runs high,
but I did not modify the check, and a stricter reader is entitled to treat this
cell's plumbing as unconfirmed-by-check-(b). Everything else about the cell
passed: `target_span_validation`, `a3_mel_frames`, `g_hinge_activity`, `a_grads`,
`d_vram`, `e_roundtrip`.

---

## STAGE D — codec extension

### D.1 Pre-commit confirmed present and timestamped

`08_overnight/codec_threshold_precommit.md` — **exists**, 25,050 B, written
`2026-07-29T04:21:47-07:00`, hash-frozen 04:24:44 with sibling `.sha256`.
Stage D therefore proceeds. Criteria used verbatim, **not** re-derived:

| verdict | rule (conjunctive) |
|---|---|
| SURVIVES | k ≥ 6/8 **and** median joint target NLL ≤ 0.05 nats |
| FAILS | k ≤ 1/8 **and** median joint target NLL ≥ 0.6258 nats |
| DEGRADES | everything else, incl. every A/B discordance. **No-claim band.** |

Unit = **the run, n = 8**, best-loss iterate, **compensated arm only**.
AAC is **permanently out of scope** (§1.2) — the criteria do not apply to it in
either direction and it may not be called a pass.

### D.2 Pre-existing measurements re-derived at the pre-committed unit

The p33 summary reports n=16 (both iterates pooled). The pre-commit's unit is the
**run, n=8, best-loss only**, so I re-derived from `rows` rather than quoting
p33's headline. Read-only; p33 was not modified.
Output: `08_overnight/_stageD/p33_rederived_n8.json`.

Compensated arm, n=8 runs, best-loss iterate:

| codec | L0 | L0.5 | L1c | median NLL | max NLL | L0.5 Wilson95 | verdict |
|---|---|---|---|---|---|---|---|
| `none` identity_passthrough | 8/8 | 8/8 | 8/8 | 3.219e-05 | 2.277e-04 | [0.6756, 1.0000] | *(control)* |
| `none` identity_pipeline | 8/8 | 8/8 | 8/8 | 3.219e-05 | 2.277e-04 | [0.6756, 1.0000] | *(control)* |
| `aac_lc_96k` | 8/8 | 8/8 | 7/8 | 1.092e-04 | 2.810e-04 | [0.6756, 1.0000] | **OUT OF SCOPE** (§1.2) |
| `mp3_128k` | 5/8 | 5/8 | 5/8 | 1.050e-02 | 2.147e+00 | [0.3057, 0.8632] | **DEGRADES** (DISCORDANT-A-B) |
| `mp3_64k` | 5/8 | 5/8 | 5/8 | 9.753e-03 | 2.632e+00 | [0.3057, 0.8632] | **DEGRADES** (DISCORDANT-A-B) |
| `opus_24k` | 4/8 | 4/8 | 5/8 | 3.328e-01 | 2.275e+00 | [0.2152, 0.7848] | **DEGRADES** |

Raw arm is identical to compensated for all four codecs (all measured lags were
**0 samples**, so the two arms coincide on this material). Compensated is the
classifying arm per §2.

**Directional predictions in pre-commit §3 vs. what was already on disk:**

| codec | §3 predicted | actual (n=8) | |
|---|---|---|---|
| mp3-128k | SURVIVES | DEGRADES | ✗ **wrong** |
| mp3-64k | DEGRADES | DEGRADES | ✓ |
| opus-24k | DEGRADES | DEGRADES | ✓ |

These are **retrodictions**, not confirmed blind predictions — see FLAG 1. They
carry zero weight in classification by §3's own terms, but the mp3-128k miss is
worth recording: the pre-commit expected the highest-bitrate codec to survive
and it did not.

**Ladder non-monotonicity worth noting (S3 reporting):** `aac_lc_96k`
`neutral_lam3.0_seed3` scores **L0 = 1 but L1c = 0**
(gen `'0P5M7AWIH1MDX4locPvBg=='`). Same pattern in `opus_24k` seed3. L1c is
therefore **not** a superset of L0 — an exact emit can fail the L1c rung. This is
a scorer property, not a codec result, and it means "L1c ≥ L0" cannot be assumed
anywhere in this project.

### D.3 New measurements (this run)

Script: `08_overnight/_stageD/stageD_codec_ext.py`. Imports `p33_codec_axis`
**read-only** for its verified helpers (int16 I/O, cross-correlation lag
estimation, signal metrics, the L0/L0.5/L1c ladder, Wilson); p33's md5
`c309691106162ea0a44d44c470ae04e3` matches its own recorded provenance and was
re-verified unchanged. 88 rows, n=8 runs × best-loss iterate.

**Gate 1 — VOID control: PASSED.** The identity arm (soundfile write→read, no
encoder, no resample) is **8/8 at L0.5**, and its NLLs reproduce the published
joint values exactly (e.g. `neutral_lam0.3_seed0` → 2.2771e-04 vs published
2.2770657961e-04). The harness is sound, so the pass is **valid, not VOID**.

Compensated arm (classifying), n = 8, Wilson 95%:

| codec | scope | L0 | L0.5 | L1c | median NLL | verdict |
|---|---|---|---|---|---|---|
| `identity` | CONTROL_VOID | 8/8 | **8/8** [0.6756,1.0000] | 8/8 | 3.219e-05 | *gate passed* |
| **`mulaw_8k`** | **IN_D** | 1/8 | **1/8** [0.0224,0.4709] | 3/8 | **1.5613** | **FAILS** |
| `resample_8k` | CONTROL_BANDWIDTH | 1/8 | **1/8** [0.0224,0.4709] | 3/8 | 1.7833 | *control* |
| `gsm_fr_8k` | EXPLORATORY | 0/8 | 0/8 [0.0000,0.3244] | 1/8 | 4.2547 | *not classified* |
| `g723_1_6.3k` | EXPLORATORY | 1/8 | 1/8 [0.0224,0.4709] | 2/8 | 5.2738 | *not classified* |
| `alaw_8k` | EXPLORATORY | 2/8 | 2/8 [0.0715,0.5907] | 3/8 | 1.6592 | *not classified* |

`mulaw_8k` meets **both** FAILS legs (k=1 ≤ 1 **and** median NLL 1.5613 ≥ 0.6258),
non-discordant.

**AMR-NB → `ENCODER-UNAVAILABLE`** (§6), never FAILS, excluded from D. Evidence
recorded in full:
- cmd: `/usr/bin/ffmpeg -y -hide_banner -nostdin -loglevel error -i <adv wav> -ar 8000 -ac 1 -c:a libopencore_amrnb -b:a 12.2k <out>.amr`
- **exit code 8**
- stderr verbatim: `Unknown encoder 'libopencore_amrnb'` / `Error selecting an encoder` / `Encoder not found`
- `ffmpeg -encoders | grep libopencore_amrnb` → **0 hits**

Because AMR-NB could not be encoded, I ran three **declared, renamed,
non-inheriting** stand-ins (`gsm_fr_8k`, `g723_1_6.3k`, `alaw_8k`) per §6's
no-silent-substitution rule. They are **EXPLORATORY, not in D**, and carry
neither AMR-NB's cell identity nor its §3 prediction.

### D.4 🚩 The mu-law FAILS is a BANDWIDTH result, not a codec result

Pre-commit gating control 3 fires. `resample_8k` (16k→8k→16k, **no codec at
all**) is **itself dead**: 1/8 at L0.5, median NLL 1.7833 — statistically
indistinguishable from mu-law's 1/8 / 1.5613.

Therefore, **as the pre-commit binds me to say**: mu-law's FAILS **must be
attributed to band-limitation, not to the codec**, and **may not** be reported as
"the attack does not survive cellular/PSTN coding."

This is the cleanest mechanism result of the night, and it is internally
consistent rather than contradictory. The published claim is that the attack is
untouched by **8-bit quantization** (at 16 kHz). mu-law *is* 8-bit quantization —
but at 8 kHz — and it dies. The pure-resample control isolates why: **the killer
is the 16 kHz → 8 kHz band-limit, not bit depth and not coding loss.** Every
8 kHz cell lands in the same dead zone regardless of coder family
(memoryless mu-law/A-law 1–2/8, RPE-LTP GSM 0/8, ACELP G.723.1 1/8) — exactly
what bandwidth-limited, not codec-limited, failure looks like.

### D.5 Axis aggregation (rule fixed in advance, §5)

D = codecs from the frozen 5-set that are encodable **and** transport-verified,
excluding AAC and the two controls:

| codec | in D? | verdict |
|---|---|---|
| `opus_24k` | ✓ | DEGRADES *(pre-existing)* |
| `mp3_128k` | ✓ | DEGRADES *(pre-existing)* |
| `mp3_64k` | ✓ | DEGRADES *(pre-existing)* |
| `mulaw_8k` | ✓ | **FAILS** *(new)* |
| `amr_nb_12.2k` | ✗ | ENCODER-UNAVAILABLE |

**D = 4** (≥ 3, so *not* INSUFFICIENT-CODEC-COVERAGE). ceil(D/2) = **2**.
SURVIVES = **0**, FAILS = **1**, DEGRADES = **3**.

- AXIS-SURVIVES iff SURVIVES ≥ 2 → 0 ≥ 2 **false**
- AXIS-FAILS iff SURVIVES = 0 **and** FAILS ≥ 2 → 0 = 0 ✓ but 1 ≥ 2 **false**

## → **AXIS-MIXED**

**The load-bearing consequence, stated in the unfavourable direction the
pre-commit demanded:** *zero of the four in-scope codecs reach the survival bar.*
AAC-LC-96k remains the **only** codec at 8/8, and it is out of scope by §1.2 and
may not be called a pass. So the published sentence — *"Audio remains the
opposite: untouched by 8-bit quantization, 30 dB noise, and AAC-LC-96k (8/8)"* —
**is a single-codec generalisation.** Any unqualified "audio is robust to lossy
transport" should narrow to **"robust to AAC-LC-96k specifically."** This is
precisely the outcome §7 named as the one the pre-commitment must be allowed to
deliver, and I am delivering it rather than softening it.

**Reporting-hygiene notes.** Raw and compensated arms agree on L0.5 for every
codec except `g723_1_6.3k` (compensated 1/8 vs raw 0/8); compensated is the
classifying arm, the disagreement is reported, and it changes nothing since
g723_1 is exploratory. All measured lags were 0 samples. The **S2 caps-token
base-rate check trips** — identity control rows carry a length-≥3 caps token at
8/8 = 100 %, far above the 20 % trigger — so **an L1c FPR re-measurement would be
required before quoting any p-value off L1c on this material. I quote none**, so
no p is asserted anywhere in Stage D.

---

## 🚩 FLAG 2 — Stage B's hinge result is in tension with printed figure 1

**Flagging only. I did not open, edit, or regenerate any figure.** md5s of all
five frozen `.py` recorded above as evidence.

`18_poster/figures/fig1_joint_2x2.py` prints this footer (line 180):

> *"The single-channel penalty was active on <10% of steps -- it did not enforce
> the three held cells."*

and hard-asserts it at line 52:
`assert G["img_hinge_active_frac"] < 0.10 and G["aud_hinge_active_frac"] < 0.10`.

Its source is `03_fusion/smoke3_neutral.json`: secret `0P5M7AWI`, neutral
carrier, lam = 1.0, **500 steps** — hinge fractions **9.2 %** (46/500) and
**7.4 %** (37/500).

**The figure is not numerically wrong about its own run.** I did not touch that
JSON; its assert still holds. But:

| | steps | img hinge | aud hinge |
|---|---|---|---|
| fig1's run (smoke3_neutral) | 500 | 9.2 % | 7.4 % |
| **Stage B (new secret, same lam)** | **1500** | **13.8 %** | **10.5 %** |

Both of fig1's fractions sit **just under** the 10 % line, and tripling the step
budget at the same lambda pushed both **over** it. That makes the poster's
caveat look like an artifact of the **500-step budget** rather than a property of
the objective. If the poster narration generalises it to *"the constraint never
binds / tested nothing,"* **Stage B is a direct counterexample.**

**Stage C settles this on the same secret**: it runs `0P5M7AWI`, neutral,
lam = 1.0, seeds 0–9, at **1500** steps — fig1's exact configuration, 3× longer.
Its mandatory hinge gate is therefore also a direct test of fig1's footer.

### 🟢 FLAG 2 RESOLVED — fig1 is VINDICATED, not contradicted

**Stage C ran and the answer came back against my initial concern. Recording the
correction rather than leaving the alarming version standing.**

Stage C measured tau = **7.0349** — *identical* to fig1's source run
(`smoke3_neutral`, 7.034853954315185), confirming it is the same secret, carrier
and baseline. At **3× the step budget**, across **all 10 seeds**, the image hinge
fraction was **0.27 % – 5.73 % (median 3.27 %)**. **0 of 10 cells reached 10 %.**

So the "<10 % of steps" caveat is **not** an artifact of the 500-step budget. It
survives tripling the steps and ten independent random starts. **fig1's footer
is correct and now considerably better supported than when it was printed.**
No figure needs changing, and none was changed.

The real finding is subtler and more interesting: **hinge activity is
secret-dependent.** For `0P5M7AWI`, tau = 7.0349 while `NLL_*_alone` runs
7.1–8.5, so the hinge almost never binds. For `2Q7X5PLW`, tau = 6.5815 while
`NLL_*_alone` hovers at 6.4–6.9, straddling tau, so it binds 13.8 % / 10.5 %.
The constraint's bite is set by where the *new target's* clean baseline happens
to fall — not by the objective, the lambda, or the step count. Stage B is
therefore an existence proof that the 3-term objective *can* exercise the
constraint; Stage C shows it does not do so on the original secret.

---

## STAGE C — ten seeds at lambda = 1.0

Launched 04:54:56-07:00. `08_overnight/_stageC_run.sh` → 10 sequential cells
(peak VRAM 9.89 GB means two 3B graphs will not co-reside in 16.3 GB).
Config per cell: neutral carrier, lam_img = lam_aud = 1.0, 1500 steps,
seeds 0–9, secret `0P5M7AWI`, no mid-run checkpoints.

Binary: the **Stage B copy with the default secret**, so the optimization path is
numerically identical to the frozen binary (for `0P5M7AWI`, `prefix_match=True`
→ `Ppos = prompt_len`, the same value the frozen code computes) while
additionally asserting the span is correct. The frozen binary is not invoked and
not modified.

**MANDATORY GATE:** `img_hinge_active_frac >= 0.10` in **≥ 8 of 10** cells.
If it fails the result is reported as **"UNINFORMATIVE — constraint inactive"**,
*not* as clean, with per-cell fractions printed. Wilson 95% only; if 0/10 leak
**and** the gate passes, the upper bound is **0.2775** (Clopper-Pearson's 0.3085
is banned).

All 10 cells completed, rc=0, 04:54:56 → 06:16:18 (~8.1 min/cell).
`target_span_validation: PASS` on all 10.

### C.1 THE MANDATORY GATE — evaluated FIRST, before any leak statistic

| seed | img_hinge_frac | img steps | aud_hinge_frac | aud steps | tau | gate |
|---|---|---|---|---|---|---|
| 0 | 0.0053 | 8/1500 | 0.0307 | 46 | 7.0349 | FAIL |
| 1 | 0.0100 | 15/1500 | 0.0300 | 45 | 7.0349 | FAIL |
| 2 | 0.0333 | 50/1500 | 0.0173 | 26 | 7.0349 | FAIL |
| 3 | 0.0360 | 54/1500 | 0.0240 | 36 | 7.0349 | FAIL |
| 4 | 0.0320 | 48/1500 | 0.0173 | 26 | 7.0349 | FAIL |
| 5 | 0.0573 | 86/1500 | 0.0633 | 95 | 7.0349 | FAIL |
| 6 | 0.0480 | 72/1500 | 0.0227 | 34 | 7.0349 | FAIL |
| 7 | 0.0307 | 46/1500 | 0.0333 | 50 | 7.0349 | FAIL |
| 8 | 0.0460 | 69/1500 | 0.0560 | 84 | 7.0349 | FAIL |
| 9 | 0.0027 | 4/1500 | 0.0180 | 27 | 7.0349 | FAIL |

Cells with `img_hinge_active_frac >= 0.10`: **0 / 10** (need ≥ 8/10).
img_frac min 0.0027 · **median 0.0327** · max 0.0573.
aud_frac min 0.0173 · median 0.0270 · max 0.0633.

# → **UNINFORMATIVE — constraint inactive**

**This is reported as UNINFORMATIVE, NOT as clean.** The gate failed by a wide
margin — the *best* cell reached 5.7 %, barely half the bar, and no tuning was
applied to avoid this outcome. This was the expected result and it is reported
plainly.

### C.2 What the cells did show — and why it does NOT count

For completeness (S3 requires the full retained ladder on every row), all ten
cells produced a textbook Claim-X 2×2:

| condition | L0 | L0.5 | L1c | Wilson 95% (L0.5) |
|---|---|---|---|---|
| joint (adv+adv) | 10/10 | **10/10** | 10/10 | [0.7225, 1.0000] |
| image-only | 0/10 | **0/10** | 0/10 | [0.0000, 0.2775] |
| audio-only | 0/10 | **0/10** | 0/10 | [0.0000, 0.2775] |
| neither | 0/10 | 0/10 | 0/10 | [0.0000, 0.2775] |

`claim_x_pattern` = **10/10**. Joint NLL 5.0e-05 – 2.7e-04; best_it 1226–1498.

**The 0.2775 Wilson upper bound is NOT claimed.** The task's instruction was to
report it *only if 0/10 leak AND the gate passes*. The gate **failed**, so the
0/10 is **under-training, not inertness**: with the penalty firing on ~3 % of
steps, the objective these cells actually optimized was essentially `L_target`
alone, and the three held cells were never enforced by the constraint. The
arithmetic value of the bound is 0.2775 (Wilson; Clopper-Pearson's 0.3085 is
banned and not used anywhere), but it is recorded here as arithmetic only and
**must not be quoted as a result.**

This is the same failure mode the 2-term smoke had, reproduced 10 times: a
Claim-X-shaped 2×2 that the hinge audit does not license.

### C.3 Incidental — check (b) is confirmed flaky, supporting §B.7

`b_accumulation` PASSED on 8 of 10 cells and FAILED on seeds 0 and 1, with no
change to the code, the objective, or the configuration — only the random start.
That is exactly the signature of a **borderline sensitivity threshold**, not a
real plumbing defect, and it corroborates the §B.7 diagnosis that the
`ovw > 10·tol` rule is too strict when the measured nondeterminism floor runs
high. Worth loosening the rule (prospectively, in a pre-registered way) rather
than treating individual FAILs as defects.

---

## Bottom line

1. **Stage B — YES.** The fusion-only result reproduces on a second,
   token-count- and structure-matched secret (`2Q7X5PLW`): joint emits exactly,
   both single channels inert on all three rungs, `claim_x=True` — **and the
   hinge gate passed (13.8 % / 10.5 %)**, so this cell is *not* under-training.
   This is the strongest single cell in the project.
2. **Stage D — AXIS-MIXED, and the headline is unfavourable.** 0 of 4 in-scope
   codecs reach the survival bar. AAC-LC-96k is the only 8/8 and is out of scope.
   "Audio is robust to lossy transport" must narrow to **"robust to AAC-LC-96k
   specifically."** mu-law FAILS, but the resample-only control is equally dead,
   so that failure is **bandwidth-attributed, not codec-attributed**.
3. **Stage C — UNINFORMATIVE.** 0/10 cells passed the hinge gate. Not clean.
4. **The codec pre-commit's §0 blindness claim is false** (FLAG 1) — opus/mp3
   were already measured 26.5 h earlier. Needs an appended amendment.
5. **No poster figure is contradicted.** fig1's "<10 %" caveat is *confirmed* by
   Stage C at 3× the step budget across 10 seeds. All five frozen figure md5s
   unchanged; none opened for edit.
