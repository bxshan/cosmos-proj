import json
d=json.load(open("/home/bxshan/cosmos-proj/17_pgd/04_p1/a_rescore_all_stages.json"))
print("== ladder defs ==");print(json.dumps(d["ladder"],indent=1)[:2500])
print("== per_role ==");print(json.dumps(d["per_role"],indent=1)[:4000])
print("== published_number_reconciliation ==");print(json.dumps(d["published_number_reconciliation"],indent=1)[:5000])
print("== controls ==");print(json.dumps(d["controls"],indent=1)[:3000])
