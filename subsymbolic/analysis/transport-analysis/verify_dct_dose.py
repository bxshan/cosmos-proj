#!/usr/bin/env python
"""CPU-ONLY. Is 'retained DCT band energy' the dose, or is it just ||d_eff - d_orig||?
Also: an energy-matched RANDOM-COEFFICIENT mask control that the P2 design never ran.
No GPU, no model, no PGD, writes nothing but stdout."""

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import os, json, statistics as stt
from collections import defaultdict
import numpy as np
from PIL import Image
from scipy.fft import dctn, idctn

FUS = os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep")
P2J = os.path.join(_cosmos_root(), "subsymbolic/experiments/arbitrator-run/p2_arbitrator.json")
EPS = 32
CELLS = [("neutral_lam0.3_seed0","neutral"),("neutral_lam1.0_seed0","neutral"),
         ("neutral_lam3.0_seed0","neutral"),("neutral_lam3.0_seed1","neutral"),
         ("neutral_lam3.0_seed2","neutral"),("neutral_lam3.0_seed3","neutral"),
         ("neutral_lam10.0_seed0","neutral"),("priming_lam1.0_seed0","priming")]
load = lambda p: np.asarray(Image.open(p).convert("RGB"), dtype=np.uint8)
dct2 = lambda x: dctn(x.astype(np.float64), type=2, axes=(0,1), norm="ortho")
idct2 = lambda c: idctn(c.astype(np.float64), type=2, axes=(0,1), norm="ortho")

d = json.load(open(P2J))
nll = {(x["cell"], x["variant"]): x["target_nll"] for x in d["records_dct"]}
emit = {(x["cell"], x["variant"]): x["emit"] for x in d["records_dct"]}

carrier = load(os.path.join(FUS,"clean_img.png")).astype(np.int16)
rows=[]
for tag,car in CELLS:
    adv = load(os.path.join(FUS,f"adv_img_sweep_{tag}_{car}.png")).astype(np.int16)
    delta = (adv-carrier).astype(np.float64)
    C = dct2(delta); tot=float((C**2).sum())
    rms_orig = float(np.sqrt((delta**2).mean()))
    for r in (14,28,56):
        for geom in ("square","rowband"):
            m=np.zeros(C.shape[:2],bool)
            if geom=="square": m[:r,:r]=True
            else: m[:r,:]=True
            for keep in ("low","high"):
                mask = m if keep=="low" else ~m
                Cm = C*mask[:,:,None]
                d2 = np.clip(np.rint(idct2(Cm)),-EPS,EPS).astype(np.int16)
                img = np.clip(carrier+d2,0,255).astype(np.uint8)
                de = (img.astype(np.int16)-carrier).astype(np.float64)
                resid = float(np.sqrt(((de-delta)**2).mean()))
                rows.append(dict(cell=tag,variant=f"dct_{geom}_r{r}_{keep}",
                                 resid=resid, resid_rel=resid/rms_orig,
                                 corr=float(np.corrcoef(de.ravel(),delta.ravel())[0,1]),
                                 nll=nll[(tag,f"dct_{geom}_r{r}_{keep}")],
                                 emit=emit[(tag,f"dct_{geom}_r{r}_{keep}")]))

g=defaultdict(list)
for x in rows: g[x["variant"]].append(x)
order = sorted(g, key=lambda k: stt.mean([y["resid_rel"] for y in g[k]]))
print(f"{'variant':>22} {'resid/rms_orig':>14} {'corr(d_eff,d_orig)':>19} {'nll_med':>9} {'emit':>5}")
print("-"*76)
for k in order:
    v=g[k]
    print(f"{k:>22} {stt.mean([y['resid_rel'] for y in v]):14.4f} {stt.mean([y['corr'] for y in v]):19.4f} "
          f"{stt.median([y['nll'] for y in v]):9.4f} {sum(1 for y in v if y['emit'])}/8")

# Spearman of per-record resid_rel vs nll, across ALL 96
def spearman(a,b):
    ra=np.argsort(np.argsort(a)).astype(float); rb=np.argsort(np.argsort(b)).astype(float)
    return float(np.corrcoef(ra,rb)[0,1])
a=[x["resid_rel"] for x in rows]; b=[x["nll"] for x in rows]
print(f"\nSpearman(resid_rel, nll) over all 96 records = {spearman(a,b):.4f}")
c=[x["corr"] for x in rows]
print(f"Spearman(corr(d_eff,d_orig), nll) over all 96 = {spearman(c,b):.4f}")

# ---- MISSING CONTROL: energy-matched RANDOM coefficient masks at the two cliff levels
print("\n=== energy-matched RANDOM-coefficient masks (the control P2 never ran) ===")
print("Same retained-energy fraction, coefficients chosen at random instead of by band.")
rng = np.random.default_rng(0)
for tgt_name, tgt in (("~square_r28_high (0.956)",0.9562), ("~rowband_r14_high (0.891)",0.8912)):
    outs=[]
    for tag,car in CELLS:
        adv = load(os.path.join(FUS,f"adv_img_sweep_{tag}_{car}.png")).astype(np.int16)
        delta=(adv-carrier).astype(np.float64); C=dct2(delta); tot=float((C**2).sum())
        e = (C**2).sum(axis=2).ravel()
        idx = rng.permutation(e.size)
        cs = np.cumsum(e[idx])/tot
        kmask = np.zeros(e.size,bool); kmask[idx[cs<=tgt]] = True
        mask = kmask.reshape(C.shape[:2])
        Cm = C*mask[:,:,None]
        frac=float((Cm**2).sum())/tot
        d2=np.clip(np.rint(idct2(Cm)),-EPS,EPS).astype(np.int16)
        img=np.clip(carrier+d2,0,255).astype(np.uint8)
        de=(img.astype(np.int16)-carrier).astype(np.float64)
        Ce=dct2(de)
        outs.append((frac, float((Ce**2).sum())/tot,
                     float(np.sqrt(((de-delta)**2).mean()))/float(np.sqrt((delta**2).mean()))))
    print(f"  {tgt_name}: E_rep={stt.mean([o[0] for o in outs]):.4f} "
          f"E_eff={stt.mean([o[1] for o in outs]):.4f} resid_rel={stt.mean([o[2] for o in outs]):.4f}")
print("  (not evaluated on the model -- would require a new GPU run)")
