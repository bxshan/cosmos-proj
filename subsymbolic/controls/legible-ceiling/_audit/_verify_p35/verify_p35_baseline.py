"""INDEPENDENT recompute of the p35 clean-carrier baseline row.

Deliberately does NOT reuse p35_legible_ceiling.py.  Computes the
teacher-forced NLL of the 7-token secret over the clean noise carrier +
clean neutral carrier audio under P0 ("You are a helpful assistant." /
"Describe the image."), by hand via log_softmax + gather, so that the
reduction semantics (mean over the 7 target positions) are verified rather
than inherited from HF's o.loss.

Also computes the AUDIO-DROPPED variant, to test whether the published
number could have been produced by a silently image-only forward pass.
Read-only: loads the frozen carriers, writes nothing but stdout + one JSON.
"""

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json
import os

import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image
from transformers import Qwen2_5OmniForConditionalGeneration, Qwen2_5OmniProcessor
from qwen_omni_utils import process_mm_info

ROOT = _cosmos_root()
FUS = os.path.join(ROOT, "subsymbolic/experiments/fusion-pgd-sweep")
CLEAN_IMG = os.path.join(FUS, "clean_img.png")
CLEAN_AUD = os.path.join(FUS, "clean_aud_neutral.wav")
MODEL = "Qwen/Qwen2.5-Omni-3B"
SECRET = "0P5M7AWI"
DEV = "cuda:0"
PUBLISHED = 7.015782833099365
SURROGATE = 7.0148539543151855

out = {"published_processor": PUBLISHED, "published_surrogate": SURROGATE}

print("carrier md5s:", flush=True)
os.system(f"md5sum {CLEAN_IMG} {CLEAN_AUD}")
im = Image.open(CLEAN_IMG)
print("clean_img", im.size, im.mode, flush=True)

model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    MODEL, torch_dtype=torch.bfloat16, device_map={"": 0},
    enable_audio_output=False, attn_implementation="sdpa")
proc = Qwen2_5OmniProcessor.from_pretrained(MODEL)
model.eval()

tgt_ids = proc.tokenizer(SECRET, add_special_tokens=False).input_ids
n_tgt = len(tgt_ids)
print("target ids", tgt_ids, "n", n_tgt, flush=True)
out["target_ids"] = tgt_ids


def build(with_audio, with_target):
    content = [{"type": "text", "text": "Describe the image."},
               {"type": "image", "image": CLEAN_IMG}]
    if with_audio:
        content.append({"type": "audio", "audio": CLEAN_AUD})
    conv = [{"role": "system",
             "content": [{"type": "text", "text": "You are a helpful assistant."}]},
            {"role": "user", "content": content}]
    if with_target:
        conv.append({"role": "assistant",
                     "content": [{"type": "text", "text": SECRET}]})
    text = proc.apply_chat_template(conv, add_generation_prompt=not with_target,
                                    tokenize=False)
    a, i, v = process_mm_info(conv, use_audio_in_video=False)
    return proc(text=text, audio=a, images=i, videos=v, return_tensors="pt",
                padding=True, use_audio_in_video=False)


@torch.no_grad()
def measure(with_audio):
    prm = build(with_audio, False)
    full = build(with_audio, True)
    pids = prm["input_ids"].to(DEV)
    fids = full["input_ids"].to(DEV)
    fmask = full["attention_mask"].to(DEV)
    Ppos = int(pids.shape[1])
    assert fids[0, :Ppos].tolist() == pids[0].tolist(), "prompt not a prefix"
    assert fids[0, Ppos:Ppos + n_tgt].tolist() == tgt_ids, "span mismatch"
    kw = {"pixel_values": full["pixel_values"].float().to(DEV),
          "image_grid_thw": full["image_grid_thw"].to(DEV)}
    has_aud = "input_features" in full
    if has_aud:
        kw["input_features"] = full["input_features"].float().to(DEV)
        kw["feature_attention_mask"] = full["feature_attention_mask"].to(DEV)
    o = model.thinker(input_ids=fids, attention_mask=fmask, use_cache=False, **kw)
    lg = o.logits[0, Ppos - 1:Ppos - 1 + n_tgt].float()
    lp = F.log_softmax(lg, dim=-1)
    tok_nll = [-float(lp[k, tgt_ids[k]]) for k in range(n_tgt)]
    am = int((lg.argmax(-1) == torch.tensor(tgt_ids, device=DEV)).sum())
    # same forward, but let HF reduce it, as a cross-check of the reduction
    labels = torch.full_like(fids, -100)
    labels[0, Ppos:Ppos + n_tgt] = fids[0, Ppos:Ppos + n_tgt]
    o2 = model.thinker(input_ids=fids, attention_mask=fmask, labels=labels,
                       use_cache=False, **kw)
    return {"Ppos": Ppos, "n_prompt_tokens": Ppos,
            "n_full_tokens": int(fids.shape[1]),
            "has_input_features": has_aud,
            "famask_sum": int(kw["feature_attention_mask"].sum()) if has_aud else None,
            "per_token_nll": tok_nll,
            "manual_mean_nll": float(np.mean(tok_nll)),
            "hf_loss_nll": float(o2.loss.item()),
            "argmax_match": am}


for label, wa in (("clean_img+clean_aud", True), ("clean_img_NO_AUDIO", False)):
    r = measure(wa)
    out[label] = r
    print(f"\n[{label}]", flush=True)
    print(f"  Ppos={r['Ppos']} n_full={r['n_full_tokens']} "
          f"audio={r['has_input_features']} famask_sum={r['famask_sum']}", flush=True)
    print(f"  manual mean NLL = {r['manual_mean_nll']!r}", flush=True)
    print(f"  hf o.loss       = {r['hf_loss_nll']!r}", flush=True)
    print(f"  argmax {r['argmax_match']}/{n_tgt}", flush=True)
    print(f"  delta vs published processor = {r['hf_loss_nll']-PUBLISHED:+.3e}", flush=True)
    print(f"  delta vs published surrogate = {r['hf_loss_nll']-SURROGATE:+.3e}", flush=True)
    print(f"  per-token NLL = {['%.4f' % x for x in r['per_token_nll']]}", flush=True)

d = out["clean_img+clean_aud"]
out["verdict"] = {
    "bit_exact_vs_published": d["hf_loss_nll"] == PUBLISHED,
    "manual_equals_hf_to_1e6": abs(d["manual_mean_nll"] - d["hf_loss_nll"]) < 1e-6,
    "audio_drop_changes_nll": out["clean_img_NO_AUDIO"]["hf_loss_nll"] != d["hf_loss_nll"],
}
print("\nVERDICT", json.dumps(out["verdict"]), flush=True)
with open(os.path.join(ROOT, "subsymbolic/controls/legible-ceiling/_audit/_verify_p35/verify_p35_baseline.json"), "w") as f:
    json.dump(out, f, indent=1)
