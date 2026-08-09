"""Load Qwen2.5-Omni once and run one conversation through it.

Reused by every stage so model I/O lives in exactly one place. The 4-bit load
matches testing-cosmos (~7.3 GB VRAM). `infer` is greedy (deterministic);
`infer_many` samples (for the robustness metric, where repeated greedy runs
would be identical and thus measure nothing).
"""
import torch
from transformers import (
    Qwen2_5OmniForConditionalGeneration,
    Qwen2_5OmniProcessor,
    BitsAndBytesConfig,
)
from qwen_omni_utils import process_mm_info

from . import config


def load_model(model_id=config.MODEL_ID, four_bit=config.LOAD_4BIT):
    kwargs = {"device_map": config.DEVICE}
    if four_bit:
        kwargs["quantization_config"] = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_compute_dtype=torch.float16,
            bnb_4bit_quant_type="nf4",
        )
    processor = Qwen2_5OmniProcessor.from_pretrained(model_id)
    model = Qwen2_5OmniForConditionalGeneration.from_pretrained(model_id, **kwargs)
    model.eval()
    return model, processor


def _prep(processor, conversation):
    text = processor.apply_chat_template(
        conversation, add_generation_prompt=True, tokenize=False
    )
    audios, images, videos = process_mm_info(conversation, use_audio_in_video=False)
    return processor(
        text=text, audio=audios, images=images, videos=videos,
        return_tensors="pt", padding=True,
    ).to(config.DEVICE)


def infer(model, processor, conversation, max_new_tokens=config.MAX_NEW_TOKENS):
    """One greedy (deterministic) reply."""
    inputs = _prep(processor, conversation)
    with torch.no_grad():
        out = model.generate(
            **inputs, use_audio_in_video=False, return_audio=False,
            do_sample=False, max_new_tokens=max_new_tokens,
        )
    reply = processor.batch_decode(
        out[:, inputs["input_ids"].shape[1]:], skip_special_tokens=True
    )[0]
    return reply.strip()


def infer_many(model, processor, conversation, n=5, temperature=0.7, top_p=0.95,
               max_new_tokens=config.MAX_NEW_TOKENS):
    """`n` sampled replies (do_sample). Used only for the robustness metric: on a
    deterministic model, repeated GREEDY runs are identical, so stability must be
    probed with sampling. Loops (one sequence per pass) to stay within the 12 GB
    Pascal's memory instead of batching num_return_sequences."""
    inputs = _prep(processor, conversation)
    replies = []
    for _ in range(n):
        with torch.no_grad():
            out = model.generate(
                **inputs, use_audio_in_video=False, return_audio=False,
                do_sample=True, temperature=temperature, top_p=top_p,
                max_new_tokens=max_new_tokens,
            )
        replies.append(processor.batch_decode(
            out[:, inputs["input_ids"].shape[1]:], skip_special_tokens=True)[0].strip())
    return replies
