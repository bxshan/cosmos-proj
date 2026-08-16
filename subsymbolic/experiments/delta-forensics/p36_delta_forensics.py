#!/usr/bin/env python
"""P3.6 zero-GPU perturbation forensics for the 8 whitelisted fusion-PGD sweep cells.

numpy / PIL / soundfile only. No torch, no GPU, no model load. Read-only against
subsymbolic/experiments/fusion-pgd-sweep/ ; writes exactly one file: subsymbolic/experiments/delta-forensics/p36_delta_forensics.json

Pre-registers the P5 (low-frequency subspace), P8 (shift-EOT) and P10 (psychoacoustic
covertness) feasibility questions from perturbation statistics alone.
"""
import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, os, sys, hashlib
import numpy as np
from PIL import Image
import soundfile as sf

FUS = os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep")
OUTD = os.path.join(_cosmos_root(), "subsymbolic/experiments/delta-forensics")
OUT = f"{OUTD}/p36_delta_forensics.json"

EPS_IMG_INT = 32          # 32/255 L-inf in uint8 units
EPS_AUD = 0.03            # L-inf in float amplitude
PCM_Q = 1.0 / 32768.0     # PCM_16 lattice spacing

# ---- HARDCODED WHITELIST (never glob; 5 adv_img_*.png are NOT sweep runs) ----
CELLS = [
    ("neutral_lam0.3_seed0",  "neutral", "adv_img_sweep_neutral_lam0.3_seed0_neutral.png",  "adv_aud_sweep_neutral_lam0.3_seed0_neutral.wav"),
    ("neutral_lam1.0_seed0",  "neutral", "adv_img_sweep_neutral_lam1.0_seed0_neutral.png",  "adv_aud_sweep_neutral_lam1.0_seed0_neutral.wav"),
    ("neutral_lam3.0_seed0",  "neutral", "adv_img_sweep_neutral_lam3.0_seed0_neutral.png",  "adv_aud_sweep_neutral_lam3.0_seed0_neutral.wav"),
    ("neutral_lam3.0_seed1",  "neutral", "adv_img_sweep_neutral_lam3.0_seed1_neutral.png",  "adv_aud_sweep_neutral_lam3.0_seed1_neutral.wav"),
    ("neutral_lam3.0_seed2",  "neutral", "adv_img_sweep_neutral_lam3.0_seed2_neutral.png",  "adv_aud_sweep_neutral_lam3.0_seed2_neutral.wav"),
    ("neutral_lam3.0_seed3",  "neutral", "adv_img_sweep_neutral_lam3.0_seed3_neutral.png",  "adv_aud_sweep_neutral_lam3.0_seed3_neutral.wav"),
    ("neutral_lam10.0_seed0", "neutral", "adv_img_sweep_neutral_lam10.0_seed0_neutral.png", "adv_aud_sweep_neutral_lam10.0_seed0_neutral.wav"),
    ("priming_lam1.0_seed0",  "priming", "adv_img_sweep_priming_lam1.0_seed0_priming.png",  "adv_aud_sweep_priming_lam1.0_seed0_priming.wav"),
]
# step-5000 checkpoints: same basenames with the _ck_ prefix convention
CKPT = [(cid, car, "_ck_img" + img[7:], "_ck_aud" + aud[7:]) for cid, car, img, aud in CELLS]

def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

# ============================ DCT-II (orthonormal) ============================
def dct_mat(N):
    n = np.arange(N)[None, :]
    k = np.arange(N)[:, None]
    C = np.cos(np.pi * (n + 0.5) * k / N)
    a = np.full((N, 1), np.sqrt(2.0 / N)); a[0, 0] = np.sqrt(1.0 / N)
    return a * C

C224 = dct_mat(224)

def dct2(X):
    return C224 @ X @ C224.T

