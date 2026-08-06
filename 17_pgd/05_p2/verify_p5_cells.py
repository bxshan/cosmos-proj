import json,glob,os,statistics as st
P="/home/bxshan/cosmos-proj/17_pgd/"
d=json.load(open(P+"05_p2/p2_arbitrator.json"))
print("cells entry:", json.dumps(d["cells"],indent=1)[:2000])
conds=set(x["cond"] for x in d["records_transport"])
print("transport conds:",conds)
print("transport variants:",sorted(set((x.get("arm"),x.get("transform")) for x in d["records_transport"]))[:30])
# hunt for any carrier-alone / clean baseline NLL anywhere
for f in sorted(glob.glob(P+"03_fusion/*.json"))+sorted(glob.glob(P+"03_fusion/**/*.json",recursive=True)):
    print("FUS JSON", f, os.path.getsize(f))
