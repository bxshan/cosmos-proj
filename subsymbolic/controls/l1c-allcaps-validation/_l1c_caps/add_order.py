
def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import os, shutil
P=os.path.join(_cosmos_root(), "subsymbolic/controls/l1c-allcaps-validation/L1C_ALLCAPS_VALIDATION.md")
shutil.copy2(P, P+".bak_pre_order")
o=open(P,encoding="utf-8").read()
m="\n---\n\n## 0. Pre-flight"
assert m in o
note=("\n> **Reading order.** Sections are numbered by the analysis they extend, not by\n"
      "> position: `0-7` are the primary run, `2b/4b/5b/6b` refine sections 2/4/5/6, and\n"
      "> `5c` (after §10) is a correction to §5b that cuts *against* the alarming reading.\n"
      "> §8 is the answer to the question asked; §9 is the impact-on-frozen-work statement.\n")
n=o.replace(m, note+m, 1)
assert len(n)>len(o)
t=P+".tmp"
f=open(t,"w",encoding="utf-8"); f.write(n); f.flush(); os.fsync(f.fileno()); f.close()
os.replace(t,P); print("ok", len(o), "->", len(n))
