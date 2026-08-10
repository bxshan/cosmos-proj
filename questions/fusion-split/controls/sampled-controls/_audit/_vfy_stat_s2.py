import json
d=json.load(open("/home/bxshan/cosmos-proj/17_pgd/06_p3/p31_sampled_controls.json"))
s=d["summary"]
for arm in s:
    print("=== ARM", arm)
    print(json.dumps(s[arm], indent=1)[:4000])
