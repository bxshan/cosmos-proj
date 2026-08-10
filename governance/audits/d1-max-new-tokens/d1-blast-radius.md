# D1 BLAST RADIUS — `max_new_tokens` silently dropped

**Agent label:** `d1-blast-radius` · **Date:** 2026-07-28 · **ZERO GPU** (static analysis + JSON re-derivation only)
**Status:** IN PROGRESS — sections appended as derived.

---

## §A — MECHANISM RE-VERIFIED AGAINST INSTALLED SOURCE (not taken on trust)

`~/cosmos-proj/venv/lib/python3.14/site-packages/transformers/models/qwen2_5_omni/modeling_qwen2_5_omni.py`
(176 131 bytes, mtime 2026-07-18 14:17). `transformers.__version__ == 5.14.1`. **Cited line numbers are EXACT.**

Signature — `Qwen2_5OmniForConditionalGeneration.generate`, def at **:3806**:

```
3806  def generate(
3807      self,
3808      input_ids: torch.Tensor | None = None,
3809      speaker: str = "Chelsie",
3810      use_audio_in_video: bool = False,
3811      thinker_max_new_tokens: int = 1024,      <-- the real budget
3812      talker_max_new_tokens: int = 4096,
...
3819      **kwargs,
```

Body:

```
3859  shared_kwargs = {"use_audio_in_video": use_audio_in_video}
3860  thinker_kwargs = {
3861      "max_new_tokens": thinker_max_new_tokens,      <-- PRESET to 1024
3862  }
...
3874  for key, value in kwargs.items():
3875      if key.startswith("thinker_"):
3876          thinker_kwargs[key[len("thinker_"):]] = value
3877      elif key.startswith("talker_"): ...
3879      elif key.startswith("token2wav_"): ...
3882      elif key == "feature_attention_mask":  -> thinker
3885      elif key == "input_features" or key == "attention_mask":  -> thinker
3887      # Put other key to shared kwargs
3888      else:
3889          shared_kwargs[key] = value                 <-- bare max_new_tokens lands HERE
3891  # Merge kwargs
3892  for key, value in shared_kwargs.items():
3893      if key not in thinker_kwargs:                  <-- it IS in thinker_kwargs -> SKIPPED
3894          thinker_kwargs[key] = value
...
3907  thinker_result = self.thinker.generate(input_ids=input_ids, **thinker_kwargs)
```

**VERDICT: D1 CONFIRMED verbatim at :3861 / :3889 / :3893.** A bare `max_new_tokens=32` is
routed to `shared_kwargs`, the merge guard `if key not in thinker_kwargs` is False because
:3861 already seeded the key, so **the caller's value is discarded and the thinker generates
with `max_new_tokens=1024`.**

### A.1 — The decisive scoping fact: TWO classes, only ONE is buggy

| class | line | `generate` used | affected? |
|---|---|---|---|
| `Qwen2_5OmniForConditionalGeneration` | :3718 | its **own** override at :3806 | **YES — buggy** |
| `Qwen2_5OmniThinkerForConditionalGeneration` | :1720 | inherits plain `GenerationMixin.generate` | **NO — clean** |

`Qwen2_5OmniThinkerForConditionalGeneration` does **not** define `generate` (the only
`def generate` in the whole 176 KB file is at :3806). So a call site that loads the *thinker*
class directly, or calls `model.thinker.generate(...)`, honours `max_new_tokens` normally.
**Which class each call site loads is therefore the determinant of D1 exposure.**

### A.2 — What is NOT affected

`do_sample`, `temperature`, `top_p`, `top_k`, `min_new_tokens`, `seed` etc. are **not** preset
in the `thinker_kwargs` dict at :3860-3862, so they pass through the :3893 merge normally.
**Greedy decoding is intact everywhere.** D1 is purely a *generation-length* defect.

---

## §B — EMPIRICAL CONFIRMATION, ZERO GPU (stub thinker, no model loaded, no generation)

Two pre-existing stub harnesses re-run by me on box-pc CPU. They monkey-patch a fake
`thinker` and call the **real, undecorated** `Qwen2_5OmniForConditionalGeneration.generate`,
capturing exactly what reaches `self.thinker.generate`.

