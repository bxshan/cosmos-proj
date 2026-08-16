import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json,math
Z=1.959963984540054
def wilson(k,n,z=Z):
    if n==0: return [0.0,1.0]
    p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d
    h=(z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)))/d
    return [round(max(0.0,c-h),9), round(min(1.0,c+h),9)]
P=os.path.join(_cosmos_root(), "")
J=json.load(open(P+"governance/audits/d1-max-new-tokens/d1_d2_corrected_numbers.json"))
C=json.load(open(P+"governance/audits/d1-max-new-tokens/_cells.json"))["cells"]
J["_defects"]["D2"]["numerator_ambiguity"]=(
 "PREREG D2 fixes the DENOMINATOR ('n_eff is what the Wilson interval is computed on') but is silent on the "
 "NUMERATOR. Two readings exist. (A) k-preserving: keep k as counted over rows, put it over n_eff - this is "
 "what RUNG2_2_POSTER_SCOPE SS0.2 did (9/160 -> 9/119 -> [0.040297, 0.137505]). (B) strict-distinct: count "
 "distinct HIT strings over distinct strings (9 P2-frontier L0.5 emissions collapse to 6 distinct strings, so "
 "6/119 -> [0.023310, 0.105648]). Reading (A) is the more conservative point estimate and is the one already in "
 "print. THE AMBIGUITY IS IMMATERIAL TO EVERY CONTROL CELL: for a zero-count cell k=0 under both readings, so "
 "both D2 rows in POSTER_SCOPE SS0.2 (0/40 -> [0, 0.277533]; 0/48 -> [0, 0.242494]) reproduce EXACTLY, and no "
 "D3 verdict depends on the choice. It matters only for non-zero cells and should be pinned by amendment.")
add=0
for p in J["pairs"]:
    lab=p.get("_cell")
    if not lab or not p["id"].startswith("D2."): continue
    ap=p["as_published"]; k=ap.get("k"); n=ap.get("n_rows")
    if k is None: continue
    ne=C[lab]["n_eff"]
    p["corrected_D2_readingA_k_preserving__n_eff"]=dict(k=k,n=ne,rate=round(k/ne,6),wilson95=wilson(k,ne))
    p["corrected_D2_readingB_strict_distinct__n_eff"]=p["corrected_D2_only__1024budget_n_eff"]
    p["D2_readings_agree"]= (k==p["corrected_D2_only__1024budget_n_eff"]["k"])
    add+=1
J["_column_key"]["corrected_D2_readingA_k_preserving__n_eff"]="k as counted over rows, denominator n_eff - the reading already used in RUNG2_2_POSTER_SCOPE SS0.2"
J["_column_key"]["corrected_D2_readingB_strict_distinct__n_eff"]="distinct HIT strings over distinct strings - identical to reading A whenever k=0"
json.dump(J,open(P+"governance/audits/d1-max-new-tokens/d1_d2_corrected_numbers.json","w"),indent=1)
print("patched",add,"D2 pairs")
dis=[p["id"] for p in J["pairs"] if p.get("D2_readings_agree") is False]
print("cells where the two D2 readings DISAGREE:",dis)
for p in J["pairs"]:
    if p["id"] in ("D2.p2front_cleanclean_L05","D2.p34_cleanclean_L05","D2.p2front_overall_L05"):
        print(p["id"],"A=",p["corrected_D2_readingA_k_preserving__n_eff"]["wilson95"],"B=",p["corrected_D2_readingB_strict_distinct__n_eff"]["wilson95"])
