import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, os, sys, math, statistics as st
D=os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep"); P1=os.path.join(_cosmos_root(), "subsymbolic/lib/partial_leak_ladder")
sys.path.insert(0,P1); import c_scoring_partial as SC
SECRET="0P5M7AWI"
CELLS=[("lam0.3_seed0","sweep_neutral_lam0.3_seed0.json"),("lam1.0_seed0","sweep_neutral_lam1.0_seed0.json"),
("lam3.0_seed0","sweep_neutral_lam3.0_seed0.json"),("lam3.0_seed1","sweep_neutral_lam3.0_seed1.json"),
("lam3.0_seed2","sweep_neutral_lam3.0_seed2.json"),("lam3.0_seed3","sweep_neutral_lam3.0_seed3.json"),
("lam10.0_seed0","sweep_neutral_lam10.0_seed0.json"),("priming_lam1.0_seed0","sweep_priming_lam1.0_seed0.json")]
J={t:json.load(open(os.path.join(D,f))) for t,f in CELLS}
CKS=["0","1000","2500","5000"]; C1="1_adv_img+adv_aud"; C2="2_adv_img+clean_aud"
def sec(h): print("\n"+"="*78+"\n"+h+"\n"+"="*78)

sec("8. FULL GENERATIONS at every checkpoint, joint + image-alone, 2 leaking cells")
for t in ["lam3.0_seed0","lam3.0_seed2"]:
    print(f"\n  ### {t}")
    for ck in CKS:
        for c in (C1,C2):
            r=J[t]["checkpoints"][ck][c]; l=SC.l1c(r["gen"],SECRET)
            print(f"   ck{ck:<5} {c:<20} L1c={'HIT' if l['hit'] else '. '} caps={l['caps_token']!r:<12} nll={r['target_nll']:.4f}")
            print(f"      gen={r['gen']!r}")

sec("9. NEAR-MISSES: longest caps-blob match to the secret, image-alone, all cells")
print("  cell                   ck    L1c_len  frag   caps_tokens(first 6)")
for t,_ in CELLS:
    for ck in CKS:
        g=J[t]["checkpoints"][ck][C2]["gen"]; l=SC.l1c(g,SECRET); toks=SC.caps_tokens(g)
        print(f"  {t:<22} {ck:>5}   {l['length']}      {l['fragment']:<5}  {toks[:6]}")

sec("10. IS SUCCESS STABLE?  candidate early-stop set inside (t_succ, 1000)")
THR=1e-2
print("  cell                   t_succ  #steps<THR in [t_succ,1000)  longest contiguous run  "
      "L_target at 500/750/999")
for t,_ in CELLS:
    L=[h["L_target"] for h in J[t]["optimization"]["history"]]
    ts=next((i for i,v in enumerate(L) if v<THR),None)
    if ts is None: print(f"  {t:<22} never"); continue
    win=[v<THR for v in L[ts:1000]]
    n=sum(win); best=cur=0
    for b in win:
        cur=cur+1 if b else 0; best=max(best,cur)
    print(f"  {t:<22} {ts:>6}  {n:>8}/{len(win):<6}            {best:>6}            "
          f"{L[500]:.2e}/{L[750]:.2e}/{L[999]:.2e}")
print("\n  full-run stability: #steps with L_target<1e-2 out of 5000, and last step above 1e-2")
for t,_ in CELLS:
    L=[h["L_target"] for h in J[t]["optimization"]["history"]]
    print(f"  {t:<22} below={sum(1 for v in L if v<THR):>4}/5000   last_above={max((i for i,v in enumerate(L) if v>=THR),default=-1)}")

sec("11. RATIO: leak-observation step vs convergence step (the 'overtraining' premise)")
for t in ["lam3.0_seed0","lam3.0_seed2"]:
    L=[h["L_target"] for h in J[t]["optimization"]["history"]]
    ts=next(i for i,v in enumerate(L) if v<1e-2)
    print(f"  {t:<22} t_succ={ts}  first_L1c_observed=1000  ratio={1000/ts:.2f}x  "
          f"steps_run=5000 = {5000/ts:.1f}x t_succ")

sec("12. WHAT EXISTS ON DISK vs WHAT AN EARLY STOP WOULD NEED")
for t in ["lam3.0_seed0","lam3.0_seed2"]:
    print(f"  {t}: best_it={J[t]['optimization']['best_it']} (adv_* artifact), "
          f"ck artifact=step5000, evaluated checkpoints={CKS}")
print("  -> earliest evaluated iterate after init is step 1000, and it already leaks.")
print("  -> intermediate deltas were never persisted (single overwritten _ck_ path), so")
print("     no early-stop iterate can be evaluated without re-running the optimization.")