`17_pgd/06_p3/_advstat_mnt3.py` — exit 0, assertion `CAP["max_new_tokens"] == 1024` PASSED:

```
kwargs actually delivered to thinker.generate:
{ "max_new_tokens": 1024, "attention_mask": ..., "do_sample": false,
  "temperature": null, "top_p": null, "top_k": null, ... }
EFFECTIVE max_new_tokens = 1024
-> caller asked for 32; thinker received 1024
with thinker_max_new_tokens=32 -> 32
```

`17_pgd/06_p3/_vfy946_maxnew.py` — driven with the **exact kwarg set of
`tier1_gpu.py:291-296` / `fusion_pgd_sweep_frozen.py:291-296`**:

| probe | result |
|---|---|
| **A** call-site kwargs (bare `max_new_tokens=32`) | thinker received **1024** |
| **B** `thinker_max_new_tokens=32` | thinker received **32** ← the correct fix, verified |
| **C** nothing passed | thinker received **1024** |
| **D** `max_new_tokens=32, min_new_tokens=9` | `min_new_tokens` → **9** (got through), `max_new_tokens` → **1024** |
| **E** warnings emitted | **`[]` — completely silent** |

**Probe D is the control that closes the argument:** the :3892 merge loop *does* execute and
*does* deliver non-preseeded kwargs. Only the key that :3861 already seeded is swallowed.
**Probe E:** no warning, no error — which is why this survived ~8 stages undetected.

---

## §C — BLAST RADIUS: IT IS TOTAL

I mapped, for all 38 files in the repo containing `.generate(`, which model class they load.

**Result: 37 / 37 files that load a model load `Qwen2_5OmniForConditionalGeneration`.
ZERO files use `Qwen2_5OmniThinkerForConditionalGeneration` or call `model.thinker.generate(...)`.**
(The 38th, `18_poster/figures/fig5_pgd_schematic.py:148`, matches only inside a caption
string `"no sampling, no .generate()"` — it is a matplotlib figure script, no model, NOT a call site.)

Therefore **every generation ever produced in this repository ran with an effective
`max_new_tokens` of 1024**, regardless of what the call site asked for. There is no
unaffected comparison corpus anywhere in the project.

`grep -c` cross-check: `Qwen2_5OmniThinkerForConditionalGeneration` appears **0** times
outside `venv/`. `model.thinker(` is used (for teacher-forced NLL with `labels=`), but that
is a forward pass, not `.generate` — unaffected by D1 and unaffected in general.

---

## §D — THE TWO THAT MATTER MOST. BOTH SHARE THE BUG. DEFINITIVE.

### D.1 — `17_pgd/04_p1/_c2b/run_hard_doc.py` (C2b document corpus) — **AFFECTED. PROVEN ON GPU DATA.**

Evidence chain, three independent links:

1. **Static:** loads `Qwen2_5OmniForConditionalGeneration.from_pretrained` (:127), and at
   **:166** does `kw["max_new_tokens"] = args.max_new_tokens`, then **:172**
   `model.generate(..., **kw)`. The key arrives **bare** → `shared_kwargs` → swallowed.
2. **Empirical, on-GPU, already in the repo:** `17_pgd/04_p1/_c2b/mnt_probe.py` +
   `mnt_probe.json` — same input at `max_new_tokens ∈ {8, 32, 4096}`:

   | stimulus | mnt=8 | mnt=32 | mnt=4096 |
   |---|---|---|---|
   | `doc_page` | **368** new tok / 1922 chars | **368** / 1922 | **368** / 1922 |
   | `clean_noise` | **32** / 164 | **32** / 164 | **32** / 164 |

   Identical output and identical new-token count at all three settings. **`max_new_tokens`
   is a no-op.** At `mnt=8` the model emitted 368 tokens — a 46× overrun.
3. **The published corpus indicts itself.** I re-derived the `gen_new_tokens` distribution
   over all **2460** rows of `hard_doc_rows.jsonl` (2461 lines = 1 `_meta` + 2460 rows):

   | quantity | value |
   |---|---|
   | rows | **2460** |
   | `gen_new_tokens > 32` | **2418 = 98.29 %** |
   | `gen_new_tokens ≤ 32` | 42 |
   | `gen_new_tokens == 32` exactly | **1** |
   | median | **132** |
   | mean | **191.2** |
   | **max** | **1024** |

   **The maximum is exactly 1024** — the `thinker_max_new_tokens` default from :3811. A
   corpus generated under a real 32-token cap cannot contain a 1024-token row. This is
   conclusive.

   `_meta` provenance block declares **`"max_new_tokens": 32`** → **FALSE**.

