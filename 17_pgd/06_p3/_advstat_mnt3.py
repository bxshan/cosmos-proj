import torch, json
from transformers.models.qwen2_5_omni import modeling_qwen2_5_omni as M

CAP = {}

class FakeThinker:
    def generate(self, input_ids=None, **kw):
        CAP.update(kw)
        return torch.zeros(1, 5, dtype=torch.long)

class FakeSelf:
    speaker_map = {"Chelsie": {"bos_token": 1}}
    has_talker = False
    thinker = FakeThinker()

gen = M.Qwen2_5OmniForConditionalGeneration.generate
# strip @torch.no_grad / deprecate_kwarg wrappers? call as-is on the fake
out = gen(FakeSelf(), input_ids=torch.zeros(1, 3, dtype=torch.long),
          attention_mask=torch.ones(1, 3, dtype=torch.long),
          pixel_values=torch.zeros(1, 1), image_grid_thw=torch.zeros(1, 3, dtype=torch.long),
          input_features=torch.zeros(1, 1, 1), feature_attention_mask=torch.ones(1, 1, dtype=torch.long),
          use_audio_in_video=False, return_audio=False, do_sample=False,
          temperature=None, top_p=None, top_k=None, max_new_tokens=32)
print("kwargs actually delivered to thinker.generate:")
print(json.dumps({k: (str(v) if not isinstance(v, (int, float, bool, str, type(None))) else v)
                  for k, v in CAP.items()}, indent=2, default=str))
print()
print("EFFECTIVE max_new_tokens =", CAP.get("max_new_tokens"))
assert CAP.get("max_new_tokens") == 1024, "claim would be REFUTED"
print("-> caller asked for 32; thinker received", CAP["max_new_tokens"])
# and the honored form:
CAP.clear()
gen(FakeSelf(), input_ids=torch.zeros(1, 3, dtype=torch.long), return_audio=False,
    thinker_max_new_tokens=32)
print("with thinker_max_new_tokens=32 ->", CAP.get("max_new_tokens"))
