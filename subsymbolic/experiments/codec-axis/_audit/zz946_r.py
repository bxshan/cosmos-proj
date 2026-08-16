import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json
R = os.path.join(_cosmos_root(), "subsymbolic")
p33 = json.load(open(R + "/06_p3/p33_codec_axis.json"))
for i in (62, 63, 68, 69, 142, 143):
    r = p33["rows"][i]
    d = {k: v for k, v in r.items() if k != "eval"}
    ev = {k: v for k, v in r["eval"].items() if k != "gen"}
    print("p33 rows[%d] meta=%s" % (i, json.dumps(d, default=str)[:320]))
    print("        eval=%s" % json.dumps(ev, default=str)[:400])
print()
p34 = json.load(open(R + "/06_p3/p34_prompt_grid.json"))
for i in (152, 160):
    r = p34["records"][i]
    d = {k: v for k, v in r.items() if k not in ("gen", "sys", "user")}
    print("p34 records[%d]=%s" % (i, json.dumps(d, default=str)[:500]))
print()
p2 = json.load(open(R + "/05_p2/p2_arbitrator.json"))
for i in (51, 65, 95):
    r = p2["records_dct"][i]
    d = {k: v for k, v in r.items() if k != "gen"}
    print("p2 records_dct[%d]=%s" % (i, json.dumps(d, default=str)[:500]))
