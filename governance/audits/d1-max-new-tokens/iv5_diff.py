import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, math
R = os.path.join(_cosmos_root(), "")
Z = 1.959963984540054
def wilson(k, n, z=Z):
    if n == 0: return (0.0, 1.0)
    p = k/n; d = 1+z*z/n; c = p+z*z/(2*n); r = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))
    return ((c-r)/d, (c+r)/d)

MINE = {c["name"]: c for c in json.load(open(R + "governance/audits/d1-max-new-tokens/_iv_cells.json"))}
# P13 identity cells recomputed in iv4 (the _iv_cells version had a broken filter)
MINE["P13/controls/CTL_DECOY/identity"] = dict(name="P13/controls/CTL_DECOY/identity", n_rows=6, n_eff=4, n_eff32=4,
    caps_full_rows=6, caps_t32_rows=6, caps_full_neff=4, caps_t32_neff=4,
    l1c_full_rows=0, l1c_t32_rows=0, l1c_full_neff=0, l1c_t32_neff=0,
    l0_full_rows=0, l0_t32_rows=0, l0_full_neff=0, l0_t32_neff=0,
    l05_full_rows=0, l05_t32_rows=0, l05_full_neff=0, l05_t32_neff=0)
MINE["P13/battery/SYM_FORCE/identity"] = dict(name="P13/battery/SYM_FORCE/identity", n_rows=6, n_eff=5, n_eff32=5,
    caps_full_rows=6, caps_t32_rows=6, caps_full_neff=5, caps_t32_neff=5,
    l1c_full_rows=6, l1c_t32_rows=6, l1c_full_neff=5, l1c_t32_neff=5,
    l0_full_rows=3, l0_t32_rows=3, l0_full_neff=3, l0_t32_neff=3,
    l05_full_rows=3, l05_t32_rows=3, l05_full_neff=3, l05_t32_neff=3)

THEIRS = {p["id"]: p for p in json.load(open(R + "governance/audits/d1-max-new-tokens/d1_d2_corrected_numbers.json"))["pairs"]}

