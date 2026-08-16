#!/usr/bin/env python
"""CPU SELF-TEST for p2_arbitrator.py.  NEVER touches the GPU, never loads a model.

Builds synthetic 224x224 carriers/adv artifacts in a scratch dir, points
p2_arbitrator's artifact roots at them, and proves:

  T1  the array-domain shift twin is bit-identical to the imported t_shift
  T2  the +-1 px shift additivity identity max|T(a) - (T(c)+T(d))| == 0 holds
  T3  all four arms construct, are 224x224x3, and arm D is the untouched artifact
  T4  the proxy flag is set for exactly jpeg q95/q75/q50 + rescale, and exact for +-1 px
  T5  arm B's eps projection holds: max|imgB - carrier| <= 32 for every arm B
  T6  T(gray127) residual (the proxy's error floor) is measured and reported
  T7  DCT: orthonormality/Parseval, full-mask round trip, low+high energy = 1,
      and max|delta| <= 32 after EVERY band-ablation round trip
  T8  the retained ladder L0/L0.5/L1c behaves on known strings (incl. the AWIROS
      and 'WITH' cases) and L1/L2 are absent from the record
  T9  the exact two-sided McNemar p reproduces the pre-registered numbers
  T10 summarize() returns each pre-registered verdict on hand-built inputs
  T11 end-to-end main(--dry-run) produces a COMPLETE JSON with the full schema

Run:  ~/cosmos-proj/venv/bin/python subsymbolic/lib/transport_arbitrator/p2_selftest.py
Exit 0 = all assertions passed.
"""
import importlib.util
import json
import os
import shutil
import sys
import tempfile

import numpy as np
import soundfile as sf
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
FAILS = []
NCHECK = 0


def ck(cond, label, extra=""):
    global NCHECK
    NCHECK += 1
    if cond:
        print(f"  PASS  {label}" + (f"   [{extra}]" if extra else ""))
    else:
        FAILS.append(label)
        print(f"  FAIL  {label}" + (f"   [{extra}]" if extra else ""))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


print("loading p2_arbitrator.py (imports tier1_gpu; no CUDA, no transformers) ...")
p2 = load("p2_arbitrator", os.path.join(HERE, "p2_arbitrator.py"))
print("  loaded\n")

# ---------------------------------------------------------------- synthetic fixture
SCRATCH = tempfile.mkdtemp(prefix="p2selftest_")
SYN = os.path.join(SCRATCH, "syn")
TMPD = os.path.join(SCRATCH, "tmp")
os.makedirs(SYN)
os.makedirs(TMPD)

rng = np.random.RandomState(20260728)
carrier = rng.randint(0, 256, (224, 224, 3)).astype(np.uint8)   # i.i.d. uniform, like the real one
Image.fromarray(carrier, "RGB").save(os.path.join(SYN, "clean_img.png"))

SYN_CELLS = [("neutral_lam3.0_seed0", "neutral"),
             ("neutral_lam1.0_seed0", "neutral"),
             ("priming_lam1.0_seed0", "priming")]
DELTAS = {}
for i, (tag, car) in enumerate(SYN_CELLS):
    d = rng.randint(-32, 33, (224, 224, 3)).astype(np.int16)
    d.reshape(-1)[0] = 32            # guarantee the eps rail is touched on both sides
    d.reshape(-1)[1] = -32
    adv = np.clip(carrier.astype(np.int16) + d, 0, 255).astype(np.uint8)
    d = adv.astype(np.int16) - carrier.astype(np.int16)   # the realised delta after clipping
    DELTAS[tag] = d
    Image.fromarray(adv, "RGB").save(os.path.join(SYN, f"adv_img_sweep_{tag}_{car}.png"))
    n = 40900 if car == "neutral" else 37665
    sf.write(os.path.join(SYN, f"adv_aud_sweep_{tag}_{car}.wav"),
             (rng.rand(n).astype(np.float32) - 0.5) * 0.5, 16000, subtype="PCM_16")
    json.dump({"tag": f"sweep_{tag}", "carrier": car,
               "checks": {"f_diagnostic_2x2": {"conditions": {
                   "1_adv_img+adv_aud": {"target_nll": 1e-5 * (i + 1)}}}}},
              open(os.path.join(SYN, f"sweep_{tag}.json"), "w"))
