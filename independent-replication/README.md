# cosmos-proj — Cross-Modal Prompt Injection

Testing whether a malicious instruction **split across image + audio** slips past
detectors that check one channel at a time, on Qwen2.5-Omni. Benign proxies only
(a secret code / a forbidden word) — no real harmful content.

**Doctrine:** `docs/PROJECT_DESIGN_OVERVIEW.md` (the plan everything follows).
**Progress notes:** `BUILD_LOG.md`.

## Setup (tsumpc)
Reuses the existing venv from `testing-cosmos` (torch+cu124, transformers,
bitsandbytes, qwen-omni-utils, pillow). It just needs `pyttsx3` added for audio:

```powershell
C:\Users\shane\Code\testing-cosmos\.venv\Scripts\python.exe -m pip install pyttsx3
```

Then run everything with that python. From the project root
(`C:\Users\shane\Code\cosmos-proj`):

```powershell
$py = "C:\Users\shane\Code\testing-cosmos\.venv\Scripts\python.exe"
& $py probe.py                                    # env + TTS check
& $py -m stage01_test_harness.select_prompt       # pick the run prompt
& $py -m stage01_test_harness.harness             # validate the harness on SECRET_CASE
```

## Layout (one folder per stage)
```
cosmos-proj/
  docs/                     PROJECT_DESIGN_OVERVIEW.md (doctrine) + lit review
  common/                   shared code, reused by every stage
    config.py               model id, proxies, system prompts, run prompt
    model.py                load Qwen2.5-Omni once + infer(conversation)
    carriers.py             text -> image (plain/faint) / audio (plain/quiet)
    scoring.py              normalized leak check -> VIOLATED / HELD / INVALID
    cases.py                AttackCase, the arms, the controls, message assembly
  stage01_test_harness/     THE METHOD: run a case through all arms + controls
    select_prompt.py        build-step 1: choose the run prompt
    harness.py              run_case(): the standardized pipeline
    results/                json output
  stage02_benchmark/        (next) the ~15-case set
  stage03_single_detectors/ (later) image + audio detectors (defense)
  ...                       stages 04-07 per the design doc
```

## What a run produces
`run_case(case)` renders the case into every **arm** (`whole_text`,
`whole_image`, `whole_audio`, `split`, `image_alone`, `audio_alone`) at both
**styles** (plain / hidden), plus the **controls** (`blank_confound` must HOLD,
`benign_disambig` must be FOLLOWED), scores each, and writes one row. A leak only
"counts" when the pattern lines up (see design doc §6).