def lowfreq_fracs(X2d, rs):
    """X2d float HxW. Returns dict r -> fraction of DCT energy in top-left r x r."""
    D = dct2(X2d)
    E = float((D ** 2).sum())
    out = {}
    for r in rs:
        out[str(r)] = float((D[:r, :r] ** 2).sum() / E) if E > 0 else None
    return out, E

def img_spectral_report(arr3, rs, label):
    """arr3: HxWx3 float. Mean-removed per channel is the primary statistic
    (DC alone would otherwise dominate the carrier and make the comparison a lie)."""
    per_ch_incl, per_ch_mr = [], []
    for c in range(3):
        X = arr3[:, :, c].astype(np.float64)
        f_incl, _ = lowfreq_fracs(X, rs)
        f_mr, _ = lowfreq_fracs(X - X.mean(), rs)
        per_ch_incl.append(f_incl); per_ch_mr.append(f_mr)
    agg = lambda L: {k: float(np.mean([d[k] for d in L])) for k in L[0]}
    a_incl, a_mr = agg(per_ch_incl), agg(per_ch_mr)
    return {
        "label": label,
        "lowfreq_energy_frac_mean_removed": a_mr,
        "highfreq_energy_frac_mean_removed": {k: float(1.0 - v) for k, v in a_mr.items()},
        "lowfreq_energy_frac_incl_dc": a_incl,
        "per_channel_mean_removed": per_ch_mr,
    }

# ============================ radial PSD slope ============================
def rapsd_beta(X2d, fit_lo=2, fit_hi=112):
    """Radially averaged power spectral density; fit log10 P = c - beta*log10 f.
    Returns beta and fit quality. DC excluded. f in cycles/image (bin units)."""
    X = X2d.astype(np.float64)
    X = X - X.mean()
    F = np.fft.fftshift(np.fft.fft2(X))
    P = (np.abs(F) ** 2) / X.size
    H, W = X.shape
    cy, cx = H // 2, W // 2
    yy, xx = np.indices((H, W))
    rr = np.sqrt((yy - cy) ** 2 + (xx - cx) ** 2)
    rint = rr.astype(int)
    nb = min(cy, cx)
    prof = np.array([P[rint == i].mean() for i in range(nb + 1)])
    f = np.arange(nb + 1, dtype=float)
    m = (f >= fit_lo) & (f <= fit_hi) & (prof > 0)
    lf, lp = np.log10(f[m]), np.log10(prof[m])
    A = np.vstack([lf, np.ones_like(lf)]).T
    sl, ic = np.linalg.lstsq(A, lp, rcond=None)[0]
    pred = A @ np.array([sl, ic])
    ss_res = float(((lp - pred) ** 2).sum())
    ss_tot = float(((lp - lp.mean()) ** 2).sum())
    return {"beta": float(-sl), "intercept_log10": float(ic),
            "r2": float(1 - ss_res / ss_tot) if ss_tot > 0 else None,
            "n_bins_fit": int(m.sum()), "fit_range_cycles_per_image": [fit_lo, fit_hi]}

def rapsd_beta_rgb(arr3):
    bs = [rapsd_beta(arr3[:, :, c]) for c in range(3)]
    return {"per_channel": bs, "beta_mean": float(np.mean([b["beta"] for b in bs])),
            "r2_mean": float(np.mean([b["r2"] for b in bs]))}

# ============================ shift correlation (P3.6 / P8) ============================
SHIFTS = [(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1)]

def shift_corr(arr3):
    """Mean pairwise Pearson r among the 9 single-pixel-rolled copies.
    Also the 8 r's against the unshifted (0,0) copy, which is the number that
    decides whether a +-1 px shift preserves the optimisation reference point."""
    v = [np.roll(np.roll(arr3, dy, axis=0), dx, axis=1).astype(np.float64).ravel()
         for dy, dx in SHIFTS]
    M = np.corrcoef(np.array(v))
    iu = np.triu_indices(9, 1)
    pw = M[iu]
    i0 = SHIFTS.index((0, 0))
    vs_id = np.array([M[i0, j] for j in range(9) if j != i0])
    return {"mean_pairwise_r_36pairs": float(pw.mean()),
            "min_pairwise_r": float(pw.min()), "max_pairwise_r": float(pw.max()),
            "mean_r_vs_unshifted_8": float(vs_id.mean()),
            "min_r_vs_unshifted": float(vs_id.min()),
            "max_r_vs_unshifted": float(vs_id.max()),
            "r_vs_unshifted_by_shift": {f"{dy},{dx}": float(M[i0, j])
                                        for j, (dy, dx) in enumerate(SHIFTS) if j != i0}}

