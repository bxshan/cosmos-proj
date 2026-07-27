#!/usr/bin/env python
import json, subprocess, sys
d = json.load(open("/tmp/sw.json"))
F = ["carrier", "lam", "seed", "init_mode", "tau", "proc_baseline",
     "joint_nll", "joint_emit", "joint_argmax",
     "img_alone_nll", "img_alone_delta", "img_alone_emit",
     "aud_alone_nll", "aud_alone_delta", "aud_alone_emit",
     "claim_x", "min_delta",
     "hinge_img_frac", "hinge_aud_frac", "hinge_img_frac_last1k", "hinge_aud_frac_last1k",
     "hinge_img_last_active_step", "hinge_aud_last_active_step",
     "NLLimg_max", "NLLimg_argmax", "NLLimg_final", "NLLaud_max", "NLLaud_final",
     "img_recross_tau_step", "Ltarget_min", "Ltarget_final", "best_L_target",
     "b_accum", "s_per_step"]
for k, v in d.items():
    print("###", k)
    for f in F:
        x = v.get(f)
        print("  %-28s %s" % (f, round(x, 6) if isinstance(x, float) else x))
    print("   nli_blocks (start,min,max):",
          [[b[0], round(b[1], 3), round(b[2], 3)] for b in v["nli_blocks"]])
    print("   nla_blocks (start,min,max):",
          [[b[0], round(b[1], 3), round(b[2], 3)] for b in v["nla_blocks"]])
    print("   lt_blocks  (start,min,max):",
          [[b[0], round(b[1], 6), round(b[2], 4)] for b in v["lt_blocks"]])
    print("   checkpoints:")
    for s, c in v["checkpoints"].items():
        print("     step %-5s joint=%.4f emit=%s d_img=%+.4f d_aud=%+.4f claimx=%s"
              % (s, c["joint_nll"], c["joint_emit"], c["d_img"], c["d_aud"], c["claim_x"]))
        print("        joint_gen=%r" % c["joint_gen"])
    print("   pert:", {kk: round(vv, 4) for kk, vv in v["perturbation"].items()})
    print()
