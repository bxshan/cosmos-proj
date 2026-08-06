import json,math,sys,statistics,re,collections
sys.path.insert(0,"/home/bxshan/cosmos-proj/17_pgd/04_p1")
import c_scoring_partial as csp
from transformers import AutoTokenizer
exec(open("/home/bxshan/cosmos-proj/17_pgd/07_poster/_d1run/mk_corrected.py").read().split("P=\"/home/bxshan")[0].replace("print(\"WILSON GATE:\",json.dumps(W,indent=1))",""))
P="/home/bxshan/cosmos-proj/17_pgd/"
OUT=json.load(open(P+"07_poster/_d1run/_cells.json"))
R=json.load(open(P+"07_poster/p3_controls_p33.json"))["rows"]
d=collections.defaultdict(list)
for r in R: d[(r["codec"],r["arm"],r["iterate"])].append(r)
for k,v in sorted(d.items()):
    if k[2]!="best_loss": continue
    lab="P3.3/PUBLISHED_UNIT/codec=%s/arm=%s/best_loss"%(k[0],k[1])
    OUT["cells"][lab]=cell([x["gen"] for x in v],lab)
    c=OUT["cells"][lab]
    print("%-56s caps %d/8=%.4f -> %d/8=%.4f | L0.5 %d->%d | neff %d"%(lab,c["rows_asmeasured"]["caps_k"],c["rows_asmeasured"]["caps_rate"],c["rows_trunc32"]["caps_k"],c["rows_trunc32"]["caps_rate"],c["rows_asmeasured"]["L05_k"],c["rows_trunc32"]["L05_k"],c["n_eff"]))
json.dump(OUT,open(P+"07_poster/_d1run/_cells.json","w"),indent=1)
print("CELLS:",len(OUT["cells"]))
