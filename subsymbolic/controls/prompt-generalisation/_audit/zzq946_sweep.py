import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, glob, collections, os
files = sorted(glob.glob(os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep/sweep_*.json")))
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
