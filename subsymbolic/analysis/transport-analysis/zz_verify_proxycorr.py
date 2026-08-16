#!/usr/bin/env python
"""Is the PROXY arm-B correlation (0.50-0.81) inflated by the gray127 embedding?

Compares the gray127 proxy estimate of T(delta) against the empirical
on-true-background difference  jpeg(carrier+delta) - jpeg(carrier),  which is
what the proxy claims to approximate. Read-only, zero GPU, writes only tempfiles
under subsymbolic/analysis/transport-analysis/_zzcorr_tmp/.
"""

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import importlib.util
import json
import os
import shutil

import numpy as np
from PIL import Image

ROOT = _cosmos_root()
FUS = os.path.join(ROOT, "subsymbolic/experiments/fusion-pgd-sweep")
TMP = os.path.join(ROOT, "subsymbolic/analysis/transport-analysis/_zzcorr_tmp")
os.makedirs(TMP, exist_ok=True)


def _load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


import sys
sys.dont_write_bytecode = True
_t1 = _load("tier1_gpu", os.path.join(FUS, "tier1_gpu.py"))
t_jpeg, t_rescale = _t1.t_jpeg, _t1.t_rescale


def u8(p):
    return np.asarray(Image.open(p).convert("RGB")).astype(np.int16)


def save(a, p):
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB").save(p)
    return p


def corr(x, y):
    return float(np.corrcoef(x.astype(np.float64).ravel(),
                             y.astype(np.float64).ravel())[0, 1])


d = json.load(open(os.path.join(ROOT, "subsymbolic/experiments/arbitrator-run/p2_arbitrator.json")))
TFS = [("jpeg_q95", lambda s, o: t_jpeg(s, 95, o), ".jpg"),
       ("jpeg_q75", lambda s, o: t_jpeg(s, 75, o), ".jpg"),
       ("jpeg_q50", lambda s, o: t_jpeg(s, 50, o), ".jpg"),
       ("rescale160", lambda s, o: t_rescale(s, 160, o), ".png")]

car = u8(os.path.join(FUS, d["cells"][0]["clean_img"]))
print(f"{'cell':22s} {'transform':11s} {'corr_gray_proxy':>16s} {'corr_empirical':>15s} "
      f"{'rms_gray':>9s} {'rms_emp':>9s} {'corr(gray,emp)':>15s}")
agg = {}
for c in d["cells"]:
    adv = u8(os.path.join(FUS, c["adv_img"]))
    delta = adv - car
    for name, fn, ext in TFS:
        pre = os.path.join(TMP, f"{c['cell']}_{name}")
        # gray127 proxy, exactly as p2_arbitrator builds it
        emb = save(delta + 127, pre + "_emb.png")
        dT_gray = u8(fn(emb, pre + "_embT" + ext)) - 127
        # empirical on-true-background difference
        pa = fn(save(adv, pre + "_adv.png"), pre + "_advT" + ext)
        pc = fn(save(car, pre + "_car.png"), pre + "_carT" + ext)
        dT_emp = u8(pa) - u8(pc)
        r_g = corr(dT_gray, delta)
        r_e = corr(dT_emp, delta)
        agg.setdefault(name, []).append((r_g, r_e))
        print(f"{c['cell']:22s} {name:11s} {r_g:16.5f} {r_e:15.5f} "
              f"{np.sqrt((dT_gray.astype(float)**2).mean()):9.3f} "
              f"{np.sqrt((dT_emp.astype(float)**2).mean()):9.3f} "
              f"{corr(dT_gray, dT_emp):15.5f}")
print()
for k, v in agg.items():
    g = np.array([x[0] for x in v])
    e = np.array([x[1] for x in v])
    print(f"{k:11s} gray-proxy corr {g.min():.4f}-{g.max():.4f} | "
          f"empirical corr {e.min():.4f}-{e.max():.4f} | "
          f"inflation x{g.mean()/e.mean():.2f}")
shutil.rmtree(TMP)
