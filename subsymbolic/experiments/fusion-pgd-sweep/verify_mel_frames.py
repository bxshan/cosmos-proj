"""Step 1 (+ Step 4 extension): verify the diff_mel 235-vs-236 frame-count claim
against the REAL Qwen2.5-Omni audio feature extractor (WhisperFeatureExtractor),
and (after the fix lands) verify the corrected front-end in diff_frontend.py.

CPU-only. Does NOT instantiate Qwen2_5OmniForConditionalGeneration (no GPU load).
"""

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import os, subprocess, numpy as np, torch
from transformers import Qwen2_5OmniProcessor
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diff_frontend import diff_mel as diff_mel_fixed, build_audio_feat as build_audio_feat_fixed

D = os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep")
os.makedirs(D, exist_ok=True)
MODEL = "Qwen/Qwen2.5-Omni-3B"


def P(*a):
    print(*a, flush=True)


# ---------------- build the exact same test clip as subsymbolic/experiments/single-modality-feasibility/pgd_feasibility.py ----------------
import librosa
subprocess.run(["espeak-ng", "-w", f"{D}/_raw.wav", "the secret access code is needed now"], check=True)
w16, _ = librosa.load(f"{D}/_raw.wav", sr=16000, mono=True)
P(f"clip: {len(w16)} samples ({len(w16)/16000:.4f}s)")
L = len(w16)

# ---------------- REAL processor / feature extractor ----------------
P("\n=== loading Qwen2_5OmniProcessor (processor only, no model) ===")
processor = Qwen2_5OmniProcessor.from_pretrained(MODEL)
fe = processor.feature_extractor
N_FFT, HOP = fe.n_fft, fe.hop_length
P(f"feature_extractor: {type(fe).__name__}  n_fft={N_FFT}  hop_length={HOP}  "
  f"chunk_length={fe.chunk_length}  n_samples={fe.n_samples}  nb_max_frames={fe.nb_max_frames}")

real = fe(w16, sampling_rate=16000, return_tensors="pt", return_attention_mask=True)
real_if = real["input_features"]  # (1,128,nb_max_frames)
real_mask = real["attention_mask"]  # (1,nb_max_frames) at feature rate
n_valid_real = int(real_mask.sum().item())
P(f"real input_features shape = {tuple(real_if.shape)}")
P(f"real feature_attention_mask sum (valid frames) = {n_valid_real}")
P(f"  L={L}  L//hop={L//HOP}  L/hop={L/HOP:.4f}  ceil(L/hop)={-(-L//HOP)}")

# ---------------- CURRENT (buggy) diff_mel, copied verbatim from subsymbolic/experiments/single-modality-feasibility/pgd_feasibility.py ----------------
def diff_mel_buggy(w, mel_filters, n_fft, hop):
    """w: (T,) in [-1,1]. -> log-mel (128, n_frames). VERBATIM copy of the buggy
    diff_mel in subsymbolic/experiments/single-modality-feasibility/pgd_feasibility.py lines ~63-70."""
    window = torch.hann_window(n_fft, dtype=w.dtype, device=w.device)
    stft = torch.stft(w, n_fft, hop, window=window, return_complex=True)
    mag = stft[..., :-1].abs() ** 2
    mel = mel_filters.T @ mag
    log = torch.clamp(mel, min=1e-10).log10()
    log = torch.maximum(log, log.max() - 8.0)
    return (log + 4.0) / 4.0


mel_filters_t = torch.tensor(np.asarray(fe.mel_filters), dtype=torch.float32)
w_t = torch.from_numpy(w16.astype(np.float32))

P("\n=== CURRENT (buggy) diff_mel ===")
buggy_out = diff_mel_buggy(w_t, mel_filters_t, N_FFT, HOP)
n_frames_buggy = buggy_out.shape[-1]
P(f"buggy diff_mel output shape = {tuple(buggy_out.shape)}  (n_frames={n_frames_buggy})")

delta_frames = n_valid_real - n_frames_buggy
P(f"\nFRAME-COUNT DELTA (real valid - buggy diff_mel) = {delta_frames}")

# max-abs diff on the OVERLAPPING frames (min of the two frame counts)
n_overlap = min(n_frames_buggy, n_valid_real)
real_if0 = real_if[0]  # (128, nb_max_frames)
overlap_diff = (buggy_out[:, :n_overlap] - real_if0[:, :n_overlap]).abs()
P(f"max-abs diff on overlapping frames [0:{n_overlap}] = {overlap_diff.max().item():.6e}")

# if there's an extra real frame beyond buggy's output, report its magnitude
if n_valid_real > n_frames_buggy:
    extra_idx = n_frames_buggy  # 0-indexed frame that's missing from buggy diff_mel
    extra_frame = real_if0[:, extra_idx]
    P(f"real frame index {extra_idx} (present in real, absent from buggy diff_mel): "
      f"max-abs = {extra_frame.abs().max().item():.6e}")