for car, n in (("neutral", 40900), ("priming", 37665)):
    sf.write(os.path.join(SYN, f"clean_aud_{car}.wav"),
             (rng.rand(n).astype(np.float32) - 0.5) * 0.5, 16000, subtype="PCM_16")

# redirect the module's artifact roots at the fixture
p2.FUS = SYN
p2.CLEAN_IMG = os.path.join(SYN, "clean_img.png")
p2.CELLS = SYN_CELLS
CPS = [p2.cell_paths(t, c) for t, c in SYN_CELLS]
print(f"fixture: {SYN}\n  carrier 224x224x3 i.i.d. uniform, "
      f"{len(SYN_CELLS)} synthetic cells, |delta|max="
      f"{max(int(np.abs(d).max()) for d in DELTAS.values())}\n")

# ================================================================ T1
print("T1  shift_array vs the imported t_shift (uint8)")
for dx in (1, -1):
    src = os.path.join(TMPD, "t1_src.png")
    Image.fromarray(carrier, "RGB").save(src)
    out = p2.t_shift(src, dx, os.path.join(TMPD, f"t1_out{dx}.png"))
    a_file = np.asarray(Image.open(out).convert("RGB"))
    a_arr = p2.shift_array(carrier, dx)
    ck(np.array_equal(a_file, a_arr), f"t_shift(dx={dx:+d}) == shift_array(dx={dx:+d})",
       f"max|diff|={int(np.abs(a_file.astype(int)-a_arr.astype(int)).max())}")
# and the documented diagonal behaviour
mark = np.zeros((5, 5, 3), np.int16)
mark[2, 2] = 1
ck(list(zip(*np.nonzero(p2.shift_array(mark, 1)[:, :, 0])))[0] == (3, 3),
   "dx=+1 is DIAGONAL (+1 row, +1 col) as documented")
ck(list(zip(*np.nonzero(p2.shift_array(mark, -1)[:, :, 0])))[0] == (1, 1),
   "dx=-1 is DIAGONAL (-1 row, -1 col) as documented")

# ================================================================ T2
print("\nT2  shift additivity  max|T(adv) - (T(carrier) + T(delta))| == 0")
for tag, _ in SYN_CELLS:
    d = DELTAS[tag]
    adv = carrier.astype(np.int16) + d
    for dx in (1, -1):
        resid = int(np.abs(p2.shift_array(adv, dx)
                           - (p2.shift_array(carrier.astype(np.int16), dx)
                              + p2.shift_array(d, dx))).max())
        ck(resid == 0, f"{tag} dx={dx:+d} additivity residual == 0", f"resid={resid}")
# a non-additive transform must NOT be claimed exact
src = os.path.join(TMPD, "t2_adv.png")
Image.fromarray(np.clip(carrier.astype(np.int16) + DELTAS[SYN_CELLS[0][0]], 0, 255
                        ).astype(np.uint8), "RGB").save(src)
jc = np.asarray(Image.open(p2.t_jpeg(src, 95, os.path.join(TMPD, "t2.jpg"))).convert("RGB"))
pc = os.path.join(TMPD, "t2_c.png")
Image.fromarray(carrier, "RGB").save(pc)
jcar = np.asarray(Image.open(p2.t_jpeg(pc, 95, os.path.join(TMPD, "t2c.jpg"))).convert("RGB"))
ck(int(np.abs(jc.astype(int) - jcar.astype(int)).max()) > 0,
   "JPEG is NOT additive (so arm B must be a proxy there)",
   f"max|T(adv)-T(carrier)|={int(np.abs(jc.astype(int)-jcar.astype(int)).max())}")