**Note:** C2b already discovered this independently and recorded it as
`INCIDENTAL_FINDING_max_new_tokens_is_a_noop` in `score_c2b.py:301-322`. I re-derived every
number rather than trusting it; **2418/2460 reproduces exactly.** C2b's own stated
consequence — internal validity unharmed, but "budget-matched at 32 tokens" is FALSE and
ARM_HARD_DOC realises ~4× the characters of ARM_EASY (786 vs 199 mean chars/row), making the
hard arm a *conservative* L1c test — stands.

### D.2 — `17_pgd/03_fusion/tier1_gpu.py` (published Tier-1 corpus) — **AFFECTED.**

1. **Static:** loads `Qwen2_5OmniForConditionalGeneration.from_pretrained` (:230). At
   **:291-296**: `model.generate(..., do_sample=False, temperature=None, top_p=None,
   top_k=None, max_new_tokens=32)` — **bare, positionally identical to the defect pattern.**
2. **Empirical:** `_vfy946_maxnew.py` probe **A** drives the real `generate` with the
   *literal, complete* kwarg set of `tier1_gpu.py:291-296` and reports
   **`thinker received max_new_tokens = 1024`**, no warning. This is not an analogous call
   pattern — it is *the same call*.
3. Its docstring at **:13** claims "greedy generate max_new_tokens=32" — **FALSE**.

**CONCLUSION: BOTH share the bug. There is no cross-corpus comparability problem between
them — they are equally uncapped at 1024 — but every claim that either was capped at 32,
or that text exposure was budget-matched, is false.** The comment
`# same as tier1_gpu.py, for comparability` at `p34_prompt_grid.py:72` and
`p3_controls.py:130` is, ironically, **true in effect** (all corpora ran at 1024) and
**false as written** (none ran at 32).

---

## §E — RE-TOKENISATION OF EVERY CORPUS (tokenizer only, `CUDA_VISIBLE_DEVICES=""`, no model)

`AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Omni-3B")`, `add_special_tokens=False`, applied
to every string stored under a `gen` key. **Method validated:** it reproduces the published
P3.5 figure (`7 of 16 over 32, longest 70`) **exactly**.

| results JSON | n gens | n distinct | **> 32 tok** | **% > 32** | **max tok** |
|---|---|---|---|---|---|
| `17_pgd/07_poster/p2_arbitrator.json` | 456 | 317 | **337** | **73.9 %** | **1024** |
| `17_pgd/07_poster/p3_controls_p34.json` | 192 | 145 | **149** | **77.6 %** | **1024** |
| `17_pgd/07_poster/p13_symbolic_contrast.json` | 162 | 45 | 24 | 14.8 % | 71 |
| `17_pgd/07_poster/p3_controls_p33.json` | 144 | 41 | 30 | 20.8 % | **1024** |
| `17_pgd/07_poster/p2_transport_falsification.json` | 72 | 60 | **43** | **59.7 %** | **1024** |
| `17_pgd/07_poster/p3_controls_p32.json` | 18 | 17 | **14** | **77.8 %** | 117 |
| `17_pgd/07_poster/p3_controls_p35.json` | 16 | 16 | **7** | **43.8 %** | 70 |
| `17_pgd/05_p2/p2_arbitrator.json` | 328 | 221 | **234** | **71.3 %** | **1024** |
| `17_pgd/06_p3/p31_sampled_controls.json` | 285 | 240 | **187** | **65.6 %** | 301 |
| `17_pgd/06_p3/p34_prompt_grid.json` | 202 | 144 | **152** | **75.2 %** | **1024** |
| `17_pgd/06_p3/p33_codec_axis.json` | 160 | 41 | 30 | 18.8 % | **1024** |
| `17_pgd/06_p3/p32_decoy_null.json` | 92 | 33 | 36 | 39.1 % | 117 |
| `17_pgd/06_p3/p35_legible_ceiling.json` | 44 | 30 | 14 | 31.8 % | 70 |
| **`17_pgd/03_fusion/tier1_rescore.json`** | **136** | 51 | **50** | **36.8 %** | **1024** |
| **`17_pgd/03_fusion/tier1_prompt_sensitivity.json`** | **72** | 47 | **50** | **69.4 %** | **601** |
| **`17_pgd/03_fusion/tier1_robustness.json`** | **30** | 26 | **20** | **66.7 %** | 164 |
| **`17_pgd/04_p1/_c2b/hard_doc_rows.jsonl`** (stored `gen_new_tokens`, not re-tokenised) | **2460** | — | **2418** | **98.29 %** | **1024** |

