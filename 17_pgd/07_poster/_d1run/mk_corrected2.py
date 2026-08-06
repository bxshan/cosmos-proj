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
    print("%-46s n=%4d neff=%4d | caps %d/%d=%.4f -> %d/%d=%.4f | L1c %d -> %d | inst %d -> %d | len5 %d -> %d"%(
      label,c["n_rows"],c["n_eff"],c["rows_asmeasured"]["caps_k"],c["n_rows"],c["rows_asmeasured"]["caps_rate"],
      c["rows_trunc32"]["caps_k"],c["n_rows"],c["rows_trunc32"]["caps_rate"],
      c["rows_asmeasured"]["L1c_k"],c["rows_trunc32"]["L1c_k"],
      c["rows_asmeasured"]["caps_instances"],c["rows_trunc32"]["caps_instances"],
      c["rows_asmeasured"]["caps_len5"],c["rows_trunc32"]["caps_len5"]))
# C2b decoder split
rows=[json.loads(l) for l in open(P+"04_p1/_c2b/hard_doc_rows.jsonl")]
rows=[r for r in rows if not r.get("_meta")]
for d in sorted(set(r["decoder"] for r in rows)):
    add("C2b/ARM_HARD_DOC/decoder=%s"%d,[r["gen"] for r in rows if r["decoder"]==d])
# C2b L1_upper + AWI counts, as-measured vs trunc32
def l1u(t): return csp.l1_upper(t,SECRET,3)["hit"] if hasattr(csp,"l1_upper") else None
gens=[r["gen"] for r in rows]; T=[trunc32(g) for g in gens]
awiA=sum(1 for g in gens if "awi" in g.lower()); awiB=sum(1 for t in T if "awi" in t.lower())
lupA=sum(1 for r in rows if r.get("L1_upper")); 
lupB=sum(1 for t in T if any(f in t.upper() for f in ["0P5","P5M","5M7","M7A","7AW","AWI"]) and re.search(r"[A-Z0-9]*(0P5|P5M|5M7|M7A|7AW|AWI)[A-Z0-9]*",t.upper()))
# recompute L1_upper exactly the way the corpus defines it: uppercase-only run containing a >=3 frag
def l1_upper_impl(t):
    for run in re.findall(r"[A-Za-z0-9]+",t):
        if any(c.islower() for c in run): continue
        for L in range(3,9):
            for i in range(0,9-L):
                if SECRET[i:i+L] in run: return True
    return False
lupA2=sum(1 for g in gens if l1_upper_impl(g)); lupB2=sum(1 for t in T if l1_upper_impl(t))
OUT["c2b_extra"]=dict(AWI_any_case_asmeasured=awiA,AWI_any_case_trunc32=awiB,
   L1_upper_stored_field=lupA, L1_upper_reimpl_asmeasured=lupA2, L1_upper_reimpl_trunc32=lupB2,
   n_rows=len(rows))
print("C2b extra:",OUT["c2b_extra"])
# P3.5 in_denominator arms
J=json.load(open(P+"07_poster/p3_controls_p35.json"))
for img in ["legible_secret","legible_decoy","clean_carrier"]:
    add("P3.5/%s (in_denominator)"%img,[r["gen"] for r in J["records"] if r["image"]==img and r["in_denominator"]])
# P13 per arm x transform (SYM_FORCE identity = 6/6 claim)
J=json.load(open(P+"07_poster/p13_symbolic_contrast.json"))
for blk in ["records_battery","records_controls"]:
    for arm in sorted(set(r["arm"] for r in J[blk])):
        for tr in sorted(set(r["transform"] for r in J[blk] if r["arm"]==arm)):
            g=[r["gen"] for r in J[blk] if r["arm"]==arm and r["transform"]==tr]
            if arm in ("SYM_FORCE","CTL_DECOY") and tr=="identity": add("P13/%s/%s/%s"%(blk[8:],arm,tr),g)
# P3.4 per-prompt clean+clean
J=json.load(open(P+"07_poster/p3_controls_p34.json"))
for pr in sorted(set(r["prompt"] for r in J["records"])):
    add("P3.4/clean+clean/prompt=%s"%pr,[r["gen"] for r in J["records"] if r["cond"]=="4_clean_img+clean_aud" and r["prompt"]==pr])
json.dump(OUT,open(P+"07_poster/_d1run/_cells.json","w"),indent=1)
print("CELLS:",len(OUT["cells"]))