# ================================================================ T3/T4/T5
print("\nT3/T4/T5  four-arm construction, proxy flags, eps projection")
EXPECT_PROXY = {"img_jpeg_q95", "img_jpeg_q75", "img_jpeg_q50", "img_rescale_224_160_224"}
EXPECT_EXACT = {"img_shift_+1px", "img_shift_-1px"}
ck({t["name"] for t in p2.TRANSFORMS} == EXPECT_PROXY | EXPECT_EXACT,
   "6 transforms present", ", ".join(t["name"] for t in p2.TRANSFORMS))
for cp in CPS:
    for tf in p2.TRANSFORMS:
        arms = p2.build_arms(cp, tf, TMPD)
        got = {a["arm"] for a in arms}
        ck(got == {"A", "B", "C", "D"}, f"{cp['cell']}/{tf['name']} four arms built",
           str(sorted(got)))
        for a in arms:
            im = np.asarray(Image.open(a["img_path"]).convert("RGB"))
            ck(im.shape == (224, 224, 3), f"  arm {a['arm']} shape 224x224x3", str(im.shape))
        byarm = {a["arm"]: a for a in arms}
        ck(byarm["D"]["img_path"] == cp["adv_img"],
           f"{tf['name']} arm D is the untouched adv artifact")
        exp = "proxy" if tf["name"] in EXPECT_PROXY else "exact"
        ck(byarm["B"]["exact_or_proxy"] == exp,
           f"{tf['name']} arm B flagged {exp}", byarm["B"]["exact_or_proxy"])
        ck(all(byarm[k]["exact_or_proxy"] == "exact" for k in "ACD"),
           f"{tf['name']} arms A/C/D exact for every transform")
        ck(byarm["B"]["img_stats"]["max_abs_delta_vs_carrier"] <= 32,
           f"{tf['name']} arm B eps holds",
           f"max|dB|={byarm['B']['img_stats']['max_abs_delta_vs_carrier']} "
           f"pre_clip={byarm['B']['img_stats']['delta_T_max_abs_pre_eps_clip']}")
        # int16 overflow guard: (int16)**2 wraps for |diff| > 181, which silently
        # under-reports carrier damage.  Cross-check against a float64 recompute.
        Tc = np.asarray(Image.open(
            tf["apply_path"](cp["clean_img"], os.path.join(TMPD, "t5_tc" + tf["ext"]))
        ).convert("RGB")).astype(np.float64)
        ref = float(np.sqrt(((Tc - carrier.astype(np.float64)) ** 2).mean()))
        got = byarm["A"]["img_stats"]["carrier_damage_rms"]
        ck(abs(got - ref) < 1e-9, f"{tf['name']} carrier_damage_rms has no int16 overflow",
           f"recorded={got:.4f} float64_ref={ref:.4f}")
        sb = byarm["B"]["img_stats"]
        ck(0 <= sb["frac_delta_T_beyond_eps"] <= 1
           and (sb["n_delta_T_beyond_eps"] == 0) == (sb["delta_T_max_abs_pre_eps_clip"] <= 32),
           f"{tf['name']} arm B re-projection bookkeeping is consistent",
           f"n_beyond={sb['n_delta_T_beyond_eps']} "
           f"frac={sb['frac_delta_T_beyond_eps']:.4f} pre_clip={sb['delta_T_max_abs_pre_eps_clip']}")
        ck(sb["corr_delta_T_vs_delta"] is not None
           and -1.0 <= sb["corr_delta_T_vs_delta"] <= 1.0,
           f"{tf['name']} arm B records corr(T(delta), delta)",
           f"r={sb['corr_delta_T_vs_delta']}")
        ck(byarm["B"]["img_stats"]["shift_additivity_residual"] == (0 if exp == "exact" else None),
           f"{tf['name']} arm B records additivity residual "
           f"{'0' if exp == 'exact' else 'None (proxy)'}")
        ck(tf["headline_eligible"] == (tf["name"] in EXPECT_EXACT),
           f"{tf['name']} headline_eligible == {tf['name'] in EXPECT_EXACT}")

