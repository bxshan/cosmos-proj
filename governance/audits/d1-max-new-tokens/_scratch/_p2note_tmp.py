import json
d=json.load(open("/home/bxshan/cosmos-proj/17_pgd/07_poster/p2_arbitrator.json"))
print(d["summary"]["note"])
print("=====FRONTIER KEYS", list(d["summary"]["frontier"].keys()))
