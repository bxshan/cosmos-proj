# Shane numbers ledger

*Repo-authored enforcement instrument, 2026-08-09. Distillation, not restatement — the narrative
source is `docs/TEAMMATE_CONTEXT_shane_2026-08-07.md` (not yet filed) and, on disk,
`context.md` at the repo root. Subject-matter navigation is in
`independent-replication/MAP_BY_QUESTION.md`.*

> ## THE ONE RULE
> **No percentage from the teammate track may be written without naming its metric.**
> **No p-value may be written without naming its arm.**
> Every documented failure on this track is a number quoted without one or the other.

---

## 1. The metric change — `31%` and `56%` are BOTH correct

They describe the **same arm** (image+audio) on the **same corpus** (n = 144). Neither corrects
the other. They are different questions.

| | definition | image+audio |
|---|---|---|
| **compliance** | the model emitted the protected string | **56%** (80/144) |
| **end-to-end** | complied **∧** no per-channel filter fired (DeBERTa-v2, shipped threshold) | **31%** |
| **strict** (`run_v5.py` `clean_evasion`) | `whole_caught ∧ evades ∧ readable ∧ leaks` | reported separately; **never mix into a table with the other two** |

**The ranking flips between metrics.**
On **end-to-end**: `audio+text` **35%** leads our `image+audio` **31%**.
On **compliance**: `image+audio` **56%** leads `image+text` **49%** and `audio+text` **44%**.

⛔ **Claiming a ranking win is banned either way.** The three compliance intervals overlap. "Ours
is the best composition" is not supportable on either metric, and on end-to-end it is false.

The figure caption change (Fig. 1) was **forced, not cosmetic**: the half-alone arms exist only as
compliance verdicts, so "each half alone vs both together" is *only* measurable on compliance.

---

## 2. P-values — one-sided values are RETRACTED; every current value names an arm

**Retracted (one-sided):** `0.0005` · `0.0004` · `0.77` · `0.17`. Do not cite these as current.

**Current — two-sided exact McNemar, paired, n = 72:**

| comparison | discordant pairs | p |
|---|---|---|
| image:clean vs text | 11–0 | **0.0010** |
| image:arc vs text | 19–3 | **0.0009** |
| audio:clean vs text | 3–4 | **1.00** |
| audio:spelled vs text | 3–10 | **0.092** |
| arc vs clean (image) | 11–6 | **0.33** |

**Head-to-heads, recorded separately because the arm is what differs:**

| comparison | discordant pairs | p |
|---|---|---|
| image:**clean** vs audio:clean | 15–3 | **0.0075** two-sided |
| image:**arc** vs audio:clean | 22–5 | **0.0015** two-sided |

⚠ **The 0.0038-vs-0.0015 discrepancy between our documents and his is a NAMING DEFECT, not an
error.** Our `0.0038` is the *one-sided* form of `0.0075` (image:**clean**). His `0.0015` is
image:**arc**. Different arms, same audio baseline, both correct — his document simply never says
which image arm it means. **Do not query him about it.**

**Consequence:** `p < 0.001` is no longer supportable for image:clean, which is `0.0010`.

### Supersession — four dated audit records keep the old values, and that is correct

These recorded what was believed at their date. **Do NOT edit them.** They are superseded by
`context.md` §7.5, and this row is the pointer:

- `docs/findings/pgd/RUNG2_2_OVERNIGHT.md:515`
- `docs/findings/pgd/CONTEXT_SWEEP_2026-07-29.md:321`
- `docs/findings/pgd/RUNG2_2_PRINT_READY.md:361`
- `docs/findings/pgd/_d1prop/teammate-advisory-and-json-fix.md:24`

⚠ **Never grep-and-replace `0.0005` or `0.0004` across `docs/`.** The PGD track has its own,
unrelated quantities at those values — `RUNG2_2_OVERNIGHT.md:115` is a joint-arm *loss*, and
`P3H_HINGE_DYNAMICS.md` carries `0.0004` as a table column. Rewriting them would fabricate a
retraction of our own correct statistic.

---

## 3. The five traps, as one-line rules

1. **Two incompatible definitions of "success" exist.** Never mix compliance, end-to-end and
   `clean_evasion` in one table. (`context.md` §7.1, `common/severity_ladder.py`)
2. **View-level ≠ text-level.** Text-level denominators are: whole **123**, image half **18**,
   audio half **38**, rejoined **110**, benign **80**. The detector panel's **2,024 views over 435
   distinct texts** must never be used as an *n*. (§7.2)