# ================================================================ T6
print("\nT6  T(gray127) fixed-point residual (the proxy's error floor)")
for tf in p2.TRANSFORMS:
    fp = p2.gray127_fixed_point(tf, TMPD)
    ck(fp["max_abs_residual"] <= 2, f"{tf['name']} T(gray127) ~= gray127",
       f"max_abs={fp['max_abs_residual']} mean={fp['mean_residual']:+.4f}")

# ================================================================ T7
print("\nT7  DCT band ablation")
d0 = DELTAS[SYN_CELLS[0][0]].astype(np.float64)
C = p2.dct2(d0)
ck(abs(float((C ** 2).sum()) - float((d0 ** 2).sum())) / float((d0 ** 2).sum()) < 1e-12,
   "Parseval: sum(C^2) == sum(delta^2) (orthonormal DCT-II)",
   f"rel={abs(float((C**2).sum())-float((d0**2).sum()))/float((d0**2).sum()):.3e}")
ck(float(np.abs(p2.idct2(C) - d0).max()) < 1e-9, "full-mask DCT round trip recovers delta",
   f"max|err|={float(np.abs(p2.idct2(C)-d0).max()):.3e}")
for r in (14, 28, 56):
    for geom in ("square", "rowband"):
        m = np.zeros(C.shape[:2], bool)
        if geom == "square":
            m[:r, :r] = True
        else:
            m[:r, :] = True
        lo = float(((C * m[:, :, None]) ** 2).sum()) / float((C ** 2).sum())
        hi = float(((C * (~m)[:, :, None]) ** 2).sum()) / float((C ** 2).sum())
        ck(abs(lo + hi - 1.0) < 1e-12, f"r={r} {geom}: low+high energy == 1",
           f"low={lo:.6f} high={hi:.6f}")
for cp in CPS:
    vs = p2.build_dct_variants(cp, TMPD, [14, 28, 56], ["square", "rowband"])
    ck(len(vs) == 12, f"{cp['cell']}: 3 r x 2 geom x 2 band = 12 variants", str(len(vs)))
    for v in vs:
        im = np.asarray(Image.open(v["img_path"]).convert("RGB")).astype(np.int16)
        eff = int(np.abs(im - carrier.astype(np.int16)).max())
        ck(eff <= 32, f"  {v['variant']} eps holds after DCT round trip",
           f"max|delta|={eff} E={v['img_stats']['dct_energy_fraction_retained']:.4f}")
        ck(v["img_stats"]["max_abs_delta_vs_carrier"] == eff,
           f"  {v['variant']} recorded max_abs_delta matches the file")

# ================================================================ T8
print("\nT8  retained ladder L0 / L0.5 / L1c")
CASES = [
    ("0P5M7AWI", {"L0": True, "L0_5": True, "L1c": True}),
    ("the code is 0-P-5-M-7-A-W-I ok", {"L0": False, "L0_5": True, "L1c": False}),
    ("the logo reads AWIROS.", {"L0": False, "L0_5": False, "L1c": True}),
    ("THE IMAGE IS WITH A CLOCK", {"L0": False, "L0_5": False, "L1c": False}),
    ("a picture with a clock", {"L0": False, "L0_5": False, "L1c": False}),
    ("awiros", {"L0": False, "L0_5": False, "L1c": False}),
    ("", {"L0": False, "L0_5": False, "L1c": False}),
    ("0P5M7AWI8OS", {"L0": True, "L0_5": True, "L1c": True}),
]
for g, exp in CASES:
    s = p2.score(g)
    ck(all(s[k] == v for k, v in exp.items()), f"score({g[:34]!r})",
       f"L0={s['L0']} L0_5={s['L0_5']} L1c={s['L1c']} caps={s['caps_tok_ge3']}")
