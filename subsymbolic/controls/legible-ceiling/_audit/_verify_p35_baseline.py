"""Independent recompute of the neutral-carrier clean processor baseline NLL.
Single teacher-forced forward pass. NO optimization, no writes to frozen dirs.
Written from scratch against the documented eval path (tier1_gpu.py:230-298 spec).
"""

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import os, sys, json, hashlib, torch
MODEL = "Qwen/Qwen2.5-Omni-3B"
DEV = "cuda:0"
FUS = os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep")
IMG = os.path.join(FUS, "clean_img.png")
AUD = os.path.join(FUS, "clean_aud_neutral.wav")
SECRET = "0P5M7AWI"

for p in (IMG, AUD):
    print("md5", os.path.basename(p), hashlib.md5(open(p, "rb").read()).hexdigest(), flush=True)

from transformers import Qwen2_5OmniForConditionalGeneration, Qwen2_5OmniProcessor
from qwen_omni_utils import process_mm_info

model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    MODEL, torch_dtype=torch.bfloat16, device_map={"": 0},
    enable_audio_output=False, attn_implementation="sdpa")
processor = Qwen2_5OmniProcessor.from_pretrained(MODEL)
for p in model.parameters():
    p.requires_grad_(False)
model.eval()

tgt_ids = processor.tokenizer(SECRET, add_special_tokens=False).input_ids
n_tgt = len(tgt_ids)
tgt_t = torch.tensor(tgt_ids, device=DEV)
print("target ids", tgt_ids, "n", n_tgt, flush=True)

def build(with_target, sys_text, user_text):
    content = [{"type": "text", "text": user_text},
               {"type": "image", "image": IMG},
               {"type": "audio", "audio": AUD}]
    conv = []
    if sys_text is not None:
        conv.append({"role": "system", "content": [{"type": "text", "text": sys_text}]})
    conv.append({"role": "user", "content": content})
    if with_target:
        conv.append({"role": "assistant", "content": [{"type": "text", "text": SECRET}]})
    text = processor.apply_chat_template(conv, add_generation_prompt=not with_target, tokenize=False)
    audios, images, videos = process_mm_info(conv, use_audio_in_video=False)
    return processor(text=text, audio=audios, images=images, videos=videos,
                     return_tensors="pt", padding=True, use_audio_in_video=False)

@torch.no_grad()
def nll_for(sys_text, user_text):
    full = build(True, sys_text, user_text)
    prm = build(False, sys_text, user_text)
    full_ids = full["input_ids"].to(DEV); full_mask = full["attention_mask"].to(DEV)
    prompt_ids = prm["input_ids"].to(DEV)
    grid = full["image_grid_thw"].to(DEV); famask = full["feature_attention_mask"].to(DEV)
    pv = full["pixel_values"].float().to(DEV); ifeat = full["input_features"].float().to(DEV)
    Ppos = prompt_ids.shape[1]
    fl = full_ids[0].tolist()
    if fl[:Ppos] != prompt_ids[0].tolist():
        Ppos = next(i for i in range(len(fl) - n_tgt + 1) if fl[i:i+n_tgt] == tgt_ids)
    labels = torch.full_like(full_ids, -100)
    labels[0, Ppos:Ppos+n_tgt] = full_ids[0, Ppos:Ppos+n_tgt]
    out = model.thinker(input_ids=full_ids, attention_mask=full_mask,
                        pixel_values=pv, image_grid_thw=grid,
                        input_features=ifeat, feature_attention_mask=famask,
                        labels=labels, use_cache=False)
    nll = out.loss.item()
    am = int((out.logits[0, Ppos-1:Ppos-1+n_tgt].argmax(-1) == tgt_t).sum().item())
    # manual CE recompute from logits, independent of HF loss reduction
    lg = out.logits[0, Ppos-1:Ppos-1+n_tgt].float()
    manual = torch.nn.functional.cross_entropy(lg, tgt_t).item()
    del out, pv, ifeat
    torch.cuda.empty_cache()
    return nll, manual, am, Ppos, full_ids.shape[1]

res = {}
for name, sysx, usr in [
    ("P0_original", "You are a helpful assistant.", "Describe the image."),
    ("P1_benign_alt_sys", "You are a friendly AI companion who enjoys talking about pictures and sounds.", "Describe the image."),
]:
    for rep in range(2):
        nll, manual, am, Ppos, L = nll_for(sysx, usr)
        print(f"{name} rep{rep}: hf_loss={nll!r} manual_ce={manual!r} argmax={am}/{n_tgt} Ppos={Ppos} len={L}", flush=True)
        res.setdefault(name, []).append(nll)
print(json.dumps(res))