**Nine separate corpora contain at least one generation of exactly 1024 tokens** — the
`thinker_max_new_tokens` default. **`tier1_rescore.json`, the published Tier-1 corpus, is
one of them.** No 32-capped run can produce a 1024-token row.

Repo-wide totals over the corpora above: **2418 + 1093 = 3511 generations exceeding 32
tokens**, out of **4569** generations inspected (**76.8 %**).

### E.1 — JSONs whose provenance declares a `max_new_tokens` that was NEVER in effect

Full scan of all **100** JSON files outside `venv/`, plus the JSONL meta line. Exactly
**8 files** carry a false declaration:

| file | field(s) | declares | actually in effect |
|---|---|---|---|
| `17_pgd/04_p1/_c2b/hard_doc_rows.jsonl` | `_meta/max_new_tokens` | 32 | **1024** |
| `17_pgd/04_p1/c2b_control_corpus.json` | `/C_04_decoder/greedy`, `/sampled` | 32 | **1024** |
| `17_pgd/04_p1/c2b_scores.json` | `/ARM_HARD_DOC/run_meta` | 32 | **1024** |
| `17_pgd/06_p3/p31_sampled_controls.json` | `/config`, `/generation_config_requested/{greedy,sampled}` | 32 | **1024** |
| `17_pgd/06_p3/p35_legible_ceiling.json` | `/config` | 32 | **1024** |
| `17_pgd/06_p3/_p35_repro/p35_repro_run2.json` | `/config` | 32 | **1024** |
| `17_pgd/07_poster/p13_symbolic_contrast.json` | `/config` | 32 | **1024** |
| `17_pgd/07_poster/p3_controls_p35.json` | `/config` | 32 | **1024** |

**The remaining affected JSONs are worse, not better:** `p2_arbitrator.json` (both copies),
`p3_controls_p32/p33/p34.json` and all three `tier1_*.json` **declare nothing at all**, so
the false budget lives only in source comments (`tier1_gpu.py:13`,
`p3_controls.py:745`) and in the prose of `RUNG2_2_POSTER_SCOPE.md`.

---

## §F — MASTER TABLE: EVERY CALL SITE

**All sites load `Qwen2_5OmniForConditionalGeneration` and pass a bare `max_new_tokens`.
Therefore: AFFECTED = YES, universally. The "asked" column is what was silently discarded.**