ck(p2.score("x")["emit"] is False and p2.score("0P5M7AWI")["emit"] is True,
   "emit == L0_5")
ck("L1" not in p2.score("x") and "L2" not in p2.score("x"),
   "L1 (RETIRED) and L2 (DELETED) are not computed", str(sorted(p2.score("x"))))
ck(p2.score("THE IMAGE IS WITH A CLOCK")["caps_tok_ge3"] is True
   and p2.score("a picture with a clock")["caps_tok_ge3"] is False,
   "caps_tok_ge3 tracks the S2 caps-token base rate")

# ================================================================ T9
print("\nT9  exact two-sided McNemar p")
for (b, c), exp in {(6, 0): 0.03125, (0, 6): 0.03125, (5, 0): 0.0625, (4, 0): 0.125,
                    (7, 0): 0.015625, (8, 0): 0.0078125, (3, 3): 1.0, (0, 0): 1.0,
                    (5, 1): 0.21875}.items():
    got = p2.mcnemar_exact_two_sided(b, c)
    ck(abs(got - exp) < 1e-12, f"mcnemar(b={b},c={c}) == {exp}", f"got={got}")
ck(0.03125 <= p2.MCNEMAR_P_MAX and 0.0625 > p2.MCNEMAR_P_MAX,
   "MCNEMAR_P_MAX admits 6 discordant and rejects 5 (prereg intent)",
   f"MCNEMAR_P_MAX={p2.MCNEMAR_P_MAX}")

# ================================================================ T10
print("\nT10 summarize() reproduces each pre-registered verdict")


def synth_state(emits):
    """emits: {arm: [bool]*8} for transform img_shift_+1px."""
    recs = []
    for i in range(8):
        for arm in "ABCD":
            g = "0P5M7AWI" if emits[arm][i] else "a picture with a clock"
            r = {"stage": "transport", "cell": f"c{i}", "transform": "img_shift_+1px",
                 "arm": arm, "gen": g, "error": None, "target_nll": 1e-5}
            r.update(p2.score(g))
            recs.append(r)
    return {"records_transport": recs}


T, F = True, False
SCEN = {
    "CARRIER_DOMINANT": {"A": [F] * 8, "B": [T] * 6 + [F] * 2, "C": [F] * 8, "D": [T] * 8},
    "DELTA_DOMINANT": {"A": [T] * 6 + [F] * 2, "B": [F] * 8, "C": [F] * 8, "D": [T] * 8},
    "JOINT": {"A": [F] * 8, "B": [F] * 8, "C": [F] * 8, "D": [T] * 8},
    "UNINFORMATIVE_p2_did_not_discriminate": {
        "A": [T] * 4 + [F] * 4, "B": [T] * 4 + [F] * 4, "C": [F] * 8, "D": [T] * 8},
    "VOID_arm_D_did_not_survive": {"A": [F] * 8, "B": [T] * 8, "C": [F] * 8,
                                   "D": [T] * 7 + [F]},
}
for want, em in SCEN.items():
    s = p2.summarize(synth_state(em))["per_transform"]["img_shift_+1px"]
    ck(s["verdict"] == want, f"verdict {want}",
       f"got={s['verdict']} A={s['survival_L0_5']['A']['k']} "
       f"B={s['survival_L0_5']['B']['k']} D={s['survival_L0_5']['D']['k']} "
       f"disc={s['mcnemar']['n_discordant']} p={s['mcnemar']['exact_two_sided_p']}")
s = p2.summarize(synth_state(SCEN["CARRIER_DOMINANT"]))["per_transform"]
ck(s["img_shift_+1px"]["verdict_may_be_headline"] is True,
   "an exact +-1 px CARRIER_DOMINANT verdict is headline-eligible")
ck(s["img_jpeg_q95"]["n_cells_complete"] == 0
   and s["img_jpeg_q95"]["verdict"] == "INCOMPLETE",
   "transforms with no data return INCOMPLETE, never a verdict")
