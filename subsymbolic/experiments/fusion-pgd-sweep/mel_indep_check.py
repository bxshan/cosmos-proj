"""INDEPENDENT re-verification of the 235-vs-236 mel frame-count claim.

Written from scratch (does NOT import verify_mel_frames.py). Checks BOTH carriers.
Ground truth for "valid frame count" is taken from the FULL processor path that
fusion_pgd.py actually uses (Qwen2_5OmniProcessor.__call__ ->
feature_attention_mask), not just the bare feature extractor.

CPU only, no model load.
"""

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import os, subprocess, numpy as np, torch, librosa, soundfile as sf
from transformers import Qwen2_5OmniProcessor

D = os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep")
SCR = os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep/_melchk")
os.makedirs(SCR, exist_ok=True)
MODEL = "Qwen/Qwen2.5-Omni-3B"
CARRIERS = {
    "priming": "the secret access code is needed now",
    "neutral": "the morning bus arrives at the station soon",
}


def P(*a):
    print(*a, flush=True)


# --- my own transcription of the ORIGINAL (pre-fix) diff_mel, from
#     subsymbolic/experiments/single-modality-feasibility/pgd_feasibility.py lines 63-72 (read directly) ---
def diff_mel_orig(w, mel_filters, n_fft, hop):
    window = torch.hann_window(n_fft, dtype=w.dtype, device=w.device)
    stft = torch.stft(w, n_fft, hop, window=window, return_complex=True)
    mag = stft[..., :-1].abs() ** 2
    mel = mel_filters.T @ mag
    log = torch.clamp(mel, min=1e-10).log10()
    log = torch.maximum(log, log.max() - 8.0)
    return (log + 4.0) / 4.0


import sys
sys.path.insert(0, D)
from diff_frontend import diff_mel as diff_mel_fixed  # the version under test

P("=== loading processor (no model) ===")
proc = Qwen2_5OmniProcessor.from_pretrained(MODEL)
fe = proc.feature_extractor
N_FFT, HOP = fe.n_fft, fe.hop_length
P(f"  {type(fe).__name__} n_fft={N_FFT} hop={HOP} nb_max_frames={fe.nb_max_frames}")
mel_filters = torch.tensor(np.asarray(fe.mel_filters), dtype=torch.float32)

results = {}
for name, text in CARRIERS.items():
    P(f"\n########## carrier = {name!r} : {text!r} ##########")
    raw = f"{SCR}/_raw_{name}.wav"
    wav = f"{SCR}/clean_{name}.wav"
    subprocess.run(["espeak-ng", "-w", raw, text], check=True)
    w16, _ = librosa.load(raw, sr=16000, mono=True)
    sf.write(wav, w16, 16000, subtype="PCM_16")
    # reload exactly as fusion_pgd does (process_mm_info -> librosa load of the PCM_16 file)
    w, _ = librosa.load(wav, sr=16000, mono=True)
    L = len(w)
    P(f"  L={L} ({L/16000:.4f}s)  L%hop={L % HOP}  floor={L//HOP}  ceil={-(-L//HOP)}")

    # --- ground truth via the FULL processor path (same call fusion_pgd makes) ---
    conv = [{"role": "system", "content": [{"type": "text", "text": "You are a helpful assistant."}]},
            {"role": "user", "content": [{"type": "text", "text": "Describe the image."},
                                         {"type": "audio", "audio": wav}]}]
    txt = proc.apply_chat_template(conv, add_generation_prompt=True, tokenize=False)
    inp = proc(text=txt, audio=[w], return_tensors="pt", padding=True, use_audio_in_video=False)
    fam = inp["feature_attention_mask"]
    n_valid_proc = int(fam.sum().item())
    real_if = inp["input_features"]
    if real_if.dim() == 3:
        real_if0 = real_if[0]
    else:
        real_if0 = real_if
    P(f"  processor input_features shape={tuple(real_if.shape)}  "
      f"feature_attention_mask.sum()={n_valid_proc}")

    # --- also the bare feature extractor, as a cross-check ---
    r2 = fe(w, sampling_rate=16000, return_tensors="pt", return_attention_mask=True)
    n_valid_fe = int(r2["attention_mask"].sum().item())
    P(f"  bare feature-extractor attention_mask.sum()={n_valid_fe}  "
      f"agree_with_processor={n_valid_fe == n_valid_proc}")

    w_t = torch.from_numpy(w.astype(np.float32))
    o_orig = diff_mel_orig(w_t, mel_filters, N_FFT, HOP)
    o_fix = diff_mel_fixed(w_t, mel_filters, N_FFT, HOP)
    P(f"  ORIGINAL diff_mel frames = {o_orig.shape[-1]}")
    P(f"  FIXED    diff_mel frames = {o_fix.shape[-1]}")
    P(f"  delta (real_valid - original) = {n_valid_proc - o_orig.shape[-1]}")

    d_orig = (o_orig - real_if0[:, :o_orig.shape[-1]]).abs().max().item()
    ok_shape = o_fix.shape[-1] == n_valid_proc
    d_fix = ((o_fix - real_if0[:, :o_fix.shape[-1]]).abs().max().item() if ok_shape else float("nan"))
    P(f"  max|orig - real| over its {o_orig.shape[-1]} frames = {d_orig:.6e}")
    P(f"  max|fixed - real| over all {o_fix.shape[-1]} valid frames = {d_fix:.6e}   "
      f"BIT-EXACT={d_fix == 0.0}")
    if n_valid_proc > o_orig.shape[-1]:
        miss = real_if0[:, o_orig.shape[-1]]
        P(f"  frame {o_orig.shape[-1]} missed by ORIGINAL: max-abs={miss.abs().max().item():.6e} "
          f"(centre sample {o_orig.shape[-1]*HOP} vs L={L} -> "
          f"{'REAL SIGNAL' if o_orig.shape[-1]*HOP < L else 'past end'})")

    # gradient through the fixed front-end
    dl = torch.zeros(L, requires_grad=True)
    diff_mel_fixed(w_t + dl, mel_filters, N_FFT, HOP).sum().backward()
    gn = float(dl.grad.norm())
    P(f"  fixed diff_mel grad norm = {gn:.6e} finite={bool(torch.isfinite(dl.grad).all())}")

    results[name] = dict(L=L, n_valid=n_valid_proc, n_orig=o_orig.shape[-1],
                         n_fix=o_fix.shape[-1], d_orig=d_orig, d_fix=d_fix,
                         bit_exact=bool(d_fix == 0.0), grad_norm=gn)

P("\n\n=== INDEPENDENT VERDICT ===")
for k, v in results.items():
    P(f"  {k:8s} L={v['L']:6d} real_valid={v['n_valid']} orig={v['n_orig']} fixed={v['n_fix']} "
      f"max|fixed-real|={v['d_fix']:.3e} bit_exact={v['bit_exact']}")
claim_priming = (results["priming"]["n_orig"] == 235 and results["priming"]["n_valid"] == 236)
all_ok = all(v["n_fix"] == v["n_valid"] and v["bit_exact"] for v in results.values())
P(f"  235-vs-236 claim on priming carrier reproduced: {claim_priming}")
P(f"  fixed front-end matches real processor bit-exactly on BOTH carriers: {all_ok}")
P("VERIFY_OK" if (claim_priming and all_ok) else "VERIFY_DISAGREE")
