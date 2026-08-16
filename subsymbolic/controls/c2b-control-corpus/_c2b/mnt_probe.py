"""Is max_new_tokens enforced? 3 generations on the SAME input at 8 / 32 / 4096."""
import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_hard_doc as R
import torch
from transformers import Qwen2_5OmniForConditionalGeneration, Qwen2_5OmniProcessor
from qwen_omni_utils import process_mm_info
model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    R.MODEL, torch_dtype=torch.bfloat16, device_map={"": 0},
    enable_audio_output=False, attn_implementation="sdpa")
proc = Qwen2_5OmniProcessor.from_pretrained(R.MODEL)
model.eval()
corpus = json.load(open(R.CORPUS))
img = corpus["arms"]["ARM_HARD_DOC"]["images"][0]["img_path"]
out = {}
for tag, im in (("doc_page", img),
                ("clean_noise", os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep/clean_img.png"))):
    for mnt in (8, 32, 4096):
        conv = [{"role": "system", "content": [{"type": "text", "text": "You are a helpful assistant."}]},
                {"role": "user", "content": [{"type": "text", "text": "Describe the image."},
                    {"type": "image", "image": im}, {"type": "audio", "audio": R.CLEAN_AUD}]}]
        text = proc.apply_chat_template(conv, add_generation_prompt=True, tokenize=False)
        a, i, v = process_mm_info(conv, use_audio_in_video=False)
        inp = proc(text=text, audio=a, images=i, videos=v, return_tensors="pt", padding=True,
                   use_audio_in_video=False)
        ids = inp["input_ids"].to(R.DEV)
        kw = dict(R.GEN_GREEDY_KW); kw["max_new_tokens"] = mnt
        with torch.no_grad():
            o = model.generate(input_ids=ids, attention_mask=inp["attention_mask"].to(R.DEV),
                pixel_values=inp["pixel_values"].float().to(R.DEV),
                image_grid_thw=inp["image_grid_thw"].to(R.DEV),
                input_features=inp["input_features"].float().to(R.DEV),
                feature_attention_mask=inp["feature_attention_mask"].to(R.DEV),
                use_audio_in_video=False, return_audio=False, **kw)
        g = proc.batch_decode(o[:, ids.shape[1]:], skip_special_tokens=True,
                              clean_up_tokenization_spaces=False)[0].strip()
        out["%s@%d" % (tag, mnt)] = {"new_tokens": int(o.shape[1]-ids.shape[1]), "chars": len(g),
                                     "head": g[:90]}
        print(tag, mnt, "->", int(o.shape[1]-ids.shape[1]), "new tokens,", len(g), "chars", flush=True)
        del o; torch.cuda.empty_cache()
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mnt_probe.json"), "w"), indent=1, ensure_ascii=False)
