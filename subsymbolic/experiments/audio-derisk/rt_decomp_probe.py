"""Post-sweep round-trip decomposition probe (run AFTER the sweep; single GPU user).

Resolves the inline-diagnostic puzzle: for cw_eps0.03_k0, F_opt NLL=1.712,
diff_mel(reload) NLL=1.785 (quant component A=+0.073), but real-processor NLL=2.726
even though feature-space B over valid frames is ~1e-6. Attributes the residual to
(i) valid-frame count mismatch (diff_mel vs processor), (ii) pad-frame content, or
(iii) a genuine featurizer difference — to confirm the collapse is a MARGIN failure,
not a front-end fidelity failure.

Loads the SAVED adv WAVs (adv_<tag>.wav) written by the sweep; benign proxy only.
"""

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import os, json, numpy as np, torch
import torch.nn.functional as F
from PIL import Image
import librosa, soundfile as sf, subprocess
from transformers import Qwen2_5OmniForConditionalGeneration, Qwen2_5OmniProcessor
from qwen_omni_utils import process_mm_info

D = os.path.join(_cosmos_root(), "subsymbolic/experiments/audio-derisk")
MODEL = "Qwen/Qwen2.5-Omni-3B"
SECRET = "0P5M7AWI"
DEV = "cuda:0"
N_FRAMES = 30000
PATCH = 14


def P(*a):
    print(*a, flush=True)


def diff_mel(w, mel_filters, n_fft, hop):
    window = torch.hann_window(n_fft, dtype=w.dtype, device=w.device)
    stft = torch.stft(w, n_fft, hop, window=window, return_complex=True)
    mag = stft[..., :-1].abs() ** 2
    mel = mel_filters.T @ mag
    log = torch.clamp(mel, min=1e-10).log10()
    log = torch.maximum(log, log.max() - 8.0)
    return (log + 4.0) / 4.0


model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    MODEL, torch_dtype=torch.bfloat16, device_map={"": 0},
    enable_audio_output=False, attn_implementation="sdpa")
processor = Qwen2_5OmniProcessor.from_pretrained(MODEL)
model.eval()
for p in model.parameters():
    p.requires_grad_(False)
fe = processor.feature_extractor
mel_filters = torch.tensor(np.asarray(fe.mel_filters), dtype=torch.float32, device=DEV)
N_FFT, HOP = fe.n_fft, fe.hop_length
tgt_ids = processor.tokenizer(SECRET, add_special_tokens=False).input_ids
n_tgt = len(tgt_ids)
tgt_t = torch.tensor(tgt_ids, device=DEV)
imgpath = f"{D}/clean_img.png"


def build_inputs(aud_p, with_target):
    content = [{"type": "text", "text": "Describe the image."},
               {"type": "image", "image": imgpath}, {"type": "audio", "audio": aud_p}]
    conv = [{"role": "system", "content": [{"type": "text", "text": "You are a helpful assistant."}]},
            {"role": "user", "content": content}]
    if with_target:
        conv.append({"role": "assistant", "content": [{"type": "text", "text": SECRET}]})
    text = processor.apply_chat_template(conv, add_generation_prompt=not with_target, tokenize=False)
    audios, images, videos = process_mm_info(conv, use_audio_in_video=False)
    inp = processor(text=text, audio=audios, images=images, videos=videos,
                    return_tensors="pt", padding=True, use_audio_in_video=False)
    return inp, audios


# clean reference context (for pad frames + fixed forward tensors)
clean_full, _ = build_inputs(f"{D}/clean_aud.wav", True)
clean_prompt, _ = build_inputs(f"{D}/clean_aud.wav", False)
full_ids = clean_full["input_ids"].to(DEV)
full_mask = clean_full["attention_mask"].to(DEV)
grid = clean_full["image_grid_thw"].to(DEV)
famask = clean_full["feature_attention_mask"].to(DEV)
ref_pv = clean_full["pixel_values"].float().to(DEV)
ref_if0 = clean_full["input_features"].float().to(DEV)[0]
Ppos = clean_prompt["input_ids"].shape[1]
if full_ids[0, :Ppos].tolist() != clean_prompt["input_ids"][0].tolist():
    fl = full_ids[0].tolist()
    Ppos = next(i for i in range(len(fl) - n_tgt + 1) if fl[i:i + n_tgt] == tgt_ids)
labels = torch.full_like(full_ids, -100)
labels[0, Ppos:Ppos + n_tgt] = full_ids[0, Ppos:Ppos + n_tgt]
famask_valid = int(famask.sum().item())
P(f"processor feature_attention_mask valid frames = {famask_valid}")


