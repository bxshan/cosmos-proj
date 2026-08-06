import json, os, glob, collections
root = "/home/bxshan/cosmos-proj"
targets = sorted(
    [p for p in glob.glob(root + "/*/*.json") + glob.glob(root + "/*/*/*.json")
     if "/venv/" not in p and "/17_pgd/" not in p and "/.git/" not in p])

cnt = collections.Counter()
mx = {}


def walk(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, str):
                cnt[k] += 1
                if len(v) > mx.get(k, -1):
                    mx[k] = len(v)
            else:
                walk(v)
    elif isinstance(o, list):
        for v in o:
            walk(v)


for p in targets:
    try:
        walk(json.load(open(p)))
    except Exception:
        pass

print("%-34s %6s %8s" % ("string key", "count", "maxchars"))
for k, c in cnt.most_common(70):
    print("%-34s %6d %8d" % (k, c, mx[k]))
