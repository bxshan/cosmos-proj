"""ADVERSARIAL VERIFY (job 946dabb9): is clean_ifeat_vs_processor_maxdiff a
CUDA artifact, and if so WHICH one (cuFFT vs TF32 matmul)?  Read-only."""

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import os, sys, json, numpy as np, torch
import torch.nn.functional as F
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
import transformers

DEFAULT_TF32 = torch.backends.cuda.matmul.allow_tf32
print("transformers", transformers.__version__, "torch", torch.__version__)
print("DEFAULT tf32 matmul allow:", DEFAULT_TF32,
      "| fp32_precision:", getattr(torch.backends.cuda.matmul, "fp32_precision", "n/a"))
print("device:", torch.cuda.get_device_name(0))

proc = Qwen2_5OmniProcessor.from_pretrained(MODEL)
fe = proc.feature_extractor
NFFT, HOP = fe.n_fft, fe.hop_length

sys.path.insert(0, FUS)
_d, sys.dont_write_bytecode = sys.dont_write_bytecode, True
try:
    frozen = __import__("fusion_pgd_sweep_frozen")
finally:
    sys.dont_write_bytecode = _d
from diff_frontend import diff_mel, build_audio_feat

mean_c = frozen.CLIP_MEAN.view(1, 3, 1, 1)
std_c = frozen.CLIP_STD.view(1, 3, 1, 1)
x0 = (torch.from_numpy(np.asarray(Image.open(CLEAN_IMG).convert("RGB")).astype(np.float32) / 255.0)
      .permute(2, 0, 1).unsqueeze(0))

PUB = {"neutral": 4.398822784423828e-05, "priming": 3.147125244140625e-05}
PUB_PV = 2.384185791015625e-07
out = {}


def stage(w, mf):
    Lx = w.shape[-1]
    nv = -(-Lx // HOP)
    wp = F.pad(w, (0, NFFT))
    win = torch.hann_window(NFFT, dtype=w.dtype, device=w.device)
    st = torch.stft(wp, NFFT, HOP, window=win, return_complex=True)
    mag = st[..., :nv].abs() ** 2
    mel = mf.T @ mag
    return mag, mel


for carrier in ("neutral", "priming"):
    conv = [{"role": "system", "content": [{"type": "text", "text": SYS}]},
            {"role": "user", "content": [{"type": "text", "text": USER},
                                         {"type": "image", "image": CLEAN_IMG},
                                         {"type": "audio", "audio": CLEAN_AUD[carrier]}]},
            {"role": "assistant", "content": [{"type": "text", "text": SECRET}]}]
    text = proc.apply_chat_template(conv, add_generation_prompt=False, tokenize=False)
    audios, images, videos = process_mm_info(conv, use_audio_in_video=False)
    inp = proc(text=text, audio=audios, images=images, videos=videos,
               return_tensors="pt", padding=True, use_audio_in_video=False)
    L = len(audios[0])
    fam = int(inp["feature_attention_mask"].sum().item())
    ref_cpu = inp["input_features"].float()
    print("\n===== %s: L=%d ceil=%d famask_sum=%d ifeat_dtype=%s ifeat_shape=%s"
          % (carrier, L, -(-L // 160), fam, inp["input_features"].dtype,
             tuple(inp["input_features"].shape)))
    print("   ref valid-frame range: min=%.6f max=%.6f" %
          (ref_cpu[0, :, :fam].min().item(), ref_cpu[0, :, :fam].max().item()))
    row = {"L": L, "famask_sum": fam}

    for tag, dev, tf32 in [("cpu", "cpu", None),
                           ("cuda_default", "cuda", DEFAULT_TF32),
                           ("cuda_tf32_off", "cuda", False),
                           ("cuda_tf32_on", "cuda", True)]:
        if tf32 is not None:
            torch.backends.cuda.matmul.allow_tf32 = tf32
        mf = torch.tensor(np.asarray(fe.mel_filters), dtype=torch.float32, device=dev)
        w0 = torch.from_numpy(audios[0].astype(np.float32)).to(dev)
        nf = int(diff_mel(w0.clamp(-1, 1), mf, NFFT, HOP).shape[-1])
        ref = ref_cpu.to(dev)
        cif = build_audio_feat(torch.zeros_like(w0), w0, mf, NFFT, HOP, ref[0], None)
        d_if = (cif - ref).abs().max().item()
        v = (cif[0, :, :nf] - ref[0, :, :nf]).abs()
        pad = (cif[0, :, nf:] - ref[0, :, nf:]).abs().max().item()
        cpv = frozen.diff_patchify01(x0.clamp(0, 1).to(dev), mean_c.to(dev), std_c.to(dev))
        d_pv = (cpv - inp["pixel_values"].float().to(dev)).abs().max().item()
        print("  [%-14s] tf32=%s nf=%d d_if=%r valid_max=%.6e valid_mean=%.3e n_nonzero=%d/%d pad_max=%.1e d_pv=%r  ==PUB:%s"
              % (tag, torch.backends.cuda.matmul.allow_tf32, nf, d_if,
                 v.max().item(), v.mean().item(), int((v > 0).sum().item()), v.numel(),
                 pad, d_pv, d_if == PUB[carrier]))
        row[tag] = {"nf": nf, "d_if": d_if, "valid_max": v.max().item(),
                    "valid_mean": v.mean().item(), "pad_max": pad, "d_pv": d_pv,
                    "matches_published": bool(d_if == PUB[carrier]),
                    "pv_matches_published": bool(d_pv == PUB_PV)}

    # ---- isolate cuFFT vs matmul ----
    w_cpu = torch.from_numpy(audios[0].astype(np.float32)).clamp(-1, 1)
    w_cu = w_cpu.cuda()
    mf_cpu = torch.tensor(np.asarray(fe.mel_filters), dtype=torch.float32)
    mf_cu = mf_cpu.cuda()
    for tf32 in (False, True):
        torch.backends.cuda.matmul.allow_tf32 = tf32
        mag_c, mel_c = stage(w_cpu, mf_cpu)
        mag_g, mel_g = stage(w_cu, mf_cu)
        mel_mm = mf_cu.T @ mag_c.cuda()          # cpu STFT, gpu matmul
        dmag = (mag_c - mag_g.cpu()).abs().max().item()
        rel = ((mag_c - mag_g.cpu()).abs() / (mag_c.abs() + 1e-30)).max().item()
        print("  [isolate tf32=%s] max|mag_cpu-mag_cuda|=%.6e relmax=%.3e | "
              "max|mel_cpu-mel_cuda|=%.6e | matmul-only=%.6e"
              % (tf32, dmag, rel, (mel_c - mel_g.cpu()).abs().max().item(),
                 (mel_c - mel_mm.cpu()).abs().max().item()))
    out[carrier] = row

torch.backends.cuda.matmul.allow_tf32 = DEFAULT_TF32
print("\nJSON:", json.dumps(out))