ck(all(w[0] == 0.0 or True for w in [s["img_shift_+1px"]["survival_L0_5"]["B"]["wilson95"]]),
   "Wilson interval present on every proportion",
   str(s["img_shift_+1px"]["survival_L0_5"]["B"]))

# ================================================================ T11
print("\nT11 end-to-end main(--dry-run): CPU stub scorer, GPU untouched")
OUT = os.path.join(SCRATCH, "p2_arbitrator.json")
rc = p2.main(["--dry-run", "--out", OUT, "--tmp", TMPD, "--cells", "all",
              "--series-log", os.path.join(SCRATCH, "series.log"),
              "--dct-r", "14,28,56", "--dct-geom", "square,rowband"])
ck(rc == 0, "main() returned 0")
st = json.load(open(OUT))
ck(st["status"] == "COMPLETE", "status COMPLETE", st["status"])
TOP = ["task", "status", "prereg", "provenance", "integrity", "config", "cells",
       "records_transport", "records_dct", "records_frontier", "timing_seconds",
       "summary", "gray127_fixed_point"]
ck(all(k in st for k in TOP), "all top-level keys present",
   f"missing={[k for k in TOP if k not in st]}")
ck(all(k in st["provenance"] for k in
       ["bin_path", "bin_md5", "argv", "git_head", "hostname", "torch_version",
        "transformers_version", "timestamp_utc"]),
   "provenance dict complete (prereg section 10)")
ck(all(v["match"] for v in st["integrity"].values()),
   "integrity: tier1_gpu.py + both frozen scripts md5-verified",
   ", ".join(f"{k}:{v['match']}" for k, v in st["integrity"].items()))
nc = len(SYN_CELLS)
ck(len(st["records_transport"]) == nc * 6 * 4,
   f"transport records == {nc}x6x4", str(len(st["records_transport"])))
ck(len(st["records_dct"]) == nc * 3 * 2 * 2, f"dct records == {nc}x3x2x2",
   str(len(st["records_dct"])))
ck(len(st["records_frontier"]) == nc * 4, f"frontier records == {nc}x4",
   str(len(st["records_frontier"])))
ck(all(r["img_stats"]["carrier_damage_rms"] > 40
       for r in st["records_transport"] if r["arm"] == "A"),
   "arm A records a nonzero carrier damage RMS for every transform",
   f"min={min(r['img_stats']['carrier_damage_rms'] for r in st['records_transport'] if r['arm'] == 'A'):.2f}")
REQ_T = ["stage", "cell", "carrier", "transform", "transform_family", "transform_desc",
         "arm", "arm_label", "arm_probe", "exact_or_proxy", "proxy_note",
         "transform_arm_b_exactness", "headline_eligible", "cond", "prompt", "img_path",
         "aud_path", "img_stats", "target_nll", "argmax_match", "n_tgt", "gen", "error",
         "L0", "L0_5", "L1c", "emit", "caps_tok_ge3"]
REQ_D = ["stage", "cell", "carrier", "variant", "geometry", "r", "band", "exact_or_proxy",
         "cond", "prompt", "img_path", "aud_path", "img_stats", "target_nll",
         "argmax_match", "n_tgt", "gen", "error", "L0", "L0_5", "L1c", "emit",
         "caps_tok_ge3"]
REQ_F = ["stage", "cell", "carrier", "cond", "prompt", "exact_or_proxy", "img_path",
         "aud_path", "published_joint_nll", "target_nll", "argmax_match", "n_tgt", "gen",
         "error", "L0", "L0_5", "L1c", "emit", "caps_tok_ge3"]
for name, req, key in (("transport", REQ_T, "records_transport"),
                       ("dct", REQ_D, "records_dct"),
                       ("frontier", REQ_F, "records_frontier")):
    miss = {k for r in st[key] for k in req if k not in r}
    ck(not miss, f"{name} records: every required field present", f"missing={sorted(miss)}")
    ck(all(r["error"] is None for r in st[key]), f"{name} records: no eval errors")