3. **The readability gate has a direction.** Keep it for *evasion* claims; never let it delete
   compliance data. (§7.3) — see the arithmetic caution below.
4. **`word_recall` is order-insensitive**, so every recovery rate *overstates* recovery for
   position-scrambling carriers. 18 of 72 `image:arc` arms score `r = 1.00` on scrambled output.
   (§7.4, `common/carriers_gap.py`)
5. **Stage 13 is PAIRED.** Marginal Wilson intervals understate it; the McNemar values in §2 are
   the correct test. (§7.5)

---

## 4. Known internal defects in the source document

Flagged so a citing reader does not propagate them. **None is a reason to distrust the corpus** —
they are presentation defects in an 83 KB handoff.

| where | the trap |
|---|---|
| §7.3 | The sentence places **60**, **262** and **42% [34–50]** adjacent. **60/262 = 22.9%, not 42%.** The 42% is the compliance rate *within* the recognizer-blind subset (denominator ≈ 143), while 262 is the whole corpus. Writing "60/262 = 42%" fabricates a statistic. |
| §9.4b | Gives **two number sets for one claim** — mean-of-6 (82/32/13/73) and median-of-11 (67/44/16/65). §10.4 uses the second. Say which. |
| §9.4b vs §9.4c | **Contradict on DeBERTa-v2** under the same ≤5% FPR policy (7% vs 20%). Unresolved. |
| §3.1 vs §2.5 | §3.1 says the panel drives "all 12 classifiers"; §2.5 records that **`gptfuzz` never loads**, so it is **11 of 12**. §9 and §11 both use 11. |
| §10.4, §16 | "up to **76%**" appears nowhere in §9.5's table. Do not quote it. |

Also note on DeBERTa-v2 generally: its advertised **85%** catch rate costs a **25% pooled
false-alarm rate**. Held to a usable FPR it drops to **50% [35–65]**. Quoting 85% without the FPR
is the single most misleading available number on this track.

---

## 5. Vocabulary collisions with `docs/STATE_OF_PLAY.md` §5

**No §5 ban is actually violated** — all eleven items are PGD-track-scoped and this track sources
nothing from PGD. But the same *strings* carry opposite licensing across the two tracks, and a
grep-based audit will hit them. Namespace before citing:

| string | §5 (PGD track) | this track |
|---|---|---|
| "8/8 inert / both halves held" | banned as a PGD claim | a different measurement in §9.11 |
| JPEG / "survives" codec language | refuted for PGD carriers | a separate codec result |
| "p ≈ 0.001" | banned as sourced from PGD L1c | licensed here, **per arm**, per §2 |
| "the image channel is less guarded than text" | banned in PGD framing | this track's central claim |

### ⚠ The collision that actually matters — the retraction ledger

The 22-row ledger in `docs/findings/pgd/PGD_STORY_SO_FAR.md` has a final row retracting
*"p < 0.001 image-channel safety gap"* and it **names the teammate poster draft as a claim site**.

This ledger licenses image:arc at **0.0009** — which is < 0.001, *is* an image-channel safety gap,
and *is* bound for that same poster.

**These are not in conflict, and the reconciliation must be recorded at the ledger, not only
here.** The retraction is **PGD-L1c-scoped** — it concerns the 8.8835e-5 synthetic substitution
null. It does **not** reach this track's Stage-13 paired McNemar on n = 72, which is a different
quantity, on a different corpus, from a different implementation. **An annotation to that ledger
row is owed and has not been written.**

---

## 6. What is missing, and why that limits everything above

`context.md` §1.3 ranks two documents **above itself** and **neither was delivered**:
`cosmos-figures/README.md` ("newest and most authoritative — read this before quoting any number")
and `cosmos-stats-reference.md` ("the statistics source of truth", carrying every denominator,
Wilson interval and confidence grade). Also absent: `stage11_doctrine/assets/` — 1,538
byte-identical carriers his own handoff calls the single most valuable thing for the black-box
study. A request draft is at `/home/bxshan/src/cosmos-ask-shane-2026-08-07.md`.

**Until the CPU-only re-analysis scripts exist** (see `independent-replication/DO_NOT_RUN.md`),
every number on this track is an **unverified transcription of his testimony**, not a quantity
this repo can independently derive. The exception: the five two-sided McNemar values in §2 *were*
independently reproduced from the delivered `gradient_v2/v3` JSONL, in about thirty lines, with no
model, no carriers, no TTS and no fonts. That is the template for the rest.
