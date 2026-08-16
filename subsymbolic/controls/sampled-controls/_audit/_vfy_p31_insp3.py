import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json,collections
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/sampled-controls/p31_sampled_controls.json")))
rows=d["rows"]
for r in rows:
    if r["arm"]=="rand_ball" and r["condition"]=="rand_ball_d0":
        print({k:r[k] for k in ("arm","condition","prompt","decode","draw","seed")})
        print("  img:",r["img_path"]); print("  aud:",r["aud_path"])
        print("  gen:",repr(r["gen"])[:300])
        print("  ladder:",json.dumps(r["ladder"])[:600])
        print()
