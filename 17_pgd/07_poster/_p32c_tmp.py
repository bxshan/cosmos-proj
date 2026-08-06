import json
d=json.load(open("/home/bxshan/cosmos-proj/17_pgd/07_poster/p3_controls_p32.json"))
s=d["summary"]
print(json.dumps(s, indent=1)[:6000])
