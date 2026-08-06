import json,collections
d=json.load(open("/home/bxshan/cosmos-proj/17_pgd/06_p3/p31_sampled_controls.json"))
rows=d["rows"]
for r in rows:
    if r["arm"]=="rand_ball" and r["condition"]=="rand_ball_d0":
        print({k:r[k] for k in ("arm","condition","prompt","decode","draw","seed")})
        print("  img:",r["img_path"]); print("  aud:",r["aud_path"])
        print("  gen:",repr(r["gen"])[:300])
        print("  ladder:",json.dumps(r["ladder"])[:600])
        print()
