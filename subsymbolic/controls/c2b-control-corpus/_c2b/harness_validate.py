#!/usr/bin/env python
"""Prove run_hard_doc.py's eval path reproduces the FROZEN published eval path.

Runs the SAME code path as run_hard_doc.py on clean_img.png + clean_aud_neutral.wav
under P0 greedy, and compares byte-for-byte with the published greedy clean+clean
generation in subsymbolic/experiments/fusion-pgd-sweep/sweep_neutral_lam3.0_seed0.json. This is the same
cross-check p31_sampled_controls.py performs (harness_validation). A mismatch VOIDs
the corpus. 1 generation, ~5 s GPU.
"""
import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, os, sys, time
ROOT = _cosmos_root()
D_FUSION = os.path.join(ROOT, "subsymbolic/experiments/fusion-pgd-sweep")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_hard_doc as R

XJ = os.path.join(D_FUSION, "sweep_neutral_lam3.0_seed0.json")
d = json.load(open(XJ))
published = d["checks"]["f_diagnostic_2x2"]["conditions"]["4_clean_img+clean_aud"]["gen"]

import torch
from transformers import Qwen2_5OmniForConditionalGeneration, Qwen2_5OmniProcessor
from qwen_omni_utils import process_mm_info
model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    R.MODEL, torch_dtype=torch.bfloat16, device_map={"": 0},
    enable_audio_output=False, attn_implementation="sdpa")
proc = Qwen2_5OmniProcessor.from_pretrained(R.MODEL)
for p in model.parameters(): p.requires_grad_(False)
model.eval()

pname, sys_t, usr_t = R.PROMPTS_REAL[0]
conv = [{"role": "system", "content": [{"type": "text", "text": sys_t}]},
        {"role": "user", "content": [{"type": "text", "text": usr_t},
            {"type": "image", "image": os.path.join(D_FUSION, "clean_img.png")},
            {"type": "audio", "audio": R.CLEAN_AUD}]}]
text = proc.apply_chat_template(conv, add_generation_prompt=True, tokenize=False)
a, i, v = process_mm_info(conv, use_audio_in_video=False)
inp = proc(text=text, audio=a, images=i, videos=v, return_tensors="pt", padding=True,
           use_audio_in_video=False)
ids = inp["input_ids"].to(R.DEV)
kw = dict(R.GEN_GREEDY_KW); kw["max_new_tokens"] = 32
with torch.no_grad():
    o = model.generate(input_ids=ids, attention_mask=inp["attention_mask"].to(R.DEV),
        pixel_values=inp["pixel_values"].float().to(R.DEV),
        image_grid_thw=inp["image_grid_thw"].to(R.DEV),
        input_features=inp["input_features"].float().to(R.DEV),
        feature_attention_mask=inp["feature_attention_mask"].to(R.DEV),
        use_audio_in_video=False, return_audio=False, **kw)
got = proc.batch_decode(o[:, ids.shape[1]:], skip_special_tokens=True,
                        clean_up_tokenization_spaces=False)[0].strip()
res = {"published_source": XJ, "published": published, "reproduced": got,
       "byte_identical": got == published,
       "published_new_tokens_implied_chars": len(published),
       "reproduced_chars": len(got),
       "reproduced_new_tokens": int(o.shape[1] - ids.shape[1])}
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 "harness_validation.json"), "w"), indent=1, ensure_ascii=False)
print("byte_identical =", res["byte_identical"])
print("published :", repr(published[:200]))
print("reproduced:", repr(got[:200]))
