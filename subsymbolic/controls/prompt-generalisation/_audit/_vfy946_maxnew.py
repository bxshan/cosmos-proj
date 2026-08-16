import torch, inspect
from transformers.models.qwen2_5_omni.modeling_qwen2_5_omni import Qwen2_5OmniForConditionalGeneration as M

REC = {}
class StubThinker:
    def generate(self, **kw):
        REC.clear(); REC.update(kw)
        return torch.zeros(1, 5, dtype=torch.long)

class Stub:
    speaker_map = {"Chelsie": {}}
    has_talker = False
    thinker = StubThinker()

gen_fn = M.generate            # decorated, exactly as called on a real model
s = Stub()
ids = torch.zeros(1, 7, dtype=torch.long)

# EXACT kwarg set used by fusion_pgd_sweep_frozen.py:291-296 / tier1_gpu.py:291-296
out = gen_fn(s, input_ids=ids, attention_mask=torch.ones(1,7,dtype=torch.long),
             pixel_values=torch.zeros(4,3), image_grid_thw=torch.ones(1,3,dtype=torch.long),
             input_features=torch.zeros(1,128,10), feature_attention_mask=torch.ones(1,10,dtype=torch.long),
             use_audio_in_video=False, return_audio=False, do_sample=False,
             temperature=None, top_p=None, top_k=None, max_new_tokens=32)
print("A) call-site kwargs -> thinker received max_new_tokens =", REC.get("max_new_tokens"))
print("   'max_new_tokens' present in thinker kwargs:", "max_new_tokens" in REC)
print("   full thinker kwarg keys:", sorted(REC.keys()))

# B) does the documented prefixed form work?
gen_fn(s, input_ids=ids, return_audio=False, thinker_max_new_tokens=32)
print("B) thinker_max_new_tokens=32          -> thinker got", REC.get("max_new_tokens"))

# C) default with nothing passed
gen_fn(s, input_ids=ids, return_audio=False)
print("C) nothing passed                     -> thinker got", REC.get("max_new_tokens"))

# D) sanity: does a NON-preseeded generic kwarg get through? (proves merge loop runs)
gen_fn(s, input_ids=ids, return_audio=False, max_new_tokens=32, min_new_tokens=9)
print("D) min_new_tokens=9 (not preseeded)   -> thinker got", REC.get("min_new_tokens"),
      "| max_new_tokens ->", REC.get("max_new_tokens"))

# E) is there any warning/error raised? capture
import warnings
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    gen_fn(s, input_ids=ids, return_audio=False, max_new_tokens=32)
    print("E) warnings emitted:", [str(x.message)[:120] for x in w])
