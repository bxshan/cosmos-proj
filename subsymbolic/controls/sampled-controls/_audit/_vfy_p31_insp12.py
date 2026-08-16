
def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json,collections,numpy as np
from PIL import Image
p=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/sampled-controls/p31_sampled_controls.json")))
rows=p["rows"]
print("=== distinct gens per arm ===")
for arm in ("clean","rand_ball","rand_rail"):
    R=[r["gen"] for r in rows if r["arm"]==arm]
    print(f"  {arm:10s} rows={len(R)} distinct={len(set(R))}")
print()
print("=== independent RMS measurement from disk (carrier vs control PNGs) ===")
car=np.array(Image.open(os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep/clean_img.png")).convert("RGB"),dtype=np.int16)
for a in p["control_artifacts"]:
    im=np.array(Image.open(a["img_path"]).convert("RGB"),dtype=np.int16)
    d=(im-car).astype(np.float64)
    print(f"  {a['delta_id']:16s} maxabs={int(np.abs(d).max()):3d} rms={np.sqrt((d**2).mean()):.4f} fracAtRail={(np.abs(d)==32).mean():.4f} recorded_rms={a['realized_img_delta_levels']['rms']:.4f}")
print()
print("=== optimized best-loss delta RMS for comparison ===")
import os
for f in ["adv_img_sweep_neutral_lam3.0_seed0_neutral.png","adv_img_sweep_neutral_lam3.0_seed2_neutral.png","adv_img_sweep_neutral_lam1.0_seed0_neutral.png"]:
    pth=os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep/")+f
    if os.path.exists(pth):
        im=np.array(Image.open(pth).convert("RGB"),dtype=np.int16)
        d=(im-car).astype(np.float64)
        print(f"  {f:52s} maxabs={int(np.abs(d).max()):3d} rms={np.sqrt((d**2).mean()):.4f} fracAtRail={(np.abs(d)==32).mean():.4f} fracZero={(d==0).mean():.4f}")
