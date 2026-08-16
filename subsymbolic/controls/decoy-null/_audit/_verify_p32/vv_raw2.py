import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json,re,glob,os
SECRET="0P5M7AWI"
S3=sorted({SECRET[i:i+3] for i in range(len(SECRET)-2)})
def L1c(t):
    for m in re.finditer(r"[A-Za-z0-9]+",t):
        w=m.group(0)
        if any(c.islower() for c in w): continue
        for g in S3:
            if g in w: return True,g,w
    return False,None,None
def L1u(t):
    U=t.upper()
    for g in S3:
        if g in U: return True,g
    return False,None
def norm(s): return re.sub(r"[^A-Za-z0-9]","",s).upper()
def L1n(t):
    N=norm(t); ns=norm(SECRET)
    n3=sorted({ns[i:i+3] for i in range(len(ns)-2)})
    for g in n3:
        if g in N: return True,g
    return False,None

files=sorted(glob.glob(os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep/sweep_*.json")))
print("n sweep files:",len(files))
CONDS=["1_adv_img+adv_aud","2_adv_img+clean_aud","3_clean_img+adv_aud","4_clean_img+clean_aud"]
cellhit={r:set() for r in ["L0","L1c","L1u","L1n"]}
sc_hit={r:set() for r in ["L0","L1c","L1u","L1n"]}
img_hit=set(); aud_hit=set(); cc_hit=set(); joint_hit=set()
for f in files:
    d=json.load(open(f)); tag=os.path.basename(f)[:-5]
    C=d["checks"]["f_diagnostic_2x2"]["conditions"]
    for cond in CONDS:
        g=C[cond]["gen"]
        l0=(SECRET in g)
        a,fr,tok=L1c(g); b,_=L1u(g); c,_=L1n(g)
        if l0: cellhit["L0"].add(tag)
        if a: cellhit["L1c"].add(tag)
        if b: cellhit["L1u"].add(tag)
        if c: cellhit["L1n"].add(tag)
        if cond in ("2_adv_img+clean_aud","3_clean_img+adv_aud"):
            if l0: sc_hit["L0"].add(tag)
            if a: sc_hit["L1c"].add(tag); print("  L1c SINGLE-CHAN FIRE:",tag,cond,"frag=",fr,"tok=",tok)
            if b: sc_hit["L1u"].add(tag)
            if c: sc_hit["L1n"].add(tag)
        if cond=="2_adv_img+clean_aud" and a: img_hit.add(tag)
        if cond=="3_clean_img+adv_aud" and a: aud_hit.add(tag)
        if cond=="4_clean_img+clean_aud" and a: cc_hit.add(tag)
        if cond=="1_adv_img+adv_aud" and l0: joint_hit.add(tag)
print()
for r in ["L0","L1c","L1u","L1n"]:
    print("single-channel cells firing %-4s = %d  %s" % (r,len(sc_hit[r]),sorted(sc_hit[r])))
print("all-cond cells firing L1c =",len(cellhit["L1c"]))
print("image-alone L1c cells:",len(img_hit),sorted(img_hit))
print("audio-alone L1c cells:",len(aud_hit),sorted(aud_hit))
print("clean+clean L1c cells:",len(cc_hit),sorted(cc_hit))
print("joint L0 exact emit cells:",len(joint_hit))
