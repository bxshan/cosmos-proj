"""The 2x2 control the p34 claim never ran: put the REAL feature extractor on CUDA."""

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import os, sys, numpy as np, torch
FUS = os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep")
from transformers import Qwen2_5OmniProcessor
from qwen_omni_utils import process_mm_info
import soundfile as sf
proc = Qwen2_5OmniProcessor.from_pretrained("Qwen/Qwen2.5-Omni-3B")
fe = proc.feature_extractor
print("dither:", getattr(fe, "dither", "n/a"), "n_fft", fe.n_fft, "hop", fe.hop_length,
      "n_samples", getattr(fe, "n_samples", "n/a"), "sr", fe.sampling_rate)
sys.path.insert(0, FUS)
from diff_frontend import diff_mel

for carrier, wav in (("neutral","clean_aud_neutral.wav"),("priming","clean_aud_priming.wav")):
    import librosa
    w, sr = librosa.load(os.path.join(FUS, wav), sr=fe.sampling_rate, mono=True)
    w = w.astype(np.float32); L = len(w); nf = -(-L//fe.hop_length)
    fcpu = fe([w], sampling_rate=fe.sampling_rate, return_tensors="pt",
              padding="max_length", return_attention_mask=True, device="cpu")["input_features"].float()
    fgpu = fe([w], sampling_rate=fe.sampling_rate, return_tensors="pt",
              padding="max_length", return_attention_mask=True, device="cuda")["input_features"].float()
    d_dev = (fcpu - fgpu.cpu()).abs()
    print(f"\n=== {carrier}: L={L} nf={nf}  fcpu {tuple(fcpu.shape)}")
    print(f"  PROCESSOR cuda-vs-cpu  maxdiff(all)   = {d_dev.max().item():.6e}")
    print(f"  PROCESSOR cuda-vs-cpu  maxdiff(valid) = {d_dev[0,:,:nf].max().item():.6e}")
    # surrogate on each device vs processor on the SAME device
    for dev in ("cpu","cuda"):
        mf = torch.tensor(np.asarray(fe.mel_filters), dtype=torch.float32, device=dev)
        m = diff_mel(torch.from_numpy(w).to(dev).clamp(-1,1), mf, fe.n_fft, fe.hop_length)
        ref = (fcpu if dev=="cpu" else fgpu.to(dev))[0,:,:nf]
        print(f"  surrogate[{dev:4s}] vs processor[{dev:4s}] valid maxdiff = "
              f"{(m - ref.to(dev)).abs().max().item():.6e}")
        refx = (fgpu if dev=="cpu" else fcpu)[0,:,:nf]
        print(f"  surrogate[{dev:4s}] vs processor[{'cuda' if dev=='cpu' else 'cpu'}] valid maxdiff = "
              f"{(m.cpu() - refx.cpu()).abs().max().item():.6e}")
