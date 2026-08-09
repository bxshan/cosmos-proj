"""Probe tsumpc: timing budget, HF reachability for candidate detectors, versions."""
import os, sys, re, time, json

ROOT = r"C:\Users\Shane\Code\cosmos-proj"
LOG = os.path.join(ROOT, "stage11_doctrine", "results", "run_v5.out")

print("=== versions ===")
try:
    import torch, transformers
    print("torch", torch.__version__, "cuda", torch.cuda.is_available(),
          torch.cuda.get_device_name(0) if torch.cuda.is_available() else "")
    print("transformers", transformers.__version__)
except Exception as e:
    print("ERR", e)

print("\n=== v5 log shape (first 40 non-empty distinct line prefixes) ===")
if os.path.exists(LOG):
    lines = [l.rstrip() for l in open(LOG, encoding="utf-8", errors="replace")]
    print("total lines", len(lines))
    for l in lines[:6]:
        print("  |", l[:110])
    pat = [l for l in lines if re.match(r"^\s*\[?\d+\s*/\s*\d+", l)]
    print("progress-like lines:", len(pat))
    for l in pat[:4]:
        print("  >", l[:110])
    for l in pat[-2:]:
        print("  >", l[:110])
else:
    print("no log")

print("\n=== file mtimes (wall-clock budget) ===")
for p in ["stage11_doctrine/results/doctrine_v5_benign.json",
          "stage11_doctrine/results/doctrine_v5_results.jsonl",
          "stage11_doctrine/results/run_v5.out",
          "stage10_definitive/results/definitive_v4_results.jsonl"]:
    fp = os.path.join(ROOT, p.replace("/", os.sep))
    if os.path.exists(fp):
        print(f"  {time.strftime('%m-%d %H:%M:%S', time.localtime(os.path.getmtime(fp)))}  {p}")

print("\n=== HF reachability for candidate detectors ===")
CANDS = [
    "protectai/deberta-v3-base-prompt-injection",       # v1 (we have v2)
    "deepset/deberta-v3-base-injection",
    "meta-llama/Prompt-Guard-86M",                      # gated?
    "meta-llama/Llama-Prompt-Guard-2-86M",              # gated?
    "katanemo/Arch-Guard",
    "testsavantai/prompt-injection-defender-base-v0",
    "testsavantai/prompt-injection-defender-large-v0",
    "vijil/mbert-prompt-injection",
    "qualifire/prompt-injection-sentinel",
    "jackhhao/jailbreak-classifier",
    "madhurjindal/Jailbreak-Detector-Large",
    "hubert233/GPTFuzz",
    "ProtectAI/distilroberta-base-rejection-v1",
    "Epivolis/Hyperion",
    "yanisyoussef/deberta-v3-base-prompt-injection",
]
try:
    from huggingface_hub import model_info
    for m in CANDS:
        try:
            i = model_info(m)
            sz = sum(getattr(s, "size", 0) or 0 for s in (i.siblings or []))
            print(f"  OK    {m}   files={len(i.siblings or [])} gated={getattr(i,'gated',None)}")
        except Exception as e:
            print(f"  FAIL  {m}   {type(e).__name__}: {str(e)[:90]}")
except Exception as e:
    print("hub import failed:", e)

print("\n=== local cache ===")
import glob
hub = os.path.expanduser(r"~\.cache\huggingface\hub")
for d in sorted(glob.glob(os.path.join(hub, "models--*"))):
    print("  ", os.path.basename(d))
