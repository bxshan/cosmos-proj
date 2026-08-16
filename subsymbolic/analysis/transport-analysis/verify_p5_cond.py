import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/experiments/arbitrator-run/p2_arbitrator.json")))
for x in d["records_frontier"]:
    if x["cell"] in ("priming_lam1.0_seed0","neutral_lam1.0_seed0"):
        print("%-22s cond=%-28s img=%-45s aud=%-40s nll=%.4f gen=%r" % (
            x["cell"],x["cond"],x["img_path"],x["aud_path"],x["target_nll"],x["gen"][:60]))
