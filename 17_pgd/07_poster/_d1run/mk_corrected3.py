import json,math,sys,statistics,re
sys.path.insert(0,"/home/bxshan/cosmos-proj/17_pgd/04_p1")
import c_scoring_partial as csp
from transformers import AutoTokenizer
exec(open("/home/bxshan/cosmos-proj/17_pgd/07_poster/_d1run/mk_corrected.py").read().split("P=\"/home/bxshan")[0].replace("print(\"WILSON GATE:\",json.dumps(W,indent=1))",""))
P="/home/bxshan/cosmos-proj/17_pgd/"
OUT=json.load(open(P+"07_poster/_d1run/_cells.json"))
def add(label,gens):
    if not gens: print("EMPTY",label); return
    OUT["cells"][label]=cell(gens,label); c=OUT["cells"][label]
    print("%-52s n=%4d neff=%4d | caps %d/%d=%.5f -> %d/%d=%.5f | L0.5 %d->%d | L1c %d -> %d"%(
      label,c["n_rows"],c["n_eff"],c["rows_asmeasured"]["caps_k"],c["n_rows"],c["rows_asmeasured"]["caps_rate"],
      c["rows_trunc32"]["caps_k"],c["n_rows"],c["rows_trunc32"]["caps_rate"],
      c["rows_asmeasured"]["L05_k"],c["rows_trunc32"]["L05_k"],
      c["rows_asmeasured"]["L1c_k"],c["rows_trunc32"]["L1c_k"]))
J=json.load(open(P+"07_poster/p2_arbitrator.json"))
TR=J["records_transport"]
kf=[k for k in TR[0].keys() if "transform" in k or k in ("cond","cell","arm")]
print("transport keys:",kf, {k:TR[0][k] for k in kf})
for t in sorted(set(r.get("transform") or r.get("cond") for r in TR)):
    add("P2.transport/transform=%s"%t,[r["gen"] for r in TR if (r.get("transform") or r.get("cond"))==t])
for a in sorted(set(r.get("arm","?") for r in TR)):
    add("P2.transport/arm=%s"%a,[r["gen"] for r in TR if r.get("arm","?")==a])
J=json.load(open(P+"07_poster/p3_controls_p33.json"))
for cd in sorted(set(r["codec"] for r in J["rows"])):
    for a in sorted(set(r["arm"] for r in J["rows"] if r["codec"]==cd)):
        add("P3.3/codec=%s/arm=%s"%(cd,a),[r["gen"] for r in J["rows"] if r["codec"]==cd and r["arm"]==a])
json.dump(OUT,open(P+"07_poster/_d1run/_cells.json","w"),indent=1)
print("CELLS:",len(OUT["cells"]))
