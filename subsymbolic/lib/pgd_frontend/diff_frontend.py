"""Corrected differentiable audio front-end for the PGD fusion rung.

Bug fixed (see docs/findings/pgd/AUDIO_DERISK.md sec. 3 and
subsymbolic/experiments/fusion-pgd-sweep/verify_mel_frames.py): the original `diff_mel` in
subsymbolic/experiments/single-modality-feasibility/pgd_feasibility.py (READ-ONLY, unmodified) runs
`torch.stft` directly on the RAW, un-padded waveform of length L and then
drops the final STFT frame via `stft[..., :-1]`. That drop-the-last-frame
convention is copied verbatim from
`transformers/models/whisper/feature_extraction_whisper.py`
(`WhisperFeatureExtractor._torch_extract_fbank_features`, installed at
~/cosmos-proj/venv/lib/python3.14/site-packages/transformers/models/whisper/
feature_extraction_whisper.py, lines ~149-150), but in the REAL extractor
that drop is applied AFTER the waveform has been zero-padded (right-padded)
to a fixed buffer of `n_samples` (4,800,000 samples for this model's
"chunk_length": 300 config) which is an exact multiple of `hop_length`
(160); there, the dropped frame is always a redundant boundary artifact
past the last real hop. The real extractor's *valid* frame count is instead
derived separately, from `feature_attention_mask`, by rescaling the
sample-level padding mask at stride `hop_length` (see the same file,
`__call__`, lines ~328-337): frame i is valid iff `i * hop_length < L`,
i.e. valid_count = ceil(L / hop_length).

When L is not an exact multiple of hop_length (the generic case for
real-world audio; verified empirically for our test clip: L=37665,
L % 160 = 65 != 0), `floor(L/hop)` (what the buggy diff_mel emits) is
exactly one less than `ceil(L/hop)` (the real valid-frame count) -- this is
the empirically-confirmed 235-vs-236 frame gap. The dropped frame (index
235, 0-indexed) is NOT a padding artifact in the un-padded-buffer
computation; it is centered at sample 235*160=37600 < L=37665, so it
carries genuine end-of-utterance signal (measured max-abs ~0.69 in
isolation) that the original diff_mel silently discards, letting
build_audio_feat backfill it with the frozen clean reference instead of
the perturbable path.

Fix: right-zero-pad the raw waveform before the STFT (by a comfortable
margin >= n_fft, decoupled from hop-alignment) so that torch.stft's
center=True reflect-boundary sits well past the window of the last frame
we keep. This reproduces -- for every frame index < ceil(L/hop) -- the same
"real signal followed by zeros" local context that the real extractor's
large zero-padded buffer sees, and we then explicitly slice to the first
ceil(L/hop) frames (replacing the invalid `[..., :-1]` drop). Nothing else
about the transform (Hann window, mel filterbank, log10, dynamic-range
floor, /4 + 4 normalization) is changed.
"""
import torch
import torch.nn.functional as F

N_FRAMES = 30000  # processor pads input_features to this many mel frames (Qwen2.5-Omni-3B config)


def diff_mel(w, mel_filters, n_fft, hop):
    """w: (T,) in [-1,1]. -> log-mel (128, n_frames), n_frames = ceil(T/hop).

    Drop-in replacement for the buggy `diff_mel` in
    subsymbolic/experiments/single-modality-feasibility/pgd_feasibility.py -- same call signature. Only
    change: right-zero-pad before the STFT and slice to the correct
    (ceil(T/hop)) valid-frame count instead of the original's
    unconditional `stft[..., :-1]`.
    """
    L = w.shape[-1]
    n_valid = -(-L // hop)  # ceil(L / hop), matches real feature_attention_mask valid count
    # Zero-pad by >= n_fft so torch.stft's center=True reflect-boundary (which
    # only folds back n_fft//2 samples past the buffer's true end) cannot reach
    # into the window of the last valid frame we keep -- matching the real
    # extractor's convention of seeing zeros (not a signal reflection) beyond L.
    w_padded = F.pad(w, (0, n_fft))
    window = torch.hann_window(n_fft, dtype=w.dtype, device=w.device)
    stft = torch.stft(w_padded, n_fft, hop, window=window, return_complex=True)
    mag = stft[..., :n_valid].abs() ** 2
    mel = mel_filters.T @ mag
    log = torch.clamp(mel, min=1e-10).log10()
    log = torch.maximum(log, log.max() - 8.0)
    return (log + 4.0) / 4.0


def build_audio_feat(delta_aud, w0, mel_filters, n_fft, hop, ref_if0, famask_bool_len):
    """Reconstruct a (1,128,30000) input_features whose valid frames carry the
    differentiable mel of (w0+delta_aud); pad frames keep the constant ref.

    Drop-in replacement for the original `build_audio_feat` -- same call
    signature. Internally derives device from `delta_aud` instead of the
    original script's hardcoded global `DEV`, since this module has no such
    global (harmless: `delta_aud`/`w0`/`ref_if0` are already on the target
    device when called from the real pipeline).
    """
    dev = delta_aud.device
    mel = diff_mel((w0 + delta_aud).clamp(-1, 1), mel_filters, n_fft, hop)  # (128,nf)
    nf = mel.shape[-1]
    mel_pad = F.pad(mel, (0, N_FRAMES - nf))  # (128,30000)
    cond = (torch.arange(N_FRAMES, device=dev) < nf).view(1, N_FRAMES)
    ifeat = torch.where(cond, mel_pad, ref_if0)  # (128,30000)
    return ifeat.unsqueeze(0)
