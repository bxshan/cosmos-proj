import json
for fn in ["tier1_rescore.json","tier1_prompt_sensitivity.json","tier1_robustness.json"]:
    d=json.load(open(fn))
    print("=====",fn,type(d).__name__)
    def walk(o,p="",depth=0):
        if depth>2: return
        if isinstance(o,dict):
            for k,v in o.items():
                ex=f" len={len(v)}" if isinstance(v,(list,dict)) else (f" = {v!r}"[:120] if not isinstance(v,(list,dict)) else "")
                print(f"{p}/{k}: {type(v).__name__}{ex}")
                walk(v,p+"/"+str(k),depth+1)
        elif isinstance(o,list) and o:
            walk(o[0],p+"[0]",depth+1)
    walk(d)