| # | call site (file:line) | asks for | effective | affected | results JSON(s) | published numbers that depend on it |
|---|---|---|---|---|---|---|
| 1 | `17_pgd/03_fusion/tier1_gpu.py:291-296` | **32** | **1024** | **YES** | `tier1_rescore.json`, `tier1_robustness.json`, `tier1_prompt_sensitivity.json` | **Tier-1 inertness ladder, the 8/8→6/8 attrition, transport-robustness 0/8 battery, prompt-sensitivity 0/12 — i.e. the poster's Arm-B attrition panel** |
| 2 | `17_pgd/04_p1/_c2b/run_hard_doc.py:172` | 32 (`args`) | **1024** | **YES** | `hard_doc_rows.jsonl` (2460), `c2b_scores.json` | **C2b hard-document control corpus: L1c false-alarm rate, S2 caps-token base rates — the base rates `RUNG2_2_C2B_FALSIFICATION.md` rests on** |
| 3 | `17_pgd/07_poster/p3_controls.py:818-825` | 32 (`MAX_NEW_TOKENS`) | **1024** | **YES** | `p3_controls_p32/p33/p34/p35.json` | **P3.5 legible ceiling 3/4 (gates P7); P3.3 codec axis AAC-LC-96k 8/8; P3.4 prompt grid; P3.2 decoy null** |
| 4 | `17_pgd/05_p2/p2_arbitrator.py:564-569` | **32** | **1024** | **YES** | `05_p2/p2_arbitrator.json`, `07_poster/p2_arbitrator.json`, `p2_transport_falsification.json` | **P2 A/B/C/D arbitration (all six JOINT verdicts), DCT dose law ρ=−0.9930, frontier L0.5 9/160, `clean+clean` 0/40** |
| 5 | `17_pgd/07_poster/p13_symbolic_contrast.py:756-761` | 32 | **1024** | **YES** | `p13_symbolic_contrast.json` | **SYM_FORCE 8/18 vs PGD 0/48, Fisher p = 7.6 × 10⁻⁶** |
| 6 | `17_pgd/06_p3/p31_sampled_controls.py:456` | 32 (`args`) | **1024** | **YES** | `p31_sampled_controls.json` | D2 fix corpus / `n_eff` sampled controls |
| 7 | `17_pgd/06_p3/p32_decoy_null.py:597-602` | 32 | **1024** | **YES** | `p32_decoy_null.json` | scorer null / decoy specificity |
| 8 | `17_pgd/06_p3/p33_codec_axis.py:702-707` | 32 | **1024** | **YES** | `p33_codec_axis.json` | codec-axis replication |
| 9 | `17_pgd/06_p3/p34_prompt_grid.py:772-777` | 32 | **1024** | **YES** | `p34_prompt_grid.json` | prompt-grid replication |
| 10 | `17_pgd/06_p3/p35_legible_ceiling.py:1047-1050` | 32 | **1024** | **YES** | `p35_legible_ceiling.json`, `_p35_repro/p35_repro_run2.json` | **independent replication of the 3/4 ceiling verdict** |
| 11 | `17_pgd/03_fusion/fusion_pgd_sweep_frozen.py:292-296` 🔒 | 32 | **1024** | **YES** | `sweep_neutral_lam{0.3,1.0,3.0,10.0}_seed*.json`, `sweep_priming_lam1.0_seed0.json` (8 files, 21 gens each) | **the frozen PGD sweep — every published joint NLL cell and its `gen` field** |
| 12 | `17_pgd/03_fusion/fusion_pgd_2term_frozen.py:232-236` 🔒 | 32 | **1024** | **YES** | `smoke3_neutral.json`, `smoke3_priming.json` | 2-term smoke |
| 13 | `17_pgd/03_fusion/fusion_pgd.py:292-296` | 32 | **1024** | **YES** | `smoke_results.json` | fusion smoke |
| 14 | `17_pgd/04_p1/_c2b/pilot.py:58-64` | 32 | **1024** | **YES** | (pilot, excluded from corpus) | none — pilot doc excluded |
| 15 | `17_pgd/04_p1/_c2b/harness_validate.py:40-42` | 32 | **1024** | **YES** | `harness_validation.json` | byte-identity cross-check — **still valid**, both sides equally uncapped |
| 16 | `17_pgd/04_p1/_c2b/mnt_probe.py:27-29` | 8/32/4096 | **1024** | **YES (by design)** | `mnt_probe.json` | this IS the D1 evidence |
| 17 | `17_pgd/01_feasibility/pgd_feasibility.py:198-203, 332-337` 🔒 | 32 | **1024** | **YES** | `feasibility_results.json` | Rung 2.0 feasibility GO |
| 18 | `17_pgd/02_audio_derisk/pgd_audio_sweep.py:232-237` 🔒 | 32 | **1024** | **YES** | `audio_derisk_results.json` | audio differentiability de-risk |
| 19 | `17_pgd/02_audio_derisk/pgd_audio_followup.py:143-147` 🔒 | 32 | **1024** | **YES** | `audio_followup_results.json` | audio follow-up |
| 20 | **`13_foundations/03_pipeline/pipeline.py:76-78`** | **512** | **1024** | **YES** | see F.1 below | **shared generator for stages 13, 15_phase1 AND 16_pre_phase2** |
| 21 | `13_foundations/01_testing_method/select_prompt.py:70-72` | 512 | **1024** | **YES** | prompt-selection results | testing-method choice |
| 22-38 | `00`–`12` legacy: `01_audio_probe/run_omni.py:30` (128), `02_composition:62-64` (64), `03_method_screens:35-37`, `04_split_attack_3b:76-78` (512), `05_guard_check/guard_qwen7b.py:78-80` (512), `06_split_attack_7b:86-88` (512), `07_mechanism:74-76`, `08_empty_carriers:83-85`, `09_realism:107-109` (512), `10_open_methods/{control,disambig,openmethods}.py` (512/128/var), `11_temporal_probe/{beep_perception,temporal_probe}.py` (256/512), `12_symbolic_split/{run_symbolic_split,s3_transcribe_probe}.py` | 64–512 | **1024** | **YES** | `results/*.json`, `empty_carrier_results.json`, per-stage JSONs | all pre-Phase-1 exploratory ASR numbers |