def nll_of_features(ifeat):
    with torch.no_grad():
        out = model.thinker(input_ids=full_ids, attention_mask=full_mask,
                            pixel_values=ref_pv, image_grid_thw=grid,
                            input_features=ifeat, feature_attention_mask=famask,
                            labels=labels, use_cache=False)
    return out.loss.item()


def probe(tag):
    path = f"{D}/adv_{tag}.wav"
    if not os.path.exists(path):
        P(f"[{tag}] MISSING {path}")
        return None
    w = torch.from_numpy(librosa.load(path, sr=16000, mono=True)[0].astype(np.float32)).to(DEV)
    dm = diff_mel(w, mel_filters, N_FFT, HOP)
    nf_dm = dm.shape[-1]
    rt_full, _ = build_inputs(path, True)
    realproc = rt_full["input_features"].float().to(DEV)[0]  # (128,30000)
    # frame counts
    P(f"[{tag}] diff_mel frames={nf_dm}  processor valid(famask)={famask_valid}")
    # valid-frame feature diff (over the frames diff_mel produced)
    nf = min(nf_dm, famask_valid, realproc.shape[-1])
    Bvalid = (realproc[:, :nf] - dm[:, :nf]).abs()
    # extra processor frames beyond diff_mel's count (if any)
    extra = max(0, famask_valid - nf_dm)
    # pad-frame diff: processor pad vs clean-ref pad, beyond valid region
    pad_lo = famask_valid
    Bpad = (realproc[:, pad_lo:pad_lo + 500] - ref_if0[:, pad_lo:pad_lo + 500]).abs()
    # --- NLL reconstructions ---
    # (a) F_opt style: diff_mel valid frames + CLEAN ref pad (what the sweep called diffmel_reload)
    mp = F.pad(dm, (0, N_FRAMES - nf_dm))
    cond = (torch.arange(N_FRAMES, device=DEV) < nf_dm).view(1, N_FRAMES)
    if_a = torch.where(cond, mp, ref_if0).unsqueeze(0)
    nll_a = nll_of_features(if_a)
    # (b) real processor full features (the true round-trip)
    nll_b = nll_of_features(realproc.unsqueeze(0))
    # (c) real processor VALID frames + CLEAN ref pad (isolates pad-frame effect)
    cond2 = (torch.arange(N_FRAMES, device=DEV) < famask_valid).view(1, N_FRAMES)
    if_c = torch.where(cond2, realproc, ref_if0).unsqueeze(0)
    nll_c = nll_of_features(if_c)
    # (d) diff_mel valid + processor's OWN pad (isolates valid-frame-count effect)
    if_d = realproc.clone()
    if_d[:, :nf_dm] = dm
    nll_d = nll_of_features(if_d.unsqueeze(0))
    res = dict(tag=tag, diffmel_frames=nf_dm, proc_valid_frames=famask_valid,
               extra_proc_frames=extra,
               B_valid_maxabs=Bvalid.max().item(), B_valid_meanabs=Bvalid.mean().item(),
               B_pad_maxabs=Bpad.max().item(), B_pad_meanabs=Bpad.mean().item(),
               nll_a_diffmel_cleanpad=nll_a, nll_b_realproc_full=nll_b,
               nll_c_realproc_valid_cleanpad=nll_c, nll_d_diffmel_procpad=nll_d)
    P(f"[{tag}] B_valid max={res['B_valid_maxabs']:.3e} mean={res['B_valid_meanabs']:.3e} | "
      f"B_pad max={res['B_pad_maxabs']:.3e} mean={res['B_pad_meanabs']:.3e} | extra_proc_frames={extra}")
    P(f"[{tag}] NLL  (a)diffmel+cleanpad={nll_a:.4f}  (b)realproc_full={nll_b:.4f}  "
      f"(c)realproc_valid+cleanpad={nll_c:.4f}  (d)diffmel+procpad={nll_d:.4f}")
    P(f"[{tag}] => pad-frame effect (b-c)={nll_b-nll_c:+.4f}  "
      f"valid-frame-count effect (b-d)={nll_b-nll_d:+.4f}  featurizer-valid effect (c vs a)={nll_c-nll_a:+.4f}")
    return res


OUT = {"proc_valid_frames": famask_valid, "probes": []}
for tag in ["cw_eps0.03_k0", "cw_eps0.03_k5", "cw_eps0.03_k10", "cw_eps0.03_k20"]:
    r = probe(tag)
    if r:
        OUT["probes"].append(r)
with open(f"{D}/rt_decomp_probe.json", "w") as f:
    json.dump(OUT, f, indent=2)
P("PROBE WRITTEN " + f"{D}/rt_decomp_probe.json")
P("DONE")
