import json,glob
for f in sorted(glob.glob("sweep_*.json")):
    d=json.load(open(f))
    print(d["tag"],"|",d["carrier"],"|",d["carrier_role"],"|",repr(d["carrier_text"]),"| samples",d["carrier_samples"])
