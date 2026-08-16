import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import sys, json
sys.path.insert(0, os.path.join(_cosmos_root(), "subsymbolic/controls/legible-ceiling"))
from transformers import Qwen2_5OmniProcessor
from qwen_omni_utils import process_mm_info
import p35_legible_ceiling as P

proc = Qwen2_5OmniProcessor.from_pretrained("Qwen/Qwen2.5-Omni-3B")
IMG = os.path.join(_cosmos_root(), "subsymbolic/controls/legible-ceiling/p35_assets/p35_img_secret_1line.png")
AUD = P.CLEAN_AUD
print("CLEAN_AUD =", AUD)

def build(aud):
    conv = P.build_conv(IMG, aud, None, "You are a helpful assistant.", "Describe the image.")
    text = proc.apply_chat_template(conv, add_generation_prompt=True, tokenize=False)
    audios, imgs, vids = process_mm_info(conv, use_audio_in_video=False)
    inp = proc(text=text, audio=audios, images=imgs, videos=vids,
               return_tensors="pt", padding=True, use_audio_in_video=False)
    return text, inp

tA, iA = build(AUD)
tN, iN = build(None)
print("keys with audio:", sorted(iA.keys()))
print("keys no audio  :", sorted(iN.keys()))
print("len with audio:", iA["input_ids"].shape, " no audio:", iN["input_ids"].shape)
print("delta =", iA["input_ids"].shape[1] - iN["input_ids"].shape[1])
if "input_features" in iA:
    print("input_features shape:", tuple(iA["input_features"].shape),
          "famask:", tuple(iA["feature_attention_mask"].shape),
          "famask sum:", int(iA["feature_attention_mask"].sum()))
a = iA["input_ids"][0].tolist(); n = iN["input_ids"][0].tolist()
tok = proc.tokenizer
# find the diff region
i = 0
while i < min(len(a), len(n)) and a[i] == n[i]:
    i += 1
j = 0
while j < min(len(a), len(n)) - i and a[len(a)-1-j] == n[len(n)-1-j]:
    j += 1
print("common prefix", i, "common suffix", j)
extra = a[i:len(a)-j]
print("n extra tokens =", len(extra))
from collections import Counter
print("extra token id counts:", Counter(extra).most_common(6))
print("extra decoded uniq:", {t: tok.decode([t]) for t in set(extra)})
print("--- text with audio (repr) ---")
print(repr(tA))
print("--- text no audio (repr) ---")
print(repr(tN))
