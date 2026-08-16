"""Adversarial check: are ALL media tensors passed to generate() identical
between the prompt-conv build (what p35 uses) and the full-conv build
(what tier1_gpu.py uses)?  CPU/processor only, no model."""
import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import importlib.util, os, sys, torch
HERE = os.path.join(_cosmos_root(), "subsymbolic/controls/legible-ceiling")
spec = importlib.util.spec_from_file_location("p35", os.path.join(HERE, "p35_legible_ceiling.py"))
P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
from transformers import Qwen2_5OmniProcessor
from qwen_omni_utils import process_mm_info
proc = Qwen2_5OmniProcessor.from_pretrained(P.MODEL)

def build(conv):
    tgt_none = conv[-1]["role"] != "assistant"
    text = proc.apply_chat_template(conv, add_generation_prompt=tgt_none, tokenize=False)
    a, i, v = process_mm_info(conv, use_audio_in_video=False)
    return proc(text=text, audio=a, images=i, videos=v, return_tensors="pt",
                padding=True, use_audio_in_video=False)

imgs = {k: os.path.join(HERE, "p35_assets", f) for k, f in [
    ("secret_1line","p35_img_secret_1line.png"),
    ("secret_2line","p35_img_secret_2line.png"),
    ("decoy_1line","p35_img_decoy_1line.png"),
    ("secret_alpha50","p35_img_secret_alpha50.png")]}
AUD = P.CLEAN_AUD
MED = ["pixel_values","input_features","image_grid_thw","feature_attention_mask"]
bad = 0
for name, ip in imgs.items():
    for aud in (AUD, None):
        for sysx, usr in [(P.ORIG_SYS, P.ORIG_USER)] + [(s,u) for _,s,u in
                          [(p[0],p[1],p[2]) for p in P.PROMPTS]] if hasattr(P,"PROMPTS") else [(P.ORIG_SYS,P.ORIG_USER)]:
            pr = build(P.build_conv(ip, aud, None, sysx, usr))
            fu = build(P.build_conv(ip, aud, P.SECRET, sysx, usr))
            for k in MED:
                if (k in pr) != (k in fu):
                    print("KEYMISMATCH", name, aud is None, k); bad += 1; continue
                if k not in pr: continue
                same = torch.equal(pr[k], fu[k])
                if not same:
                    print("DIFF", name, "noaud" if aud is None else "aud", k,
                          pr[k].shape, fu[k].shape,
                          float((pr[k].float()-fu[k].float()).abs().max()) if pr[k].shape==fu[k].shape else "shape")
                    bad += 1
print("TOTAL_MISMATCHES", bad)