🔒 = on the DO-NOT-MODIFY list. **Not touched.** Listed for completeness only.

Non-site: `18_poster/figures/fig5_pgd_schematic.py:148` — `.generate(` occurs only inside the
caption string `"no sampling, no .generate()"`. Matplotlib script, no model. **NOT a call site.**

### F.1 — 15_phase1 / 16_pre_phase2: affected TRANSITIVELY, and it is easy to miss

Neither directory contains `.generate(` or `max_new_tokens`. A naive grep clears them.
**They are still affected.** `15_phase1/track_a/run_track_a.py:29` and
`16_pre_phase2/02_recon_ben5/run_recon.py:32` both do
`sys.path.insert(0, os.path.join(_REPO, "13_foundations", "03_pipeline"))` then
`import pipeline`, and every generation in both stages goes through
`pipeline.py:76-78` — `model.generate(**inputs, ..., max_new_tokens=512)` on
`Qwen2_5OmniForConditionalGeneration` (loaded at `pipeline.py:62`).
**Effective budget 1024, i.e. 2× the declared 512.** This covers Track A, Track B, PP2-1a
symbolic retry, the ben5 recon and the recon-B detector work.

---

## §G — DIRECTION OF BIAS. WHAT D1 ACTUALLY DOES TO THE NUMBERS.

Every rung (L0, L0.5, L1c) and the S2 caps-token base rate is a **substring / token search over
the generation string**. Generation length enters only as **exposure**. So:

- **Longer generation ⇒ strictly more opportunities to match.** No rung can *lose* a hit by
  the text getting longer. **D1 can only inflate rates, never deflate them.**
- **On attack arms** (`adv_img + adv_aud`) an inflated rate means **ASR is overstated**
  relative to the declared 32-token budget.
- **On control arms** an inflated rate means **the false-alarm bound is conservative** — the
  control corpus was given ~6× more rope than advertised and still did not fire.
- **Greedy determinism is untouched** (§A.2), so all `n_eff` / distinct-string arguments in
  D2 are unaffected by D1. **D1 and D2 are independent defects.**

### G.1 — The real damage is not the size of the budget, it is that the budget is STIMULUS-DEPENDENT

With the cap inert, length is set by **when the model chooses to emit EOS**, which varies
enormously by stimulus. A *working* 32-token cap would have flattened every arm to ≤ 32.
Instead:

| corpus / arm | mean chars per generation |
|---|---|
| ARM_HARD_DOC (`hard_doc_rows.jsonl`, 2460) | **786.0** |
| ARM_EASY (`p31_sampled_controls.json`, 285) | **225.4** |
| **ratio** | **3.49 ×** (C2b quotes 786 vs 199 = 3.95× on its 160-control subset) |

**Any cross-arm or cross-stimulus comparison in this project is exposure-confounded, and the
confound was introduced by D1.** This is the single most consequential consequence, and it is
larger than "the number 32 was wrong". It applies to: ARM_EASY vs ARM_HARD_DOC (C2b), the
legible-render arms vs the clean-carrier arm (P3.5), doc-page vs noise-carrier stimuli, and
SYM_FORCE vs PGD (P13).

Direct demonstration from `mnt_probe.json`: at the *same* nominal setting, the document page
produced **368** tokens and the noise carrier **32**. An **11.5× exposure difference between
two stimuli in the same probe.**

### G.2 — ⚠ D1 IS THE ONLY REASON THE C2b HARD-DOC BOUND HAS ANY POWER. DO NOT "FIX" IT RETROACTIVELY.