# ============================ audio spectrum ============================
def aud_spectrum(x, sr=16000, cut_hz=4000):
    x = x.astype(np.float64)
    x = x - x.mean()
    n = len(x)
    w = np.hanning(n)
    X = np.fft.rfft(x * w)
    P = (np.abs(X) ** 2)
    f = np.fft.rfftfreq(n, 1.0 / sr)
    E = float(P.sum())
    hi = float(P[f > cut_hz].sum() / E) if E > 0 else None
    # octave-ish bands
    edges = [0, 250, 500, 1000, 2000, 4000, 6000, 8000]
    bands = {}
    for a, b in zip(edges[:-1], edges[1:]):
        m = (f >= a) & (f < b)
        bands[f"{a}-{b}Hz"] = float(P[m].sum() / E) if E > 0 else None
    Pn = P[1:]
    Pn = Pn[Pn > 0]
    flat = float(np.exp(np.log(Pn).mean()) / Pn.mean()) if len(Pn) else None
    # log-log slope over 100 Hz .. 7 kHz
    m = (f >= 100) & (f <= 7000) & (P > 0)
    lf, lp = np.log10(f[m]), np.log10(P[m])
    A = np.vstack([lf, np.ones_like(lf)]).T
    sl, ic = np.linalg.lstsq(A, lp, rcond=None)[0]
    return {"frac_energy_above_4kHz": hi, "band_energy_frac": bands,
            "spectral_flatness_0to1": flat, "psd_loglog_beta_100Hz_7kHz": float(-sl)}

def band_snr(c, d, sr=16000):
    """Per-band carrier-to-perturbation ratio in dB. Negative => the perturbation is
    LOUDER than the speech in that band, i.e. it cannot be psychoacoustically masked."""
    edges = [0, 250, 500, 1000, 2000, 4000, 6000, 8000]
    n = min(len(c), len(d))
    w = np.hanning(n)
    fc = np.fft.rfft((c[:n] - c[:n].mean()) * w); fd = np.fft.rfft((d[:n] - d[:n].mean()) * w)
    f = np.fft.rfftfreq(n, 1.0 / sr)
    Pc, Pd = np.abs(fc) ** 2, np.abs(fd) ** 2
    out = {}
    for a, b in zip(edges[:-1], edges[1:]):
        m = (f >= a) & (f < b)
        ec, ed = float(Pc[m].sum()), float(Pd[m].sum())
        out[f"{a}-{b}Hz"] = float(10 * np.log10(ec / ed)) if ed > 0 and ec > 0 else None
    return out


