import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json
d = json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/sampled-controls/p31_sampled_controls.json")))
ca = d["control_artifacts"]
print("n control_artifacts =", len(ca))
for c in ca:
    a = c["realized_aud_delta_lsb"]; i = c["realized_img_delta_levels"]
    print("{:16s} mode={:5s} AUD maxabs={:4d} min={:5d} max={:4d} rms={:9.3f} meanabs={:9.3f} nbey={:6d} eps={} | IMG maxabs={} min={} max={} within={} rms={:.3f} fracrail={:.5f}".format(
        c["delta_id"], c["mode"], a["max_abs"], a["min_signed"], a["max_signed"], a["rms"], a["mean_abs"],
        a["n_beyond_nominal_eps"], a["eps_lsb"],
        i["max_abs"], i["min_signed"], i["max_signed"], i["within_eps"], i["rms"], i["frac_at_eps_rail"]))
print()
print("NOTES (unique):")
seen = set()
for c in ca:
    n = c["realized_aud_delta_lsb"].get("note")
    if n not in seen:
        seen.add(n)
        print(" -", c["delta_id"], "::", n)
