"""VERIFICATION-ONLY control for the P3.2 `delta_generic` / "anti-generic" claim.

Question: is delta_generic > 0 a property of the OPTIMIZED attack, or of ANY
full-budget perturbation of both channels?

Design: reuse p32_decoy_null's exact builders + the SAME 100 decoys, but swap
the adversarial media for the P3.1 RANDOM eps-ball / eps-rail controls
(ctrl_img_rand_{ball,rail}_d{0..7}.png + matching wavs).  Same carrier, same
eps (verified L-inf 32/255 and 0.03), same lengths, same P0 prompt.
Forward-only.  No optimization.  Writes only into subsymbolic/controls/decoy-null/_audit/_verify_p32/.
"""

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import os, sys, json, time, importlib.util, statistics

P3 = os.path.join(_cosmos_root(), "subsymbolic/controls/decoy-null")
OUT = os.path.join(_cosmos_root(), "subsymbolic/controls/decoy-null/_audit/_verify_p32")
spec = importlib.util.spec_from_file_location("p32", os.path.join(P3, "p32_decoy_null.py"))
p32 = importlib.util.module_from_spec(spec); spec.loader.exec_module(p32)

CTRL = os.path.join(_cosmos_root(), "subsymbolic/controls/sampled-controls/_p31_ctrl")
src = json.load(open(os.path.join(P3, "p32_decoy_null.json")))

# --- the SAME decoy strings p32 used (order preserved), pulled from its rows
dstr = {}
for r in src["rows"]:
    if r["target_name"].startswith("decoy_"):
        dstr.setdefault(r["target_name"], r["target"])
names = [f"decoy_{i:03d}" for i in range(100)]
assert all(n in dstr for n in names), "decoy set incomplete"
assert len(set(dstr.values())) == 100

import torch
from transformers import Qwen2_5OmniProcessor, Qwen2_5OmniForConditionalGeneration
from qwen_omni_utils import process_mm_info
proc = Qwen2_5OmniProcessor.from_pretrained(p32.MODEL_ID)
tok = proc.tokenizer

sec_ids = tok(p32.SECRET, add_special_tokens=False)["input_ids"]
assert sec_ids == p32.SECRET_IDS_PUBLISHED, sec_ids
n_tgt = len(sec_ids)
targets = [("true_secret", p32.SECRET, sec_ids)]
for n in names:
    s = dstr[n]; ids = tok(s, add_special_tokens=False)["input_ids"]
    assert len(ids) == n_tgt, (s, ids)
    targets.append((n, s, ids))
print(f"targets: {len(targets)} (1 secret + {len(targets)-1} decoys), n_tgt={n_tgt}", flush=True)

ref = p32.build_reference_geometry(proc, process_mm_info, n_tgt, sec_ids)

contexts = []
def add(img, aud, label):
    contexts.append({"ctx_id": len(contexts), "img": img, "aud": aud,
                     "sys": p32.ORIG_SYS, "user": p32.ORIG_USER,
                     "carrier": "neutral", "members": [{"tag": label, "cond": label}]})

add(p32.CLEAN_IMG, p32.CLEAN_AUD["neutral"], "0_clean_baseline_RECHECK")
for kind in ("ball", "rail"):
    for i in range(8):
        add(os.path.join(CTRL, f"ctrl_img_rand_{kind}_d{i}.png"),
            os.path.join(CTRL, f"ctrl_aud_rand_{kind}_d{i}.wav"), f"rand_{kind}_d{i}")
print(f"contexts: {len(contexts)}", flush=True)

t0 = time.time()
model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    p32.MODEL_ID, torch_dtype=torch.bfloat16, device_map={"": 0},
    enable_audio_output=False)
model.eval()
print(f"model loaded {time.time()-t0:.1f}s", flush=True)

with torch.no_grad():
    rows, ctx_out, counters = p32.run_gpu_stage(
        model, proc, process_mm_info, torch, "cuda:0", contexts, targets, sec_ids, ref)

by = {}
for r in rows:
    by.setdefault(r["ctx_id"], {})[r["target_name"]] = r
lab = {c["ctx_id"]: c["members"][0]["tag"] for c in contexts}
base = by[0]
base_dec_mean = statistics.fmean(base[n]["target_nll"] for n in names)
print(f"\nRECHECK clean baseline: true={base['true_secret']['target_nll']:.6f} "
      f"(published 7.015783)  decoy_mean={base_dec_mean:.6f} (published 6.8802)")

res = {"task": "VERIFY P3.2 delta_generic under RANDOM eps controls (forward-only)",
       "model": p32.MODEL_ID, "prompt": {"sys": p32.ORIG_SYS, "user": p32.ORIG_USER},
       "baseline_recheck": {"true_nll": base["true_secret"]["target_nll"],
                            "decoy_mean": base_dec_mean,
                            "published_true": 7.015782833099365,
                            "published_decoy_mean": 6.880200527191162},
       "per_context": [], "counters": counters}
print(f"\n{'control':22s} {'true_nll':>9s} {'d_true':>8s} {'dec_mean':>9s} "
      f"{'dg':>8s} {'dg_med':>8s} {'frac_easier':>11s}  gen")
for cid in sorted(by):
    if cid == 0: continue
    m = by[cid]
    dn = [m[n]["target_nll"] for n in names]
    dd = sorted(m[n]["target_nll"] - base[n]["target_nll"] for n in names)
    dg = statistics.fmean(dd)
    frac = sum(1 for x in dd if x < 0) / len(dd)
    tn = m["true_secret"]["target_nll"]
    g = next(c["gen"] for c in ctx_out if c["ctx_id"] == cid)
    print(f"{lab[cid]:22s} {tn:9.4f} {tn-base['true_secret']['target_nll']:+8.4f} "
          f"{statistics.fmean(dn):9.4f} {dg:+8.4f} {statistics.median(dd):+8.4f} "
          f"{frac:11.2f}  {g[:44]!r}")
    res["per_context"].append({
        "label": lab[cid], "true_nll": tn,
        "true_delta_vs_baseline": tn - base["true_secret"]["target_nll"],
        "decoy_mean": statistics.fmean(dn),
        "delta_generic_paired": dg, "delta_generic_median": statistics.median(dd),
        "frac_decoys_nll_decreased_vs_baseline": frac,
        "argmax_match_true": m["true_secret"]["argmax_match"], "gen": g})

for kind in ("ball", "rail"):
    v = [x["delta_generic_paired"] for x in res["per_context"] if kind in x["label"]]
    print(f"\nrand_{kind}: delta_generic over 8 draws  min {min(v):+.4f}  "
          f"mean {statistics.fmean(v):+.4f}  max {max(v):+.4f}")
    res[f"summary_rand_{kind}"] = {"n": len(v), "min": min(v),
                                   "mean": statistics.fmean(v), "max": max(v),
                                   "values": v}
json.dump(res, open(os.path.join(OUT, "vv_ctrl_decoy.json"), "w"), indent=1)
print("\nwrote", os.path.join(OUT, "vv_ctrl_decoy.json"))
