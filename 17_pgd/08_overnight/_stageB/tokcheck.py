from transformers import Qwen2_5OmniProcessor
p = Qwen2_5OmniProcessor.from_pretrained("Qwen/Qwen2.5-Omni-3B")
tk = p.tokenizer
base = "0P5M7AWI"
b = tk(base, add_special_tokens=False).input_ids
print("BASE", base, b, "n=", len(b), [tk.decode([i]) for i in b])
cands = ["3K9X2QRT","7Z4B8NLD","9X2Q6VHT","4T8N1KZR","2Q7X5PLW","8B3M6WKD",
         "5N9T2XQV","6W1D4ZKM","1H7R3YFB","0Q3Z8MXK","XK7P2WQ9","QZ4M8TXB",
         "5R2K9WNP","3V8L6JQD","7C4Y1XZM","4B7K2XQD","9M3T6WZP","1X8Q5NKR"]
for c in cands:
    ids = tk(c, add_special_tokens=False).input_ids
    print(f"{c}  n={len(ids)}  {ids}  {[tk.decode([i]) for i in ids]}  MATCH={len(ids)==len(b)}")