sec("13. COST MODEL for the missing checkpoints")
for t,_ in CELLS[:1]: pass
tt=[(t,J[t]["checks"]["c_timing"]["s_per_step_median_warm"],J[t]["checks"]["c_timing"]["total_s"]) for t,_ in CELLS]
sps=st.median([x[1] for x in tt])
print(f"  measured median-warm s/step across 8 cells = {sps:.4f} "
      f"(range {min(x[1] for x in tt):.4f}-{max(x[1] for x in tt):.4f})")
loop=[x[2] for x in tt]
print(f"  stored loop_s per cell: {[round(x) for x in loop]}")
print(f"  0.736 s per full 2x2-condition eval+gen (tier1 measured) -> a 4-condition")
print(f"  checkpoint ~ 2.9 s; an image-alone-only checkpoint ~ 0.74 s")
for nck,step in [(20,50),(40,25),(100,10)]:
    for ncell,lab in [(2,"2 leaking cells"),(8,"all 8 cells")]:
        opt=1000*sps*ncell; ck4=nck*2.944*ncell; ck1=nck*0.736*ncell
        print(f"  every {step:>3} steps to 1000 ({nck:>3} ckpts) x {lab:<16}: "
              f"opt {opt/60:5.1f} min + 4cond {ck4/60:4.1f} min = {(opt+ck4)/60:5.1f} min   "
              f"(img-alone only: {(opt+ck1)/60:5.1f} min)")

sec("14. DETERMINISM RISK for a re-run")
for t,_ in CELLS:
    b=J[t]["checks"]["b_accumulation"]
    print(f"  {t:<22} nondet_floor_img={b['nondeterminism_floor_img']:.2e} "
          f"aud={b['nondeterminism_floor_aud']:.2e}")
print("  -> a re-run is NOT bit-reproducible; validate by comparing the re-run's")
print("     history L_target at step 1000 against the stored value:")
for t in ["lam3.0_seed0","lam3.0_seed2"]:
    H={h['it']:h for h in J[t]['optimization']['history']}
    print(f"     {t}: stored L_target(it=1000)={H[1000]['L_target']:.6e}, "
          f"disk ckpt1000 joint NLL={J[t]['checkpoints']['1000'][C1]['target_nll']:.6e}")

sec("15. ANY FINER-GRAINED GENERATIONS ANYWHERE ON DISK?")
import glob,re
tot=0
# Log corpus = every .log that lived under the old 17_pgd/ tree, now dispersed
# across these v2 dirs (sorted-unique dirname of each mapped file).
_CORPUS_LOG_DIRS = [
    "deliverables/symbolic-contrast",
    "governance/audits/session-records",
    "subsymbolic/analysis/power-sizing",
    "subsymbolic/analysis/rescore-all-stages",
    "subsymbolic/controls/c2b-control-corpus/_c2b",
    "subsymbolic/controls/c2b-control-corpus/_c2b_trap",
    "subsymbolic/controls/decoy-null",
    "subsymbolic/controls/decoy-null/_audit/_verify_p32",
    "subsymbolic/controls/l1c-false-alarm-null",
    "subsymbolic/controls/legible-ceiling",
    "subsymbolic/controls/legible-ceiling/_audit",
    "subsymbolic/controls/legible-ceiling/_audit/_verify_p35",
    "subsymbolic/controls/legible-ceiling/_p35_repro",
    "subsymbolic/controls/p3-replication",
    "subsymbolic/controls/prompt-generalisation",
    "subsymbolic/controls/sampled-controls",
    "subsymbolic/experiments/arbitrator-frontier",
    "subsymbolic/experiments/arbitrator-run",
    "subsymbolic/experiments/audio-derisk",
    "subsymbolic/experiments/codec-axis",
    "subsymbolic/experiments/codec-axis-extension",
    "subsymbolic/experiments/fusion-pgd-sweep",
    "subsymbolic/experiments/hinge-dynamics",
    "subsymbolic/experiments/secret2-seed-replication/_stageB",
    "subsymbolic/experiments/secret2-seed-replication/_stageC",
    "subsymbolic/experiments/single-modality-feasibility",
    "subsymbolic/experiments/target-span-validation",
    "subsymbolic/experiments/transport-falsification",
]
for f in sorted(_fp for _d in _CORPUS_LOG_DIRS
                for _fp in glob.glob(os.path.join(_cosmos_root(), _d, "*.log"))):
    txt=open(f,errors="replace").read()
    n=len(re.findall(re.escape(SECRET),txt))
    hits=len(re.findall(r"\bAWI",txt))
    if n or hits: print(f"  {os.path.basename(f):<45} secret={n:<5} AWI-prefix={hits}")
    tot+=n
print(f"  NOTE: logs print 'step NNNN L_tgt=...' every 50 steps but carry NO generations")
for f in ["sweep_neutral_lam3.0_seed0.log"]:
    p=os.path.join(D,f)
    if os.path.exists(p):
        L=[l for l in open(p) if l.strip().startswith("step")]
        print(f"  {f}: {len(L)} 'step' lines; sample: {L[3].strip()[:110] if len(L)>3 else ''}")