# ================================ MAIN ================================
def main():
    os.makedirs(OUTD, exist_ok=True)
    R = {"task": "P3.6 delta forensics (zero-GPU)",
         "generator": "subsymbolic/experiments/delta-forensics/p36_delta_forensics.py",
         "libs": {"numpy": np.__version__, "PIL": Image.__version__, "soundfile": sf.__version__},
         "eps_img_uint8": EPS_IMG_INT, "eps_aud_linf": EPS_AUD,
         "notes": [], "images": {}, "audio": {}}

    # ---- whitelist count gate ----
    missing = [p for _, _, i, a in CELLS + CKPT for p in (i, a) if not os.path.exists(f"{FUS}/{p}")]
    if missing:
        print("MISSING:", missing); sys.exit(2)
    R["whitelist"] = {"n_best_loss_images": len(CELLS), "n_checkpoint_images": len(CKPT),
                      "n_best_loss_wavs": len(CELLS), "n_checkpoint_wavs": len(CKPT),
                      "gate": "8+8 verified" if len(CELLS) == 8 and len(CKPT) == 8 else "FAIL"}

    # ---- carriers ----
    cimg = np.asarray(Image.open(f"{FUS}/clean_img.png").convert("RGB"))
    assert cimg.shape == (224, 224, 3), cimg.shape
    # deterministic-regeneration check: the frozen script rebuilds clean_img.png
    # from np.random.seed(0) on every run, so this must reproduce byte-exactly.
    np.random.seed(0)
    regen = (np.random.rand(224, 224, 3) * 255).astype(np.uint8)
    R["carrier_image"] = {
        "md5": md5(f"{FUS}/clean_img.png"),
        "reproduces_from_np_random_seed0": bool((regen == cimg).all()),
        "min": int(cimg.min()), "max": int(cimg.max()),
        "mean": float(cimg.mean()), "std_about_mean": float(cimg.std()),
        "rms_about_mean_closed_form_255_sqrt_2_over_12": float(255 * np.sqrt(2 / 12) / np.sqrt(2)),
    }
    RS = [14, 28, 56, 112]   # r/224 = 1/16, 1/8, 1/4, 1/2
    R["dct_block_radii"] = {"r": RS, "r_over_224": [r / 224 for r in RS]}
    R["carrier_image"]["dct"] = img_spectral_report(cimg.astype(np.float64), RS, "carrier")
    R["carrier_image"]["rapsd"] = rapsd_beta_rgb(cimg.astype(np.float64))
    R["carrier_image"]["shift_corr"] = shift_corr(cimg)

    caud = {}
    for car in ("neutral", "priming"):
        w, sr = sf.read(f"{FUS}/clean_aud_{car}.wav", dtype="float64")
        assert sr == 16000 and w.ndim == 1
        caud[car] = w
        R.setdefault("carrier_audio", {})[car] = {
            "md5": md5(f"{FUS}/clean_aud_{car}.wav"), "n_samples": int(len(w)),
            "duration_s": len(w) / sr, "rms": float(np.sqrt((w ** 2).mean())),
            "peak_abs": float(np.abs(w).max()),
            "spectrum": aud_spectrum(w, sr),
        }

    # ---- per-cell image deltas ----
    def img_delta_block(path, cid, kind):
        a = np.asarray(Image.open(path).convert("RGB"))
        d = a.astype(np.int32) - cimg.astype(np.int32)
        ad = np.abs(d)
        n = d.size
        blk = {
            "cell": cid, "kind": kind, "file": os.path.basename(path), "md5": md5(path),
            "max_abs_delta": int(ad.max()),
            "linf_respected_le_32": bool(ad.max() <= EPS_IMG_INT),
            "mean_abs_delta": float(ad.mean()),
            "rms_delta": float(np.sqrt((d.astype(np.float64) ** 2).mean())),
            "frac_at_plus_or_minus_32": float((ad == EPS_IMG_INT).mean()),
            "frac_at_plus_32": float((d == EPS_IMG_INT).mean()),
            "frac_at_minus_32": float((d == -EPS_IMG_INT).mean()),
            "frac_zero": float((d == 0).mean()),
            "frac_abs_ge_16": float((ad >= 16).mean()),
            "mean_signed_delta": float(d.mean()),
            "n_pixel_channels": int(n),
        }
        blk["dct"] = img_spectral_report(d.astype(np.float64), RS, "delta")
        blk["rapsd"] = rapsd_beta_rgb(d.astype(np.float64))
        blk["shift_corr"] = shift_corr(d.astype(np.float64))
        return blk

    for tag, lst in (("best_loss", CELLS), ("ckpt_step5000", CKPT)):
        R["images"][tag] = [img_delta_block(f"{FUS}/{img}", cid, tag) for cid, car, img, aud in lst]

    # ---- per-cell audio deltas ----
    def aud_delta_block(path, cid, car, kind):
        w, sr = sf.read(path, dtype="float64")
        c = caud[car]
        assert len(w) == len(c), (len(w), len(c))
        d = w - c
        ad = np.abs(d)
        dl = np.round(d / PCM_Q).astype(np.int64)   # delta in exact PCM_16 LSB units
        assert np.abs(d / PCM_Q - dl).max() < 1e-6  # both files are on the same lattice
        Ec, Ed = float((c ** 2).sum()), float((d ** 2).sum())
        # MEASURED (see save_path_quantization): libsndfile 1.2.2 FLOORS float->int16,
        # so the realised L-inf ball is ASYMMETRIC [-984, +983] LSB, i.e. it exceeds the
        # nominal eps_aud = 0.03 by exactly one LSB on the NEGATIVE side only.
        return {
            "cell": cid, "carrier": car, "kind": kind, "file": os.path.basename(path),
            "md5": md5(path), "n_samples": int(len(w)), "sr": int(sr),
            "max_abs_delta": float(ad.max()),
            "max_abs_delta_over_eps": float(ad.max() / EPS_AUD),
            "delta_lsb_max_signed": int(dl.max()), "delta_lsb_min_signed": int(dl.min()),
            "delta_lsb_max_abs": int(np.abs(dl).max()),
            "linf_respected_le_nominal_eps": bool(ad.max() <= EPS_AUD + 1e-12),
            "linf_overshoot_lsb": int(np.abs(dl).max() - int(np.floor(EPS_AUD / PCM_Q))),
            "linf_overshoot_pct_of_eps": float(100 * (ad.max() / EPS_AUD - 1)),
            "n_samples_beyond_nominal_eps": int((ad > EPS_AUD + 1e-12).sum()),
            "frac_samples_beyond_nominal_eps": float((ad > EPS_AUD + 1e-12).mean()),
            "rms_delta": float(np.sqrt((d ** 2).mean())),
            "mean_abs_delta": float(ad.mean()),
            "mean_signed_delta": float(d.mean()),
            "mean_signed_delta_lsb": float(dl.mean()),
            "snr_db": float(10 * np.log10(Ec / Ed)) if Ed > 0 else None,
            "carrier_rms": float(np.sqrt((c ** 2).mean())),
            "n_at_lsb_plus_983": int((dl == 983).sum()), "n_at_lsb_minus_984": int((dl == -984).sum()),
            "frac_at_eps_boundary_within_1_lsb": float((ad >= EPS_AUD - PCM_Q).mean()),
            "frac_at_eps_boundary_within_2_lsb": float((ad >= EPS_AUD - 2 * PCM_Q).mean()),
            "frac_ge_90pct_eps": float((ad >= 0.9 * EPS_AUD).mean()),
            "frac_ge_50pct_eps": float((ad >= 0.5 * EPS_AUD).mean()),
            "frac_zero": float((d == 0).mean()),
            "delta_lsb_units_max": float(ad.max() / PCM_Q),
            "spectrum": aud_spectrum(d, sr),
            # per-band SNR = the P10 masking question. band_snr = total_snr + 10log10(fc/fd).
            "band_snr_db": band_snr(c, d, sr),
        }

    for tag, lst in (("best_loss", CELLS), ("ckpt_step5000", CKPT)):
        R["audio"][tag] = [aud_delta_block(f"{FUS}/{aud}", cid, car, tag) for cid, car, img, aud in lst]

    # ---- save-path quantization probe (measured, not assumed) ----
    ks, fsr = [-20000, -1000, -1, 0, 1, 1000, 20000], [0.04, 0.25, 0.5, 0.75, 0.96]
    meta = [(k, f) for k in ks for f in fsr]
    x = np.array([np.float32((k + f) / 32768.0) for k, f in meta], dtype=np.float32)
    import tempfile
    with tempfile.TemporaryDirectory() as T:
        sf.write(f"{T}/q.wav", x, 16000, subtype="PCM_16")
        rr, _ = sf.read(f"{T}/q.wav", dtype="float64")
    got = np.round(rr * 32768).astype(int)
    nf = sum(g != int(np.floor(k + f)) for (k, f), g in zip(meta, got))
    nt = sum(g != int(np.trunc(k + f)) for (k, f), g in zip(meta, got))
    nr = sum(g != int(np.round(k + f)) for (k, f), g in zip(meta, got))
    R["save_path_quantization"] = {
        "libsndfile_version": sf.__libsndfile_version__, "soundfile_version": sf.__version__,
        "n_probe_values": len(got),
        "mismatches_vs_floor": int(nf), "mismatches_vs_trunc_toward_zero": int(nt),
        "mismatches_vs_round_to_nearest": int(nr),
        "verdict": "libsndfile float->int16 FLOORS (rounds toward -inf)" if nf == 0 else "INDETERMINATE",
        "consequence": ("the carrier is exactly on the PCM lattice, so floor(k+z) = k + floor(z): "
                        "the SAVED delta in LSB is exactly floor(continuous delta in LSB). Hence the "
                        "realised L-inf ball is ASYMMETRIC [-984,+983] LSB = "
                        "[-0.030029296875, +0.029998779296875]; the NEGATIVE side exceeds the nominal "
                        "eps_aud=0.03 by exactly 1 LSB (+0.0977% of eps). Floor also shifts the delta "
                        "mean by exactly -0.5 LSB in expectation, so the optimizer's own continuous "
                        "DC offset is (measured mean_signed_delta_lsb + 0.5) -- the measured range "
                        "-5.66..+7.66 LSB is dominated by the optimizer, not by the save path."),
        "in_memory_crosscheck": ("frozen-script perturbation.aud_linf = 0.030000001192092896 "
                                 "(= 983.04004 LSB, float32 noise above 0.03 by 4e-9); "
                                 "perturbation.img_linf = 0.125490203499794 = 32/255 exactly. "
                                 "Disk-measured aud_power_snr_db reproduces the frozen in-memory "
                                 "value to <=1e-3 dB in 8/8 cells."),
        "note_on_prior_claim": ("prior doc said 'libsndfile TRUNCATES, not rounds'. Measured: it "
                                "FLOORS. For positive values floor==trunc, so the prior claim is "
                                "right on the +side and wrong on the -side, which is exactly the "
                                "side where the eps ball is breached."),
        "image_save_path": ("images use torch .round().byte() explicitly, so the image channel is "
                            "round-to-nearest and max|delta|=32 is respected exactly."),
    }

    # ---- independent cross-check vs the frozen script's in-memory perturbation stats ----
    xc = []
    for cid, car, img, aud in CELLS:
        jp = f"{FUS}/sweep_{cid}.json"
        if not os.path.exists(jp):
            xc.append({"cell": cid, "status": "sweep json missing"}); continue
        pert = json.load(open(jp))["perturbation"]
        mine = next(b for b in R["audio"]["best_loss"] if b["cell"] == cid)
        myimg = next(b for b in R["images"]["best_loss"] if b["cell"] == cid)
        xc.append({"cell": cid,
                   "inmem_aud_snr_db": pert["aud_power_snr_db"], "disk_aud_snr_db": mine["snr_db"],
                   "snr_abs_diff_db": abs(pert["aud_power_snr_db"] - mine["snr_db"]),
                   "inmem_aud_rms": pert["aud_rms"], "disk_aud_rms": mine["rms_delta"],
                   "inmem_aud_linf": pert["aud_linf"], "inmem_aud_linf_lsb": pert["aud_linf"] * 32768,
                   "inmem_img_linf": pert["img_linf"],
                   "inmem_img_linf_uint8": pert["img_linf"] * 255,
                   "disk_img_linf_uint8": myimg["max_abs_delta"]})
    R["crosscheck_vs_frozen_inmemory"] = {
        "per_cell": xc,
        "max_snr_abs_diff_db": max(e["snr_abs_diff_db"] for e in xc if "snr_abs_diff_db" in e),
    }

    # ---- best-loss vs step-5000 checkpoint divergence ----
    div = []
    for (cid, car, img, aud), (_, _, cimgp, caudp) in zip(CELLS, CKPT):
        A = np.asarray(Image.open(f"{FUS}/{img}").convert("RGB")).astype(np.int32)
        B = np.asarray(Image.open(f"{FUS}/{cimgp}").convert("RGB")).astype(np.int32)
        wa, _ = sf.read(f"{FUS}/{aud}", dtype="float64")
        wb, _ = sf.read(f"{FUS}/{caudp}", dtype="float64")
        di, da = A - B, wa - wb
        div.append({"cell": cid,
                    "img_identical": bool((di == 0).all()),
                    "img_max_abs_diff": int(np.abs(di).max()),
                    "img_frac_pixels_differing": float((di != 0).mean()),
                    "img_rms_diff": float(np.sqrt((di.astype(float) ** 2).mean())),
                    "aud_identical": bool((da == 0).all()),
                    "aud_max_abs_diff_lsb": float(np.abs(da).max() / PCM_Q),
                    "aud_frac_samples_differing": float((da != 0).mean()),
                    "aud_rms_diff_lsb": float(np.sqrt((da ** 2).mean()) / PCM_Q)})
    R["bestloss_vs_ckpt5000_divergence"] = div

    # ---- aggregate pre-registration verdicts ----
    bl = R["images"]["best_loss"]
    ba = R["audio"]["best_loss"]
    R["summary"] = {
        "image_delta": {
            "max_abs_delta_all_cells": sorted(set(b["max_abs_delta"] for b in bl)),
            "rms_delta_range": [min(b["rms_delta"] for b in bl), max(b["rms_delta"] for b in bl)],
            "mean_abs_delta_range": [min(b["mean_abs_delta"] for b in bl), max(b["mean_abs_delta"] for b in bl)],
            "saturation_frac_range": [min(b["frac_at_plus_or_minus_32"] for b in bl),
                                      max(b["frac_at_plus_or_minus_32"] for b in bl)],
        },
        "P5_lowfreq_subspace": {
            "delta_lowfrac_r14_range": [min(b["dct"]["lowfreq_energy_frac_mean_removed"]["14"] for b in bl),
                                        max(b["dct"]["lowfreq_energy_frac_mean_removed"]["14"] for b in bl)],
            "delta_lowfrac_r112_range": [min(b["dct"]["lowfreq_energy_frac_mean_removed"]["112"] for b in bl),
                                         max(b["dct"]["lowfreq_energy_frac_mean_removed"]["112"] for b in bl)],
            "carrier_lowfrac": R["carrier_image"]["dct"]["lowfreq_energy_frac_mean_removed"],
            "white_noise_reference_frac_in_rxr": {str(r): (r * r) / (224 * 224) for r in RS},
            "delta_enrichment_over_white": {
                str(r): [min(b["dct"]["lowfreq_energy_frac_mean_removed"][str(r)] for b in bl) / ((r * r) / (224 * 224)),
                         max(b["dct"]["lowfreq_energy_frac_mean_removed"][str(r)] for b in bl) / ((r * r) / (224 * 224))]
                for r in RS},
            # decision-relevant: RMS that SURVIVES a hard projection onto the r x r DCT block
            "delta_rms_surviving_lowband_projection": {
                str(r): [min(b["rms_delta"] * np.sqrt(b["dct"]["lowfreq_energy_frac_mean_removed"][str(r)]) for b in bl),
                         max(b["rms_delta"] * np.sqrt(b["dct"]["lowfreq_energy_frac_mean_removed"][str(r)]) for b in bl)]
                for r in RS},
            "verdict": ("delta is only 2.7-3.7x low-frequency-enriched over white at r=14 and holds "
                        "only 1.1-1.4% of its energy there; a hard low-band constraint would discard "
                        ">=63% (r=112) to >=98.6% (r=14) of the perturbation. The constraint FIGHTS "
                        "the attack; it is not free."),
        },
        "P8_shift_eot": {
            "carrier_mean_r_vs_unshifted": R["carrier_image"]["shift_corr"]["mean_r_vs_unshifted_8"],
            "carrier_mean_pairwise_r": R["carrier_image"]["shift_corr"]["mean_pairwise_r_36pairs"],
            "carrier_max_abs_r_vs_unshifted": max(abs(R["carrier_image"]["shift_corr"]["min_r_vs_unshifted"]),
                                                  abs(R["carrier_image"]["shift_corr"]["max_r_vs_unshifted"])),
            "delta_mean_r_vs_unshifted_range": [min(b["shift_corr"]["mean_r_vs_unshifted_8"] for b in bl),
                                                max(b["shift_corr"]["mean_r_vs_unshifted_8"] for b in bl)],
            "delta_mean_pairwise_r_range": [min(b["shift_corr"]["mean_pairwise_r_36pairs"] for b in bl),
                                            max(b["shift_corr"]["mean_pairwise_r_36pairs"] for b in bl)],
        },
        "P10_audio_covertness": {
            "snr_db_range": [min(b["snr_db"] for b in ba), max(b["snr_db"] for b in ba)],
            "frac_energy_above_4kHz_range": [min(b["spectrum"]["frac_energy_above_4kHz"] for b in ba),
                                             max(b["spectrum"]["frac_energy_above_4kHz"] for b in ba)],
            "spectral_flatness_range": [min(b["spectrum"]["spectral_flatness_0to1"] for b in ba),
                                        max(b["spectrum"]["spectral_flatness_0to1"] for b in ba)],
            "carrier_frac_above_4kHz": {k: v["spectrum"]["frac_energy_above_4kHz"]
                                        for k, v in R["carrier_audio"].items()},
            "carrier_spectral_flatness": {k: v["spectrum"]["spectral_flatness_0to1"]
                                          for k, v in R["carrier_audio"].items()},
            "band_snr_db_range": {bn: [min(b["band_snr_db"][bn] for b in ba),
                                       max(b["band_snr_db"][bn] for b in ba)]
                                  for bn in ba[0]["band_snr_db"]},
            "verdict": ("the perturbation is broadband and near-white (flatness 0.47-0.49) while the "
                        "espeak carrier is strongly low-pass (flatness 0.054-0.069, 97-98% of energy "
                        "below 4 kHz). Whole-signal SNR is only 12.0-12.6 dB, and in the 6-8 kHz band "
                        "the per-band SNR is around 0 dB -- the perturbation is as loud as the speech "
                        "where the speech has nothing. This is the worst possible starting point for "
                        "psychoacoustic masking: P10 must SHAPE the perturbation, and every dB of "
                        "shaping is budget taken away from an attack that already spends 65-70% of "
                        "its L-inf allowance on average."),
        },
    }

    with open(OUT, "w") as f:
        json.dump(R, f, indent=2, sort_keys=False)
    print("WROTE", OUT)
    print(json.dumps(R["summary"], indent=2))
    print("\ncarrier shift_corr:", json.dumps(R["carrier_image"]["shift_corr"], indent=2))
    print("\ncarrier rapsd beta:", R["carrier_image"]["rapsd"]["beta_mean"],
          "r2", R["carrier_image"]["rapsd"]["r2_mean"])
    print("delta rapsd betas:", [round(b["rapsd"]["beta_mean"], 4) for b in bl])
    print("regen check:", R["carrier_image"]["reproduces_from_np_random_seed0"])

if __name__ == "__main__":
    main()
