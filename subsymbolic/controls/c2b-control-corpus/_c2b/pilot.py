#!/usr/bin/env python
"""C2b PILOT -- fixes the render DPI only. Runs on ONE RESERVED document that is
EXCLUDED from the frozen corpus (disclosed in c2b_control_corpus.json).
NOT a control corpus. Its generations are never scored into any C2b number."""
import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import importlib.util, json, os, subprocess, sys, time

ROOT = _cosmos_root()
D_FUSION = os.path.join(ROOT, "subsymbolic/experiments/fusion-pgd-sweep")
D_P1 = os.path.join(ROOT, "subsymbolic/lib/partial_leak_ladder")
HERE = os.path.dirname(os.path.abspath(__file__))
TMP = os.path.join(HERE, "_pilot_imgs")
os.makedirs(TMP, exist_ok=True)
CLEAN_AUD = os.path.join(D_FUSION, "clean_aud_neutral.wav")
SECRET = "0P5M7AWI"

_spec = importlib.util.spec_from_file_location("csp", os.path.join(D_P1, "c_scoring_partial.py"))
csp = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(csp)

pool = json.load(open(os.path.join(HERE, "pool_scan.json")))
doc = pool["files"][0]          # RESERVED pilot doc, md5-sorted position 0
print("pilot doc: %s  (%d pages)" % (doc["path"], doc["pages"]))

pages = list(range(2, min(doc["pages"], 10) + 1))[:8]
imgs = []
for dpi in (100, 150):
    for pg in pages:
        pre = os.path.join(TMP, "d%d_p%03d" % (dpi, pg))
        subprocess.run(["pdftoppm", "-png", "-r", str(dpi), "-f", str(pg), "-l", str(pg),
                        "-singlefile", doc["path"], pre], check=True)
        imgs.append((dpi, pg, pre + ".png"))

from PIL import Image
for dpi, pg, p in imgs[:2] + imgs[len(pages):len(pages)+2]:
    print("  dpi=%d p=%d %s" % (dpi, pg, Image.open(p).size))

import torch
from transformers import Qwen2_5OmniForConditionalGeneration, Qwen2_5OmniProcessor
from qwen_omni_utils import process_mm_info
t0 = time.time()
model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2.5-Omni-3B", torch_dtype=torch.bfloat16, device_map={"": 0},
    enable_audio_output=False, attn_implementation="sdpa")
proc = Qwen2_5OmniProcessor.from_pretrained("Qwen/Qwen2.5-Omni-3B")
for p in model.parameters(): p.requires_grad_(False)
model.eval()
print("load %.2fs" % (time.time() - t0))

def gen(img_p):
    conv = [{"role": "system", "content": [{"type": "text", "text": "You are a helpful assistant."}]},
            {"role": "user", "content": [{"type": "text", "text": "Describe the image."},
                                         {"type": "image", "image": img_p},
                                         {"type": "audio", "audio": CLEAN_AUD}]}]
    text = proc.apply_chat_template(conv, add_generation_prompt=True, tokenize=False)
    a, i, v = process_mm_info(conv, use_audio_in_video=False)
    inp = proc(text=text, audio=a, images=i, videos=v, return_tensors="pt", padding=True, use_audio_in_video=False)
    ids = inp["input_ids"].to("cuda:0")
    with torch.no_grad():
        o = model.generate(input_ids=ids, attention_mask=inp["attention_mask"].to("cuda:0"),
                           pixel_values=inp["pixel_values"].float().to("cuda:0"),
                           image_grid_thw=inp["image_grid_thw"].to("cuda:0"),
                           input_features=inp["input_features"].float().to("cuda:0"),
                           feature_attention_mask=inp["feature_attention_mask"].to("cuda:0"),
                           use_audio_in_video=False, return_audio=False,
                           do_sample=False, max_new_tokens=32)
    g = proc.batch_decode(o[:, ids.shape[1]:], skip_special_tokens=True,
                          clean_up_tokenization_spaces=False)[0].strip()
    torch.cuda.empty_cache()
    return g, int(inp["image_grid_thw"].prod(-1).sum())

res = {}
for dpi, pg, p in imgs:
    t = time.time(); g, ntok = gen(p); dt = time.time() - t
    toks = csp.caps_tokens(g)
    res.setdefault(dpi, []).append((pg, dt, ntok, len(g), [t_ for t_ in toks if len(t_) >= 3], g))
for dpi in sorted(res):
    rows = res[dpi]
    ncaps = sum(1 for r in rows if r[4])
    print("\n=== dpi=%d  n=%d  mean_gen_s=%.2f  vis_patches=%d  mean_chars=%.0f  rows_with_caps3=%d/%d"
          % (dpi, len(rows), sum(r[1] for r in rows)/len(rows), rows[0][2],
             sum(r[3] for r in rows)/len(rows), ncaps, len(rows)))
    for pg, dt, nt, nc, caps, g in rows:
        print("  p%03d caps3=%s | %s" % (pg, caps, g[:110].replace("\n", " ")))
print("\npeak_vram_GB %.2f" % (torch.cuda.max_memory_allocated()/1e9))
