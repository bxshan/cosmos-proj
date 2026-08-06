import json, glob, collections, os
files = sorted(glob.glob("/home/bxshan/cosmos-proj/17_pgd/03_fusion/sweep_*.json"))
print(len(files), "sweep files")
d = json.load(open(files[0]))
print(list(d.keys()))
# find where generations live
def walk(o, path="", depth=0):
    if depth > 3: return
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, (dict, list)):
                print(" " * depth, path + "/" + k, type(v).__name__, len(v))
                walk(v, path + "/" + k, depth + 1)
walk(d)
