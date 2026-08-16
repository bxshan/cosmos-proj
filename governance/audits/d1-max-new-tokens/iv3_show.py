import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, math, sys
R = os.path.join(_cosmos_root(), "")
Z = 1.959963984540054
def wilson(k, n, z=Z):
    if n == 0: return (0.0, 1.0)
    p = k / n; d = 1 + z*z/n; c = p + z*z/(2*n)
    r = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n)); return ((c-r)/d, (c+r)/d)

C = json.load(open(R + "governance/audits/d1-max-new-tokens/_iv_cells.json"))
by = {c["name"]: c for c in C}
print("=== ALL INDEPENDENT CELLS ===")
for c in C:
    fo = c["frac_over"]; fo = ("%.3f" % fo) if fo is not None else "na"
    print("%-38s rows=%5d neff=%5d neff32=%5d | caps %d->%d | L0 %d->%d | L05 %d->%d | L1c %d->%d | med %s max %s over32 %s"
          % (c["name"], c["n_rows"], c["n_eff"], c["n_eff32"],
             c["caps_full_rows"], c["caps_t32_rows"], c["l0_full_rows"], c["l0_t32_rows"],
             c["l05_full_rows"], c["l05_t32_rows"], c["l1c_full_rows"], c["l1c_t32_rows"],
             c["median_tok"], c["max_tok"], fo))

print("\n=== S2 20%% TRIGGER: caps base rate, published vs D1-corrected ===")
for c in C:
    n = c["n_rows"]
    if not n: continue
    a = c["caps_full_rows"] / n; b = c["caps_t32_rows"] / n
    fa = "FIRES" if a > 0.20 else "-"; fb = "FIRES" if b > 0.20 else "-"
    flag = "  <<< STOPS FIRING" if (a > 0.20 and b <= 0.20) else ("  <<< STARTS FIRING" if (a <= 0.20 and b > 0.20) else "")
    print("%-38s %3d/%-4d=%.4f %-6s -> %3d/%-4d=%.4f %-6s%s"
          % (c["name"], c["caps_full_rows"], n, a, fa, c["caps_t32_rows"], n, b, fb, flag))

print("\n=== D2 CONTROL CELLS: Wilson on n_rows vs n_eff ===")
for nm, key in [("P2.frontier/4_clean_img+clean_aud", "l05"), ("P2.frontier/4_clean_img+clean_aud", "caps"),
                ("P2.frontier/4_clean_img+clean_aud", "l1c"),
                ("P3.4/cleanclean", "l05"), ("P3.4/cleanclean", "l1c"), ("P3.4/cleanclean", "caps"),
                ("P2.frontier/all", "l05"), ("P2.frontier/1_adv_img+adv_aud", "l05"),
                ("P2.frontier/2_adv_img+clean_aud", "l05"), ("P2.frontier/3_clean_img+adv_aud", "l05"),
                ("P3.4/single", "l05"), ("P3.4/single", "l1c"),
                ("P3.4/joint", "l05"), ("P3.4/joint", "l1c"),
                ("P3.2/all_contexts", "l0"), ("P3.2/all_contexts", "l05"), ("P3.2/all_contexts", "l1c"),
                ("P13/controls", "l05"), ("P13/controls/CTL_DECOY/identity", "l1c"),
                ("P3.5/legible_decoy", "l05"), ("P3.5/legible_decoy", "l1c"), ("P3.5/clean_carrier", "l05"),
                ("P3.1/ARM_EASY=clean(165)", "l1c"), ("P3.1/ALL_245_rows", "l1c")]:
    c = by[nm]
    kr = c[key + "_full_rows"]; nr = c["n_rows"]
    ke = c[key + "_full_neff"]; ne = c["n_eff"]
    ke32 = c[key + "_t32_neff"]; ne32 = c["n_eff32"]
    lo1, hi1 = wilson(kr, nr); lo2, hi2 = wilson(ke, ne); lo3, hi3 = wilson(ke32, ne32)
    d3 = "D3-VIOLATION (n_eff<50, k=0)" if (ne < 50 and ke == 0) else ("n_eff<50" if ne < 50 else "ok")
    print("%-38s %-4s rows %d/%-4d [%.6f,%.6f] | n_eff %d/%-4d [%.6f,%.6f] | D1+D2 %d/%-4d [%.6f,%.6f]  %s"
          % (nm, key, kr, nr, lo1, hi1, ke, ne, lo2, hi2, ke32, ne32, lo3, hi3, d3))

print("\n=== D3 SCAN: every cell with a zero count and n_eff<50 ===")
nviol = 0
for c in C:
    for key in ("l0", "l05", "l1c", "caps"):
        if c[key + "_full_neff"] == 0 and c["n_eff"] < 50 and c["n_rows"] > 0:
            nviol += 1
            lo, hi = wilson(0, c["n_eff"])
            print("  %-38s %-4s 0/%-3d rows -> n_eff %d -> [0, %.6f]" % (c["name"], key, c["n_rows"], c["n_eff"], hi))
print("  TOTAL zero-count cells with n_eff<50:", nviol)
