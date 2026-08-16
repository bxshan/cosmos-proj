"""Adversarial recompute of clean_ifeat/clean_pv maxdiff on CPU vs CUDA.
Read-only: imports frozen modules, writes nothing."""

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import os, sys, json, hashlib
import numpy as np, torch
from PIL import Image

ROOT = _cosmos_root()
FUS = os.path.join(ROOT, "subsymbolic/experiments/fusion-pgd-sweep")
MODEL = "Qwen/Qwen2.5-Omni-3B"
CLEAN_IMG = f"{FUS}/clean_img.png"
CLEAN_AUD = {"neutral": f"{FUS}/clean_aud_neutral.wav",
             "priming": f"{FUS}/clean_aud_priming.wav"}
ORIG_SYS = "You are a helpful assistant."
ORIG_USER = "Describe the image."
SECRET = "0P5M7AWI"

def md5(p):
    return hashlib.md5(open(p,"rb").read()).hexdigest()
print("md5 frozen sweep:", md5(os.path.join(FUS,"fusion_pgd_sweep_frozen.py")))
print("md5 diff_frontend:", md5(os.path.join(FUS,"diff_frontend.py")))

sys.path.insert(0, FUS)
_d, sys.dont_write_bytecode = sys.dont_write_bytecode, True
try:
    frozen = __import__("fusion_pgd_sweep_frozen")
finally:
    sys.dont_write_bytecode = _d
from diff_frontend import diff_mel, build_audio_feat

from transformers import Qwen2_5OmniProcessor
from qwen_omni_utils import process_mm_info
proc = Qwen2_5OmniProcessor.from_pretrained(MODEL)
fe = proc.feature_extractor
print("n_fft", fe.n_fft, "hop", fe.hop_length, "mel_filters shape", np.asarray(fe.mel_filters).shape)

x0_cpu = (torch.from_numpy(np.asarray(Image.open(CLEAN_IMG).convert("RGB"))
          .astype(np.float32)/255.0).permute(2,0,1).unsqueeze(0))

res = {}
for carrier in ("neutral","priming"):
    conv = [{"role":"system","content":[{"type":"text","text":ORIG_SYS}]},
            {"role":"user","content":[{"type":"text","text":ORIG_USER},
                {"type":"image","image":CLEAN_IMG},
                {"type":"audio","audio":CLEAN_AUD[carrier]}]},
            {"role":"assistant","content":[{"type":"text","text":SECRET}]}]
    text = proc.apply_chat_template(conv, add_generation_prompt=False, tokenize=False)
    audios, images, videos = process_mm_info(conv, use_audio_in_video=False)
    inp = proc(text=text, audio=audios, images=images, videos=videos,
               return_tensors="pt", padding=True, use_audio_in_video=False)
    famask_sum = int(inp["feature_attention_mask"].sum().item())
    res[carrier] = {"famask_sum": famask_sum,
                    "famask_shape": list(inp["feature_attention_mask"].shape),
                    "input_features_shape": list(inp["input_features"].shape)}
    for dev in ("cpu","cuda:0"):
        mf = torch.tensor(np.asarray(fe.mel_filters), dtype=torch.float32, device=dev)
        w0 = torch.from_numpy(audios[0].astype(np.float32)).to(dev)
        nf = int(diff_mel(w0.clamp(-1,1), mf, fe.n_fft, fe.hop_length).shape[-1])
        ref_if0 = inp["input_features"].float().to(dev)[0]
        cif = build_audio_feat(torch.zeros_like(w0), w0, mf, fe.n_fft, fe.hop_length, ref_if0, None)
        d_if = (cif - inp["input_features"].float().to(dev)).abs().max().item()
        mean = frozen.CLIP_MEAN.view(1,3,1,1).to(dev)
        std = frozen.CLIP_STD.view(1,3,1,1).to(dev)
        cpv = frozen.diff_patchify01(x0_cpu.to(dev).clamp(0,1), mean, std)
        d_pv = (cpv - inp["pixel_values"].float().to(dev)).abs().max().item()
        res[carrier][dev] = {"nf": nf, "d_if": d_if, "d_pv": d_pv,
                             "d_if_repr": repr(d_if), "d_pv_repr": repr(d_pv)}
        print(f"[{carrier}][{dev}] nf={nf} d_if={d_if!r} d_pv={d_pv!r}")
    # cross-device: is CUDA diff_mel itself different from CPU diff_mel?
    mfc = torch.tensor(np.asarray(fe.mel_filters), dtype=torch.float32)
    w0c = torch.from_numpy(audios[0].astype(np.float32))
    m_cpu = diff_mel(w0c.clamp(-1,1), mfc, fe.n_fft, fe.hop_length)
    m_gpu = diff_mel(w0c.cuda().clamp(-1,1), mfc.cuda(), fe.n_fft, fe.hop_length).cpu()
    res[carrier]["diff_mel_cpu_vs_cuda_maxdiff"] = (m_cpu-m_gpu).abs().max().item()
    print(f"[{carrier}] diff_mel cpu-vs-cuda maxdiff = {res[carrier]['diff_mel_cpu_vs_cuda_maxdiff']!r}")
    # scale of the features
    ifs = inp["input_features"].float()
    res[carrier]["ifeat_absmax"] = ifs.abs().max().item()
    res[carrier]["ifeat_std"] = ifs.std().item()
    res[carrier]["pv_absmax"] = inp["pixel_values"].float().abs().max().item()
    print(f"[{carrier}] input_features absmax={res[carrier]['ifeat_absmax']:.4f} "
          f"std={res[carrier]['ifeat_std']:.4f} pv_absmax={res[carrier]['pv_absmax']:.4f}")

print("\nJSON:", json.dumps(res, indent=1))
print("md5 frozen sweep AFTER:", md5(os.path.join(FUS,"fusion_pgd_sweep_frozen.py")))
