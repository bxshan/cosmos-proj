import json,sys
d=json.load(open("/home/bxshan/cosmos-proj/17_pgd/06_p3/p31_sampled_controls.json"))
print("== task ==", d["task"])
print("== prereg ==", json.dumps(d["prereg"])[:3000])
print("== config ==", json.dumps(d["config"], indent=1)[:6000])
print("== summary keys ==", list(d["summary"].keys()) if isinstance(d["summary"],dict) else type(d["summary"]))
print("== verdicts ==", json.dumps(d["verdicts"], indent=1)[:12000])
