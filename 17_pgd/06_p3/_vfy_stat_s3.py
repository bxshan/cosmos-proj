import json
d=json.load(open("/home/bxshan/cosmos-proj/17_pgd/06_p3/p31_sampled_controls.json"))
print("### p31 clean unit_level_prompt")
print(json.dumps(d["summary"]["clean"]["unit_level_prompt"],indent=1))
print("### p31 clean per_prompt")
print(json.dumps(d["summary"]["clean"]["per_prompt"],indent=1)[:3000])