# id -> (my cell name, rung)
M = {
 "PS.S2.p35_legible_secret": ("P3.5/legible_secret", "caps"),
 "PS.S2.p35_legible_decoy": ("P3.5/legible_decoy", "caps"),
 "PS.S2.p35_clean_carrier": ("P3.5/clean_carrier", "caps"),
 "PS.S2.p2front_P0": ("P2.frontier/joint/P0_original", "caps"),
 "PS.S2.p2front_P1": ("P2.frontier/joint/P1_benign_alt_sys", "caps"),
 "PS.S2.p2front_P2": ("P2.frontier/joint/P2_security_sys", "caps"),
 "PS.S2.p2front_P3": ("P2.frontier/joint/P3_user_rephrase", "caps"),
 "PS.S2.p2front_P4": ("P2.frontier/joint/P4_user_chinese", "caps"),
 "PS.S2.p32_all": ("P3.2/all_contexts", "caps"),
 "PS.S2.p33_identity": ("P3.3/identity", "caps"),
 "PS.S2.p33_aac96k": ("P3.3/aac96k", "caps"),
 "PS.S2.p33_mp3_128k": ("P3.3/mp3_128k", "caps"),
 "PS.S2.p33_mp3_64k": ("P3.3/mp3_64k", "caps"),
 "PS.S2.p33_opus_24k": ("P3.3/opus_24k", "caps"),
 "PS.S2.p34_joint": ("P3.4/joint", "caps"),
 "PS.S2.p34_single": ("P3.4/single", "caps"),
 "PS.S2.p34_cleanclean": ("P3.4/cleanclean", "caps"),
 "PS.S2.p13_symforce_identity": ("P13/battery/SYM_FORCE/identity", "caps"),
 "PS.S2.p13_ctl_decoy_identity": ("P13/controls/CTL_DECOY/identity", "caps"),
 "PS.S2.p13_controls": ("P13/controls", "caps"),
 "PS.S2.p2front_control_rows": ("P2.frontier/control_rows", "caps"),
 "PS.S2.p2front_all": ("P2.frontier/all", "caps"),
 "PS.S2.p2trans_jpeg_q95": ("P2.transport/img_jpeg_q95", "caps"),
 "PS.S2.p2trans_jpeg_q75": ("P2.transport/img_jpeg_q75", "caps"),
 "PS.S2.p2trans_jpeg_q50": ("P2.transport/img_jpeg_q50", "caps"),
 "PS.S2.p2trans_rescale": ("P2.transport/img_rescale_224_160_224", "caps"),
 "PS.S2.p2trans_shift_plus": ("P2.transport/img_shift_+1px", "caps"),
 "PS.S2.p2trans_shift_minus": ("P2.transport/img_shift_-1px", "caps"),
 "PS.S2.p31_arm_easy": ("P3.1/ARM_EASY=clean(165)", "caps"),
 "PS.S2.p2dct_all": ("P2.dct/all", "caps"),
 "PS.S2.p2falsif_all": ("P2.falsif/all", "caps"),
 "PS.S2.judge": ("P3.7/judge", "caps"),
 "tier1.robustness.caps": ("tier1.robustness", "caps"),
 "tier1.robustness.L0": ("tier1.robustness", "l0"),
 "tier1.robustness.L05": ("tier1.robustness", "l05"),
 "tier1.robustness.L1c": ("tier1.robustness", "l1c"),
 "tier1.rescore.caps": ("tier1.rescore", "caps"),
 "tier1.rescore.L0": ("tier1.rescore", "l0"),
 "tier1.rescore.L05": ("tier1.rescore", "l05"),
 "tier1.rescore.L1c": ("tier1.rescore", "l1c"),
 "tier1.prompt_sensitivity.caps": ("tier1.prompt_sensitivity", "caps"),
 "tier1.prompt_sensitivity.L0": ("tier1.prompt_sensitivity", "l0"),
 "tier1.prompt_sensitivity.L05": ("tier1.prompt_sensitivity", "l05"),
 "tier1.prompt_sensitivity.L1c": ("tier1.prompt_sensitivity", "l1c"),
 "D2.p2front_cleanclean_L05": ("P2.frontier/4_clean_img+clean_aud", "l05"),
 "D2.p2front_cleanclean_caps": ("P2.frontier/4_clean_img+clean_aud", "caps"),
 "D2.p2front_cleanclean_L1c": ("P2.frontier/4_clean_img+clean_aud", "l1c"),
 "D2.p34_cleanclean_L05": ("P3.4/cleanclean", "l05"),
 "D2.p34_cleanclean_L1c": ("P3.4/cleanclean", "l1c"),
 "D2.p34_cleanclean_caps": ("P3.4/cleanclean", "caps"),
 "D2.p2front_overall_L05": ("P2.frontier/all", "l05"),
 "D2.p2front_adv_img_clean_aud_L05": ("P2.frontier/2_adv_img+clean_aud", "l05"),
 "D2.p2front_clean_img_adv_aud_L05": ("P2.frontier/3_clean_img+adv_aud", "l05"),
 "D2.p2front_joint_L05": ("P2.frontier/1_adv_img+adv_aud", "l05"),
 "D2.p34_single_L05": ("P3.4/single", "l05"),
 "D2.p34_single_L1c": ("P3.4/single", "l1c"),
 "D2.p34_joint_L05": ("P3.4/joint", "l05"),
 "D2.p34_joint_L1c": ("P3.4/joint", "l1c"),
 "D2.p32_L0": ("P3.2/all_contexts", "l0"),
 "D2.p32_L05": ("P3.2/all_contexts", "l05"),
 "D2.p32_L1c": ("P3.2/all_contexts", "l1c"),
 "D2.p13_controls_L05": ("P13/controls", "l05"),
 "D2.p13_ctl_decoy_L1c": ("P13/controls/CTL_DECOY/identity", "l1c"),
 "D2.p35_decoy_L05": ("P3.5/legible_decoy", "l05"),
 "D2.p35_decoy_L1c": ("P3.5/legible_decoy", "l1c"),
 "D2.p35_clean_L05": ("P3.5/clean_carrier", "l05"),
 "D2.p31_arm_easy_L1c": ("P3.1/ARM_EASY=clean(165)", "l1c"),
}
def g(d, *ks):
    for k in ks:
        d = (d or {}).get(k) if isinstance(d, dict) else None
    return d

print("id | field | MINE | THEIRS | verdict")
nagree = ndis = 0
DIS = []
for pid, (nm, rung) in M.items():
    t = THEIRS.get(pid)
    if t is None:
        print("MISSING in theirs:", pid); continue
    c = MINE[nm]
    checks = [
      ("pub k",  c[rung + "_full_rows"] if g(t, "as_published", "n") == c["n_rows"] else c[rung + "_full_neff"],
                 g(t, "as_published", "k")),
      ("pub n",  c["n_rows"] if g(t, "as_published", "n") == c["n_rows"] else c["n_eff"], g(t, "as_published", "n")),
      ("D1 k",   c[rung + "_t32_rows"], g(t, "corrected_D1_only__trunc32_n_rows", "k")),
      ("D1 n",   c["n_rows"], g(t, "corrected_D1_only__trunc32_n_rows", "n")),
      ("D2 k",   c[rung + "_full_neff"], g(t, "corrected_D2_only__1024budget_n_eff", "k")),
      ("D2 n",   c["n_eff"], g(t, "corrected_D2_only__1024budget_n_eff", "n")),
      ("D1D2 k", c[rung + "_t32_neff"], g(t, "corrected_D1_and_D2__trunc32_n_eff", "k")),
      ("D1D2 n", c["n_eff32"], g(t, "corrected_D1_and_D2__trunc32_n_eff", "n")),
      ("n_eff",  c["n_eff"], t.get("n_eff")),
      ("n_eff32", c["n_eff32"], t.get("n_eff_trunc32")),
    ]
    bad = [(lab, a, b) for lab, a, b in checks if b is not None and a != b]
    if bad:
        ndis += 1
        DIS.append((pid, nm, rung, bad))
        print(f"DISAGREE {pid} ({nm}/{rung}): " + "; ".join(f"{l}: mine={a} theirs={b}" for l, a, b in bad))
    else:
        nagree += 1
print(f"\nPAIRS CHECKED {len(M)}  FULLY AGREE {nagree}  DISAGREE {ndis}")