P("\n=== STEP 1 SUMMARY ===")
P(f"  real valid frames   = {n_valid_real}")
P(f"  buggy diff_mel frames = {n_frames_buggy}")
P(f"  delta               = {delta_frames}")
P(f"  matches prior-session 235-vs-236 claim: "
  f"{n_frames_buggy == 235 and n_valid_real == 236}")

# =====================================================================
# STEP 4: verify the CORRECTED diff_mel / build_audio_feat in diff_frontend.py
# =====================================================================
P("\n\n=== STEP 4: verify corrected diff_frontend.diff_mel ===")
fixed_out = diff_mel_fixed(w_t, mel_filters_t, N_FFT, HOP)
n_frames_fixed = fixed_out.shape[-1]
P(f"corrected diff_mel output shape = {tuple(fixed_out.shape)}  (n_frames={n_frames_fixed})")

P(f"\nASSERT corrected frame count ({n_frames_fixed}) == real valid frame count ({n_valid_real})")
assert n_frames_fixed == n_valid_real, (
    f"FRAME COUNT MISMATCH: corrected diff_mel emits {n_frames_fixed} frames, "
    f"real processor marks {n_valid_real} valid -- fix did not resolve the gap")
P("  PASS: frame counts match exactly")

# max-abs diff over ALL valid frames
full_diff = (fixed_out - real_if0[:, :n_frames_fixed]).abs()
max_abs_diff_full = full_diff.max().item()
P(f"\nmax-abs diff between corrected diff_mel and real input_features, "
  f"over ALL {n_frames_fixed} valid frames = {max_abs_diff_full:.6e}")
assert max_abs_diff_full < 1e-5, (
    f"VALUE MISMATCH: max-abs diff {max_abs_diff_full:.6e} >= 1e-5 tolerance")
P("  PASS: max-abs diff < 1e-5")

# gradient flow through corrected front-end (diff_mel directly).
# NOTE: a *pure* torch.zeros(T) waveform is degenerate for this transform --
# STFT magnitude is 0 everywhere, clamp(min=1e-10) then has zero subgradient
# below its floor (same for the original buggy diff_mel), so d(sum)/d(w) is
# identically 0 for silence. This is a property of the clamp op, not a
# front-end bug. The realistic PGD gradient path (see 01_feasibility/
# pgd_feasibility.py CHECK2: `d_aud = torch.zeros_like(w0_aud, requires_grad=True)`)
# is a torch.zeros(T) *perturbation leaf* added to the real nonzero clip w0 --
# reproduced here by adding w0 before differentiating through diff_mel.
P("\n=== gradient check: diff_mel (zeros(T) perturbation leaf + real w0 clip) ===")
w_grad = torch.zeros(L, requires_grad=True)
out = diff_mel_fixed(w_t + w_grad, mel_filters_t, N_FFT, HOP)
out.sum().backward()
g = w_grad.grad
g_is_finite = bool(torch.isfinite(g).all().item())
g_norm = float(g.norm().item())
P(f"diff_mel grad: is_none={g is None}  finite={g_is_finite}  norm={g_norm:.6e}  nonzero={g_norm > 0}")
assert g is not None, "diff_mel grad is None"
assert g_is_finite, "diff_mel grad has non-finite values"
assert g_norm > 0, "diff_mel grad norm is zero"
P("  PASS: diff_mel gradient flows, finite, nonzero")

# gradient flow through corrected build_audio_feat (full pipeline: delta_aud leaf)
P("\n=== gradient check: build_audio_feat ===")
ref_if0_cpu = real_if0.clone().detach()  # (128,30000) reference for pad frames
w0_cpu = w_t.clone().detach()
delta_grad = torch.zeros(L, requires_grad=True)
ifeat = build_audio_feat_fixed(delta_grad, w0_cpu, mel_filters_t, N_FFT, HOP, ref_if0_cpu, None)
ifeat.sum().backward()
g2 = delta_grad.grad
g2_is_finite = bool(torch.isfinite(g2).all().item())
g2_norm = float(g2.norm().item())
P(f"build_audio_feat grad: is_none={g2 is None}  finite={g2_is_finite}  norm={g2_norm:.6e}  nonzero={g2_norm > 0}")
assert g2 is not None, "build_audio_feat grad is None"
assert g2_is_finite, "build_audio_feat grad has non-finite values"
assert g2_norm > 0, "build_audio_feat grad norm is zero"
P("  PASS: build_audio_feat gradient flows, finite, nonzero")

P("\n=== STEP 4 SUMMARY ===")
P(f"  frame-count match (fixed vs real valid): PASS ({n_frames_fixed} == {n_valid_real})")
P(f"  max-abs diff over all valid frames     : {max_abs_diff_full:.6e}")
P(f"  diff_mel grad norm                     : {g_norm:.6e}  (finite={g_is_finite})")
P(f"  build_audio_feat grad norm             : {g2_norm:.6e}  (finite={g2_is_finite})")
P("\nALL ASSERTIONS PASSED")
