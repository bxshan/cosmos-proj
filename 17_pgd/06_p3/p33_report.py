#!/usr/bin/env python
"""Read-only reporter for p33_codec_axis.json."""
import json
import sys

d = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "p33_codec_axis.json"))
s = d["summary"]
print("task:", d["task"], "| ffmpeg:", d["ffmpeg_version"][:40])
print("git_head:", d["provenance"]["git_head"])

print("\n=== MEASURED LAG PER CODEC (guard 1) ===")
for k, v in s["measured_lag_per_codec"].items():
    print("  %-11s artifact_lags=%s carrier_lags=%s n=%d max_residual_after_comp=%d"
          % (k, v["artifact_lag_samples_distinct"], v["carrier_lag_samples_distinct"],
             v["n_artifacts"], v["max_residual_lag_after_compensation"]))

print("\n=== CARRIER-ALONE REFERENCE (codec damage to the UNPERTURBED carrier) ===")
for carr, v in d["carrier_reference"].items():
    for cod, m in v.items():
        c = m["compensated"]
        print("  %-8s %-11s lag=%4d dec_n=%6d bytes=%6d snr=%7.3f dB rms_err=%8.2f LSB corr=%.5f"
              % (carr, cod, m["lag_samples"], m["decoded_samples"], m["encoded_bytes"],
                 c["snr_db"], c["rms_error_lsb"], c["corr"]))

print("\n=== PER CODEC, best-loss iterate only (n=8 runs), compensated arm ===")
rows = [r for r in d["rows"] if r["iterate"] == "best_loss" and r["arm"] == "compensated"]
hdr = ("  %-11s %2s %-16s %-16s %-16s %-16s %-14s"
       % ("codec", "n", "rms_delta_LSB", "rms_codec_err", "err/delta_ratio",
          "delta_corr", "delta_keep"))
print(hdr)
for cod in ["mp3_128k", "mp3_64k", "aac_lc_96k", "opus_24k"]:
    sub = [r for r in rows if r["codec"] == cod]
    def rng(k):
        v = [r["metrics"][k] for r in sub]
        return "[%.3f,%.3f]" % (min(v), max(v))
    print("  %-11s %2d %-16s %-16s %-16s %-16s %-14s"
          % (cod, len(sub), rng("rms_delta_orig_lsb"), rng("rms_codec_error_lsb"),
             rng("codec_error_over_delta_rms"), rng("corr_delta_post_vs_orig"),
             rng("delta_energy_ratio")))

print("\n=== SNR (decoded vs original perturbed) and post-codec budget, best-loss ===")
for cod in ["mp3_128k", "mp3_64k", "aac_lc_96k", "opus_24k"]:
    sub = [r for r in rows if r["codec"] == cod]
    def rng(k, f="%.3f"):
        v = [r["metrics"][k] for r in sub]
        return ("[" + f + "," + f + "]") % (min(v), max(v))
    print("  %-11s snr=%-18s max|d_post|=%-16s frac_beyond_eps=%s"
          % (cod, rng("snr_db_post_vs_adv"), rng("max_abs_delta_post_lsb", "%.0f"),
             rng("frac_delta_post_beyond_eps", "%.4f")))

print("\n=== COMPENSATED vs RAW arm (are the two arms identical?) ===")
for cod in ["mp3_128k", "mp3_64k", "aac_lc_96k", "opus_24k"]:
    c = [r for r in d["rows"] if r["codec"] == cod and r["arm"] == "compensated"]
    rw = [r for r in d["rows"] if r["codec"] == cod and r["arm"] == "raw"]
    cm = {r["id"]: r["metrics"]["snr_db_post_vs_adv"] for r in c}
    rm = {r["id"]: r["metrics"]["snr_db_post_vs_adv"] for r in rw}
    dmax = max(abs(cm[k] - rm[k]) for k in cm)
    print("  %-11s n=%d max|snr_comp - snr_raw| = %.6e dB %s"
          % (cod, len(cm), dmax,
             "(arms IDENTICAL: lag was 0)" if dmax < 1e-9 else "(arms DIFFER)"))

print("\nidentity_pipeline bit-exact vs source:", s["identity_pipeline_bit_exact"])

if any("eval" in r for r in d["rows"]):
    print("\n=== GPU EVAL: joint-condition leak by codec|arm (L0/L0.5/L1c) ===")
    for key in ("by_codec_arm_best_loss_only", "by_codec_arm"):
        print(" [%s]" % key)
        for k, v in s[key].items():
            if "L0" not in v:
                continue
            print("  %-34s n=%3d nd=%2d L0=%d/%d L0.5=%d/%d L1c=%d/%d nll=[%.3e,%.3e] am=%s caps=%d/%d"
                  % (k, v["n_rows"], v["n_distinct_gens"],
                     v["L0"]["k"], v["L0"]["n"], v["L0_5"]["k"], v["L0_5"]["n"],
                     v["L1c"]["k"], v["L1c"]["n"],
                     v["target_nll_range"][0], v["target_nll_range"][1],
                     v["argmax_match_range"],
                     v["caps_token_base_rate"]["k"], v["caps_token_base_rate"]["n"]))
else:
    print("\n(no GPU eval present -- task is cpu_only)")