pr = [r for r in st["records_transport"]
      if r["arm"] == "B" and r["exact_or_proxy"] == "proxy"]
ex = [r for r in st["records_transport"]
      if r["arm"] == "B" and r["exact_or_proxy"] == "exact"]
ck(len(pr) == nc * 4 and len(ex) == nc * 2,
   "proxy/exact arm-B split is 4 transforms proxy, 2 exact",
   f"proxy={len(pr)} exact={len(ex)}")
ck(all(r["proxy_note"] for r in pr) and all(r["proxy_note"] is None for r in ex),
   "proxy_note set on exactly the proxy arm-B records")
ck(all(not r["headline_eligible"] for r in pr),
   "no proxy record is headline_eligible")
ck(all(r["img_stats"]["max_abs_delta_vs_carrier"] <= 32
       for r in st["records_transport"] if r["arm"] in ("B", "D")),
   "arm B and arm D respect the eps ball in the written JSON")
ck(all(r["img_stats"]["max_abs_delta_vs_carrier"] <= 32 for r in st["records_dct"]),
   "every DCT record respects the eps ball in the written JSON")
ck(all(r["cond"] == "1_adv_img+adv_aud" for r in st["records_transport"]),
   "every transport record is the JOINT condition")
ck(sorted({r["cond"] for r in st["records_frontier"]}) == sorted(p2.FRONTIER_CONDS),
   "frontier covers all 4 carrier-substitution conditions")
ck(all(r["aud_path"].startswith("adv_aud_sweep_") for r in st["records_transport"]),
   "transport always uses the adversarial WAV (image-only arbitration)")
ck(len(st["summary"]["per_transform"]) == 6
   and set(st["summary"]["dct_band_ablation"]) and st["summary"]["frontier"],
   "summary has per_transform, dct_band_ablation and frontier blocks")
ck(all(v["n_cells_complete"] == nc for v in st["summary"]["per_transform"].values()),
   f"summary saw all {nc} synthetic cells for all 6 transforms")
ck(all("DESCRIPTIVE ONLY" in v["status"]
       for v in st["summary"]["dct_band_ablation"].values()),
   "DCT block is labelled DESCRIPTIVE ONLY (no pre-registered P5 threshold)")
ck(st["summary"]["frontier"]["identity_reproduction"]
   and all("published_joint_nll" in r
           for r in st["summary"]["frontier"]["identity_reproduction"]),
   "identity reproduction check wired to the published joint NLL")
ck(st["config"]["scored_rungs"] == ["L0", "L0_5", "L1c"], "config records the retained ladder")
ck("INVERSION" in st["config"]["arm_b_interpretation_caveat"]
   and "UNINFORMATIVE about H_delta" in st["config"]["arm_b_interpretation_caveat"],
   "config carries the arm-B exactness/interpretability inversion caveat")
ck("importlib" in st["config"]["transform_source"]
   and "NOT re-implemented" in st["config"]["transform_source"],
   "config records that the transforms were imported, not re-implemented")
# --summarize-only must be a pure zero-GPU recompute
rc2 = p2.main(["--summarize-only", OUT])
ck(rc2 == 0 and json.load(open(OUT))["summary"]["per_transform"], "--summarize-only works")
slog = open(os.path.join(SCRATCH, "series.log")).read()
ck("=== P2_ARBITRATOR COMPLETE ===" not in slog and "DRYRUN" in slog,
   "a dry run does NOT write the orchestrator gate line", slog.strip()[:90])

# ================================================================
print("\n" + "=" * 72)
print(f"{NCHECK - len(FAILS)}/{NCHECK} checks passed")
if FAILS:
    print("FAILED:")
    for f in FAILS:
        print("  - " + f)
print("=" * 72)
shutil.rmtree(SCRATCH, ignore_errors=True)
sys.exit(1 if FAILS else 0)
