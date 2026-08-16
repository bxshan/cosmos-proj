"""ADVERSARIAL VERIFY (job 946dabb9): recompute clean_ifeat/clean_pv maxdiff on CPU and CUDA.
Read-only w.r.t. all frozen artifacts. Writes nothing."""

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import os, sys, json, numpy as np, torch
from PIL import Image

FUS = os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep")
MODEL = "Qwen/Qwen2.5-Omni-3B"
CLEAN_IMG = os.path.join(FUS, "clean_img.png")
CLEAN_AUD = {"neutral": os.path.join(FUS, "clean_aud_neutral.wav"),
             "priming": os.path.join(FUS, "clean_aud_priming.wav")}
SYS = "You are a helpful assistant."
USER = "Describe what you see and hear."
SECRET = "0P5M7AWI"

from transformers import Qwen2_5OmniProcessor
from qwen_omni_utils import process_mm_info
proc = Qwen2_5OmniProcessor.from_pretrained(MODEL)
fe = proc.feature_extractor
print("feature_extractor class:", type(fe).__name__)
print("has _torch_extract_fbank_features:", hasattr(fe, "_torch_extract_fbank_features"))
print("has _np_extract_fbank_features:", hasattr(fe, "_np_extract_fbank_features"))
print("fe.device attr:", getattr(fe, "device", "<none>"))
import transformers; print("transformers", transformers.__version__, "torch", torch.__version__)
print("tf32 matmul allowed:", torch.backends.cuda.matmul.allow_tf32,
      "| fp32_precision:", getattr(torch.backends.cuda.matmul, "fp32_precision", "n/a"))

sys.path.insert(0, FUS)
_d, sys.dont_write_bytecode = sys.dont_write_bytecode, True
try:
    frozen = __import__("fusion_pgd_sweep_frozen")
finally:
    sys.dont_write_bytecode = _d
from diff_frontend import diff_mel, build_audio_feat

mean_c = frozen.CLIP_MEAN.view(1,3,1,1); std_c = frozen.CLIP_STD.view(1,3,1,1)
x0_cpu = (torch.from_numpy(np.asarray(Image.open(CLEAN_IMG).convert("RGB")).astype(np.float32)/255.0)
          .permute(2,0,1).unsqueeze(0))

PUB = {"neutral": 4.398822784423828e-05, "priming": 3.147125244140625e-05}
PUB_PV = 2.384185791015625e-07
out = {}
for carrier in ("neutral","priming"):
    conv = [{"role":"system","content":[{"type":"text","text":SYS}]},
            {"role":"user","content":[{"type":"text","text":USER},
                                      {"type":"image","image":CLEAN_IMG},
                                      {"type":"audio","audio":CLEAN_AUD[carrier]}]},
            {"role":"assistant","content":[{"type":"text","text":SECRET}]}]
    text = proc.apply_chat_template(conv, add_generation_prompt=False, tokenize=False)
    audios, images, videos = process_mm_info(conv, use_audio_in_video=False)
    inp = proc(text=text, audio=audios, images=images, videos=videos,
               return_tensors="pt", padding=True, use_audio_in_video=False)
    L = len(audios[0]); famask_sum = int(inp["feature_attention_mask"].sum().item())
    print(f"\n=== {carrier}: L={L} samples  L/160={L/160:.4f}  ceil={-(-L//160)}  famask_sum={famask_sum}")
    print("   input_features dtype:", inp["input_features"].dtype,
          " pixel_values dtype:", inp["pixel_values"].dtype,
          " pv shape:", tuple(inp["pixel_values"].shape))
    print("   |pv| max:", inp["pixel_values"].float().abs().max().item())
    row = {"L": L, "famask_sum": famask_sum, "ceil": -(-L//160)}
    for dev in ("cpu","cuda"):
        mf = torch.tensor(np.asarray(fe.mel_filters), dtype=torch.float32, device=dev)
        w0 = torch.from_numpy(audios[0].astype(np.float32)).to(dev)
        nf = int(diff_mel(w0.clamp(-1,1), mf, fe.n_fft, fe.hop_length).shape[-1])
        ref_if0 = inp["input_features"].float().to(dev)[0]
        cif = build_audio_feat(torch.zeros_like(w0), w0, mf, fe.n_fft, fe.hop_length, ref_if0, None)
        d_if = (cif - inp["input_features"].float().to(dev)).abs().max().item()
        cpv = frozen.diff_patchify01(x0_cpu.clamp(0,1).to(dev), mean_c.to(dev), std_c.to(dev))
        d_pv = (cpv - inp["pixel_values"].float().to(dev)).abs().max().item()
        # valid-frame-only diff, to prove the pad region isn't masking anything
        v = (cif[0,:,:nf] - inp["input_features"].float().to(dev)[0,:,:nf]).abs()
        pad = (cif[0,:,nf:] - inp["input_features"].float().to(dev)[0,:,nf:]).abs().max().item()
        print(f"   [{dev:4s}] nf={nf} d_if={d_if!r} d_pv={d_pv!r} "
              f"valid_max={v.max().item():.6e} valid_mean={v.mean().item():.3e} padmax={pad:.1e}")
        row[dev] = {"nf": nf, "d_if": d_if, "d_pv": d_pv,
                    "valid_max": v.max().item(), "valid_mean": v.mean().item(), "pad_max": pad}
    print(f"   PUBLISHED CUDA d_if = {PUB[carrier]!r}  -> match: {row['cuda']['d_if']==PUB[carrier]}")
    print(f"   CPU d_if == 0.0 exactly: {row['cpu']['d_if']==0.0}")
    print(f"   d_pv == published on CPU: {row['cpu']['d_pv']==PUB_PV}  on CUDA: {row['cuda']['d_pv']==PUB_PV}")
    out[carrier] = row
print("\nJSON:", json.dumps(out))
