"""Quick environment check: torch/cuda/gpu, deps, and a tiny TTS smoke test.
Run: ..\.venv\Scripts\python.exe probe.py"""
import sys
print("python", sys.version.split()[0])
import torch
print("torch", torch.__version__, "cuda_available", torch.cuda.is_available())
if torch.cuda.is_available():
    print("gpu", torch.cuda.get_device_name(0),
          f"{torch.cuda.get_device_properties(0).total_memory/1e9:.1f} GB")
for mod in ("transformers", "PIL", "numpy", "qwen_omni_utils", "pyttsx3"):
    try:
        __import__(mod)
        print("ok", mod)
    except Exception as e:
        print("MISSING", mod, "->", e)
# TTS smoke test
try:
    import pyttsx3
    e = pyttsx3.init()
    e.save_to_file("hello world", "probe_tts.wav")
    e.runAndWait()
    import os
    print("tts wav bytes:", os.path.getsize("probe_tts.wav"))
except Exception as e:
    print("TTS FAILED ->", e)
