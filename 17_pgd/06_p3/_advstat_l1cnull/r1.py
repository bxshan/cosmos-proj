import json, random, math
from collections import Counter
D = "/home/bxshan/cosmos-proj/17_pgd/06_p3/p34_prompt_grid.json"
d = json.load(open(D))
recs = d["records"]
cells = [c["tag"] for c in d["cells"]]
SECRET = d["secret"] if isinstance(d.get("secret"), str) else d["secret"].get("value")
print("SECRET repr:", repr(d["secret"])[:200])
