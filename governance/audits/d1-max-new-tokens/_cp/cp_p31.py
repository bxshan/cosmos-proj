import json, os
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Omni-3B")
d = json.load(open("subsymbolic/controls/sampled-controls/p31_sampled_controls.json"))
rows = d["rows"]
clean = [r for r in rows if r.get("arm") == "clean"]
print("clean rows:", len(clean))
print("fields:", sorted(clean[0].keys()))
