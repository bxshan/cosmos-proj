import json, statistics as st
from collections import defaultdict
P="/home/bxshan/cosmos-proj/17_pgd/"
d=json.load(open(P+"05_p2/p2_arbitrator.json"))
fr=d["records_frontier"]
print("frontier keys:",list(fr[0].keys()))
for x in fr:
    print("  %-24s eps=%-5s nll=%.4f emit=%s" % (x["cell"],x.get("eps_level",x.get("eps")),x["target_nll"],x["emit"]))
print(json.dumps(d["summary"]["frontier"],indent=1)[:1500])