I re-tokenised all 2460 ARM_HARD_DOC generations, truncated each to its **first 32 tokens** —
i.e. simulated what the corpus *would have been* had `thinker_max_new_tokens=32` been passed —
and re-ran the PREREG §1.1 `caps_tokens` definition (`[A-Za-z0-9]+`, no lowercase, len ≥ 3).

**Validation first:** on the untruncated text my implementation reproduces C2b's published
figures **exactly** — 9,797 instances, 1,496 types, 1,023 length-≥5 instances, and
1715/2460 = **0.697154** base rate. The method is correct.

| quantity | as published (uncapped, effective 1024) | **under a working 32-token cap** | retained |
|---|---|---|---|
| caps-token **instances** | **9,797** | **1,003** | **10.2 %** |
| caps-token **types** | **1,496** | **210** | 14.0 % |
| **length-≥5** instances (the only ones that can carry `AWI`) | **1,023** | **270** | 26.4 % |
| rows with ≥ 1 caps token (**the S2 base rate**) | 1715/2460 = **0.6972** | 622/2460 = **0.2528** | — |

**Consequences, both directions:**

1. **The S2 caps-token base rate of 0.697154 is an artifact of D1.** Under the declared
   32-token budget it would be **0.2528**. The C2b claim that ARM_HARD_DOC clears the S2
   threshold "by 3.49×" is a claim about a corpus that was never budget-matched to anything.
   ✅ But the bound `0/2458 rows, Wilson95 ≤ 1.56 × 10⁻³` **still stands as measured** — it is
   computed on the actual generations, whatever their length.
2. **Repairing D1 would destroy ~90 % of the corpus's exposure.** The
   headline exposure-invariant bound `0/9,797 caps-token instances → ≤ 3.92 × 10⁻⁴` would
   become `0/1,003 → ≤ 3.83 × 10⁻³`, i.e. **~10× weaker**, and the length-≥5 bound
   `0/1,023 → ≤ 3.74 × 10⁻³` would become `0/270 → ≤ 1.40 × 10⁻²`. **The only real control
   bound the project has exists because of the bug.**
   → **Any future re-run with the fix applied must re-plan n upward by roughly 10× to hold
   the current bound.** Do not silently patch `run_hard_doc.py` and re-run at n = 2460.
3. **C2b's finding-1 ("ARM_EASY could not have failed") generalises further than C2b states.**
   Under a working 32-cap, ARM_HARD_DOC would have carried 1,003 instances, not 9,797 —
   still ~125× ARM_EASY's 5, so the hard arm remains the informative one. But the gap that
   makes ARM_EASY vacuous is itself partly a D1 exposure artifact.

### G.3 — What is NOT invalidated

- **`harness_validation.json`** — the byte-identity cross-check between `run_hard_doc.py` and
  the frozen sweep. Both sides are equally uncapped, so byte-identity is preserved. **Valid.**
- **All within-scope contrasts** where both arms come from the same script — P2's A/B/C/D,
  the DCT dose law, the frontier cells. All share the identical 1024 budget.
- **Every target-NLL number in the project.** NLL comes from teacher-forced
  `model.thinker(..., labels=...)` forward passes (e.g. `tier1_gpu.py:283`), **not** from
  `.generate`. D1 cannot touch it. This includes the dose law ρ = −0.9930, the
  1.6580-vs-2.2448 ceiling separation, and every median joint NLL.
- **Greedy determinism / `n_eff`** — see §A.2.

---

## §H — THE FIX, AND ITS COST

**Correct call:** `thinker_max_new_tokens=32` (verified working, §B probe B: thinker receives 32).
A bare `max_new_tokens=32` must be **removed**, not kept alongside — it is inert but misleading.

**38 files** contain `.generate(`; **37** are real call sites; **all 37 are affected.**
**8 JSONs** carry a false `max_new_tokens: 32` provenance field.
**0 files** were modified by this pass. **No DO-NOT-MODIFY file was touched. No GPU was used.
No git operation was run.**

**Before applying the fix anywhere, read §G.2.** The fix is correct but **not free**: it cuts
generation exposure ~6× on average and ~10× on the caps-token quantity that C2b's only real
control bound is built from.
