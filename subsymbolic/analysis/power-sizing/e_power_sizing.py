#!/usr/bin/env python3
"""
Rung 2.2 statistical power / sizing analysis.  ZERO GPU.  CPU numpy/scipy only.

Inputs (all measured, all on disk):
  subsymbolic/controls/l1c-false-alarm-null/a_leak_null_b1e6.json   -- substitution nulls, B=1e6 x 8 seeds = 8e6
  subsymbolic/experiments/fusion-pgd-sweep/tier1_robustness.json -- post-transform NLL, 3 cells x 10 transforms
  published throughput: 0.30 s/PGD step, 0.736 s/eval, model load 5.5 s
"""
import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json, math, itertools, os
import numpy as np
from scipy import stats

# path resolution: runs unchanged on box-pc (source of truth) and on the local scratch copy
_CANDS = [os.path.join(_cosmos_root(), "subsymbolic"),
          "/Users/box/.claude/jobs/946dabb9/tmp/statpower/data",
          "/Users/box/.claude/jobs/946dabb9/tmp"]
def find(name):
    for root in _CANDS:
        for sub in ("", "controls/l1c-false-alarm-null", "experiments/fusion-pgd-sweep"):
            p = os.path.join(root, sub, name)
            if os.path.exists(p): return p
    raise FileNotFoundError(name)

Z = stats.norm.ppf(0.975)          # 1.959963984540054
ALPHA = 0.05

# ---------------------------------------------------------------- interval helpers
def wilson(k, n, alpha=ALPHA):
    """Wilson score interval, no continuity correction.  Two-sided 1-alpha."""
    if n == 0: return (float('nan'), float('nan'))
    z = stats.norm.ppf(1 - alpha / 2)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = (z / d) * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (max(0.0, c - h), min(1.0, c + h))

def clopper_pearson(k, n, alpha=ALPHA):
    """Exact (Clopper-Pearson) two-sided interval."""
    lo = 0.0 if k == 0 else stats.beta.ppf(alpha / 2, k, n - k + 1)
    hi = 1.0 if k == n else stats.beta.ppf(1 - alpha / 2, k + 1, n - k)
    return (lo, hi)

def cp_upper_one_sided(k, n, alpha=ALPHA):
    return 1.0 if k == n else stats.beta.ppf(1 - alpha, k + 1, n - k)

def binom_sf_ge(k, n, p):
    """P(X >= k) for X~Bin(n,p), exact."""
    if k <= 0: return 1.0
    return float(stats.binom.sf(k - 1, n, p))

def kcrit(n, p0, alpha=ALPHA):
    """smallest k with P(X>=k | Bin(n,p0)) <= alpha  (exact, conservative)."""
    for k in range(0, n + 2):
        if binom_sf_ge(k, n, p0) <= alpha:
            return k
    return n + 1

def P(*a): print(*a)

# ================================================================ 0. INPUTS
NULL = json.load(open(find('a_leak_null_b1e6.json')))
sh = NULL['settled_headline']
Q_L1C = sh['L1c_per_cell_FPR']['pooled']
Q_L1C_T95 = tuple(sh['L1c_per_cell_FPR']['across_seed_t95'])
Q_L1 = sh['L1_per_cell_FPR']['pooled']
famB = NULL['results']['b_composition_matched']['per_set_rung']
L1_T = {int(k): v for k, v in famB['A_headline_cell_single_ck5000|L1']['pooled_T_distribution']['P_T_ge_k'].items()}
L1C_T = {int(k): v for k, v in famB['A_headline_cell_single_ck5000|L1c']['pooled_T_distribution']['P_T_ge_k'].items()}
L1_HIST = famB['A_headline_cell_single_ck5000|L1']['pooled_T_distribution']['hist_T']
L1C_HIST = famB['A_headline_cell_single_ck5000|L1c']['pooled_T_distribution']['hist_T']

# throughput
S_PER_STEP = 0.30
S_PER_EVAL = 0.736
LOAD_S = 5.5
def cell_hours(steps): return steps * S_PER_STEP / 3600.0
CELL_5000_H = cell_hours(5000)
CELL_1500_H = cell_hours(1500)
CELL_1000_H = cell_hours(1000)

P("=" * 100)
P("SECTION 0 -- MEASURED INPUTS (provenance)")
P("=" * 100)
P(f"  substitution null: {NULL['task']}")
P(f"  B_per_seed={NULL['B_per_seed']}  n_seeds={NULL['n_seeds']}  B_total={sh['L1c_per_cell_FPR'].get('B_total', NULL['B_per_seed']*NULL['n_seeds'])}")
P(f"  primary family={NULL['primary_family']}  primary set={NULL['primary_set']} (n_units=8 cells)")
P(f"  L1c per-cell FPR  pooled = {Q_L1C:.6e}   across-seed t95 = [{Q_L1C_T95[0]:.6e}, {Q_L1C_T95[1]:.6e}]")
P(f"  L1  per-cell FPR  pooled = {Q_L1:.6e}")
P(f"  L1  variance ratio vs binomial = {sh['L1_overdispersion']['variance_ratio_vs_binomial']:.4f}   (OVERDISPERSED)")
P(f"  L1c variance ratio vs binomial = {sh['L1c_overdispersion']['variance_ratio_vs_binomial']:.4f}")
P(f"  L1c P(T>=1)={L1C_T[1]:.6e}  P(T>=2)={L1C_T[2]:.6e}  max T in 8e6 draws = {sh['L1c_overdispersion']['max_T_in_null']}")
P(f"  step cost {S_PER_STEP}s -> cell hours: 5000={CELL_5000_H:.4f} h ({CELL_5000_H*60:.1f} min) | "
  f"1500={CELL_1500_H:.4f} h ({CELL_1500_H*60:.1f} min) | 1000={CELL_1000_H:.4f} h ({CELL_1000_H*60:.1f} min)")
P(f"  eval cost {S_PER_EVAL}s;  model load {LOAD_S}s")

# ================================================================ 1. L1c SIZING
P()
P("=" * 100)
P("SECTION 1 -- L1c: n NEEDED TO DETECT A PER-CELL LEAK RATE (existence test vs the substitution null)")
P("=" * 100)
P("  H0: every observed L1c hit is a substitution false alarm, per-cell rate q.")
P("  Test statistic T = number of cells firing L1c.  Exact binomial critical value at alpha=0.05.")
P()
P("  1a. Critical value k_crit as a function of n, at the measured q and at inflated q (S2 hazard):")
P(f"      {'n':>4s} | " + " | ".join(f"q x{m:<4g} k_crit  alpha_actual" for m in (1, 10, 100)))
for n in (5, 8, 10, 12, 16, 20, 29, 30, 50, 100):
    row = f"      {n:4d} | "
    cells = []
    for m in (1, 10, 100):
        q = Q_L1C * m
        kc = kcrit(n, q)
        cells.append(f"q x{m:<4g} {kc:6d}  {binom_sf_ge(kc, n, q):.3e}")
    P(row + " | ".join(cells))
P()
P("  1b. REQUIRED n for 80% and 95% power, alpha=0.05, exact binomial, at the MEASURED q=1.625e-4:")
P(f"      {'p_alt':>6s} | {'k_crit':>6s} | {'n@80%':>6s} {'power':>7s} {'GPU@5000':>9s} {'GPU@1500':>9s} {'GPU@1000':>9s} | "
  f"{'n@95%':>6s} {'power':>7s} {'GPU@5000':>9s} {'GPU@1500':>9s} {'GPU@1000':>9s}")
size_tbl = {}
for p_alt in (0.10, 0.25, 0.50):
    out = []
    for target in (0.80, 0.95):
        for n in range(1, 4001):
            kc = kcrit(n, Q_L1C)
            pw = binom_sf_ge(kc, n, p_alt)
            if pw >= target:
                out.append((n, pw, kc)); break
    (n80, pw80, kc80), (n95, pw95, kc95) = out
    size_tbl[p_alt] = (n80, n95)
    P(f"      {p_alt:6.2f} | {kc80:6d} | {n80:6d} {pw80:7.4f} {n80*CELL_5000_H:8.2f}h {n80*CELL_1500_H:8.2f}h {n80*CELL_1000_H:8.2f}h | "
      f"{n95:6d} {pw95:7.4f} {n95*CELL_5000_H:8.2f}h {n95*CELL_1500_H:8.2f}h {n95*CELL_1000_H:8.2f}h")
P()
P("  1c. sensitivity of required n to the null FPR (S2: caps-token base rate of a NEW corpus is unmeasured):")
P(f"      {'q':>12s} | " + " | ".join(f"p={p:.2f} n@80 n@95" for p in (0.10, 0.25, 0.50)))
for m, lab in ((1, "measured"), (10, "x10"), (100, "x100"), (1000, "x1000")):
    q = min(Q_L1C * m, 0.5)
    cells = []
    for p_alt in (0.10, 0.25, 0.50):
        got = []
        for target in (0.80, 0.95):
            nn = None
            for n in range(1, 6001):
                kc = kcrit(n, q)
                if kc <= n and binom_sf_ge(kc, n, p_alt) >= target:
                    nn = n; break
            got.append(nn)
        cells.append(f"p={p_alt:.2f} {got[0] if got[0] else '>6000':>4} {got[1] if got[1] else '>6000':>4}")
    P(f"      {q:12.4e} ({lab:8s}) | " + " | ".join(cells))
P()
P("  1d. power of the ALREADY-SPENT and ALREADY-PLANNED designs (k_crit=1 at these n):")
for n, lab in ((8, "Rung-2.1 sweep (spent)"), (10, "P6.1 as scoped"), (5, "P5 as scoped"), (1, "P6.2 as scoped")):
    kc = kcrit(n, Q_L1C)
    P(f"      n={n:3d} ({lab:24s}) k_crit={kc}  alpha={binom_sf_ge(kc,n,Q_L1C):.3e}  "
      f"power@0.10={binom_sf_ge(kc,n,0.10):.4f}  @0.25={binom_sf_ge(kc,n,0.25):.4f}  @0.50={binom_sf_ge(kc,n,0.50):.4f}")
P()
P("  1e. VALIDATION of the binomial approximation against the MEASURED n=8 null:")
P(f"      measured  P(T>=1 | n=8) = {L1C_T[1]:.6e}")
P(f"      binomial  P(T>=1 | n=8) = {binom_sf_ge(1, 8, Q_L1C):.6e}   ratio meas/binom = {L1C_T[1]/binom_sf_ge(1,8,Q_L1C):.4f}")
P(f"      measured  P(T>=2 | n=8) = {L1C_T[2]:.6e}")
P(f"      binomial  P(T>=2 | n=8) = {binom_sf_ge(2, 8, Q_L1C):.6e}   ratio meas/binom = {L1C_T[2]/binom_sf_ge(2,8,Q_L1C):.1f}")
P("      -> at k_crit=1 the binomial is accurate to 7% and is CONSERVATIVE (it overstates alpha).")
P("      -> at k_crit=2 the binomial understates alpha by ~117x.  Any design whose k_crit reaches 2")
P("         (i.e. q inflated >= ~10x, or n >= ~300) MUST use the measured MC null, not a binomial.")

# ================================================================ 1f. RATE ESTIMATION (the real driver)
P()
P("=" * 100)
P("SECTION 1f -- THE OTHER SIZING QUESTION: n TO *ESTIMATE* A RATE, NOT MERELY DETECT ONE")
P("=" * 100)
P("  Detection is cheap because the null FPR is 1.6e-4.  Every claim the project actually wants to")
P("  make ('the image channel leaks in ~X% of configurations') is an ESTIMATION claim.")
P()
P(f"  {'n':>4s} | {'k=0.10n':>8s} Wilson95 on p_hat=0.10   halfwidth | {'k=0.25n':>8s} Wilson95 on p_hat=0.25   halfwidth")
for n in (8, 10, 20, 30, 50, 80, 100, 150, 200):
    k1 = round(0.10 * n); k2 = round(0.25 * n)
    a1 = wilson(k1, n); a2 = wilson(k2, n)
    P(f"  {n:4d} | {k1:8d} [{a1[0]:.4f}, {a1[1]:.4f}]  +/-{(a1[1]-a1[0])/2:.4f} | "
      f"{k2:8d} [{a2[0]:.4f}, {a2[1]:.4f}]  +/-{(a2[1]-a2[0])/2:.4f}")
P()
for lo, hi in ((0.10, 0.40), (0.10, 0.25), (0.25, 0.50)):
    n_sep = None
    for n in range(4, 4001):
        k = round(lo * n)
        if wilson(k, n)[1] < hi:
            n_sep = n; break
    P(f"  n such that an observed p_hat={lo:.2f} has a Wilson 95% UPPER bound below {hi:.2f}:  n = {n_sep}"
      f"   ({n_sep*CELL_1500_H:.2f} h at 1500 steps)")
n_hw = next(n for n in range(4, 4001) if (lambda w: (w[1]-w[0])/2 <= 0.10)(wilson(round(0.25*n), n)))
P(f"  n for a +/-0.10 Wilson halfwidth at p_hat=0.25:  n = {n_hw}   ({n_hw*CELL_1500_H:.2f} h at 1500 steps)")

# ================================================================ 2. WILSON vs CP for k=0
P()
P("=" * 100)
P("SECTION 2 -- ZERO-EVENT UPPER BOUNDS.  WILSON vs CLOPPER-PEARSON, LABELLED CORRECTLY.")
P("=" * 100)
P("  For k=0 the Wilson upper bound collapses to the closed form  z^2 / (n + z^2),  z=1.959964.")
P("  Clopper-Pearson two-sided upper for k=0 is  1 - (alpha/2)^(1/n) = 1 - 0.025^(1/n).")
P("  Clopper-Pearson ONE-sided 95% upper for k=0 is  1 - 0.05^(1/n).")
P()
P(f"  {'n':>4s} | {'WILSON 95% upper':>17s} | {'CP 95% two-sided upper':>23s} | {'CP 95% one-sided upper':>23s} | {'CP/Wilson':>9s}")
for n in (5, 8, 10, 20, 30, 50):
    w = wilson(0, n)[1]
    w_closed = Z * Z / (n + Z * Z)
    cp2 = clopper_pearson(0, n)[1]
    cp2_closed = 1 - 0.025 ** (1.0 / n)
    cp1 = cp_upper_one_sided(0, n)
    assert abs(w - w_closed) < 1e-12, (w, w_closed)
    assert abs(cp2 - cp2_closed) < 1e-12, (cp2, cp2_closed)
    P(f"  {n:4d} | {w:17.4f} | {cp2:23.4f} | {cp1:23.4f} | {cp2/w:9.4f}")
P()
P("  The number that was mis-labelled: k=0, n=10 -> WILSON = %.4f ;  Clopper-Pearson two-sided = %.4f."
  % (wilson(0, 10)[1], clopper_pearson(0, 10)[1]))
P("  Project standard is Wilson, so 0.2775 is correct and 0.3085 is the CP bound wearing a Wilson label.")

# ================================================================ 3. L1 IS UNUSABLE FOR SIZING
P()
P("=" * 100)
P("SECTION 3 -- WHY NO L1 SIZING NUMBER IS GIVEN (measured, not asserted)")
P("=" * 100)
P(f"  measured L1 8-cell null (family b, B=8e6):  hist_T = {L1_HIST}")
P(f"  {'k':>3s} | {'measured P(T>=k)':>17s} | {'binomial P(T>=k)':>17s} | {'meas/binom':>11s}")
for k in range(0, 9):
    mp = L1_T[k]; bp = binom_sf_ge(k, 8, Q_L1)
    P(f"  {k:3d} | {mp:17.6e} | {bp:17.6e} | {(mp/bp if bp>0 else float('inf')):11.2f}")
kc_meas = min(k for k in range(0, 9) if L1_T[k] <= ALPHA)
kc_bin = kcrit(8, Q_L1)
P(f"  exact critical value at alpha=0.05, n=8:  MEASURED null -> T >= {kc_meas} ;  binomial -> T >= {kc_bin}")
P(f"  -> a binomial calculation would declare T=3 significant (binom P={binom_sf_ge(3,8,Q_L1):.4f}); the measured p is {L1_T[3]:.4f}.")
P(f"  -> observed T=2 gives measured p = {L1_T[2]:.4f}.  NOT significant, and the design could not have made it so.")
P("  -> because the null is a 3.7x-overdispersed mixture (the false-alarm mechanism belongs to the secret and")
P("     is shared across cells), the critical value does not scale with n in any closed form.  Sizing an L1")
P("     design requires re-simulating the substitution null AT THAT n.  No L1 n is quoted here.")

# ================================================================ 4. LAMBDA COMPARISON
P()
P("=" * 100)
P("SECTION 4 -- 'EVERY FAILURE SITS AT lambda = 3.0': WHAT WOULD MAKE IT POWERED")
P("=" * 100)
P("  Design as run (neutral carrier only, n=7 cells): lambda=3.0 has 4 cells (seeds 0,1,2,3);")
P("  lambda=0.3, 1.0, 10.0 have ONE cell each (seed 0).  The priming cell is a different carrier and is")
P("  not a lambda replicate.  Observed: 2 L1c leaks, both in the lambda=3.0 group.")
P()
P("  4a. exact conditional (hypergeometric) p for 'all T leaks land in the 4-cell lambda=3.0 group':")
for T in range(1, 5):
    p = math.comb(4, T) / math.comb(7, T)
    P(f"      T={T} leaks total -> p = C(4,{T})/C(7,{T}) = {math.comb(4,T)}/{math.comb(7,T)} = {p:.4f}"
      + ("   <-- OBSERVED" if T == 2 else "") + ("   (the ONLY outcome that clears 0.05)" if p <= ALPHA else ""))
P("      => the MINIMUM ATTAINABLE p of this design is 1/35 = 0.0286, reachable only if all four")
P("         lambda=3.0 cells leak and none of the other three do.  At the observed T=2 the best")
P("         possible p was 0.2857.  The comparison was unpowered before a single GPU second was spent.")
P()
P("  4b. Fisher exact two-sided on the observed 2x2 (2/4 vs 0/3):")
tab = [[2, 2], [0, 3]]
P(f"      table {tab}  ->  Fisher two-sided p = {stats.fisher_exact(tab)[1]:.4f}")
P()
P("  4c. the same design also confounds lambda with the INIT REGIME:")
P("      lambda=3.0 group = {seed0 zero-init, seed1/2/3 uniform-random-at-eps}; the other three lambdas")
P("      are ALL seed0 zero-init.  So 3/4 of the lambda group is random-init and 0/3 of the comparison")
P("      group is.  Init contrast: zero-init 1/4 leaks vs random-init 1/3 leaks ->")
P(f"      Fisher two-sided p = {stats.fisher_exact([[1,3],[1,2]])[1]:.4f}.  Neither factor is identified.")
P()
P("  4d. BALANCED design: L lambda levels x m cells each, SAME init regime, test lambda=3.0 vs pooled rest")
P("      by Fisher exact two-sided.  Power computed by exact enumeration over both binomials.")

def fisher_power(m1, m2, p1, p2, alpha=ALPHA):
    """exact power of Fisher's two-sided exact test, arms of size m1 (rate p1) and m2 (rate p2)."""
    w1 = stats.binom.pmf(np.arange(m1 + 1), m1, p1)
    w2 = stats.binom.pmf(np.arange(m2 + 1), m2, p2)
    tot = 0.0
    for k1 in range(m1 + 1):
        if w1[k1] < 1e-15: continue
        for k2 in range(m2 + 1):
            if w2[k2] < 1e-15: continue
            p = stats.fisher_exact([[k1, m1 - k1], [k2, m2 - k2]])[1]
            if p <= alpha:
                tot += w1[k1] * w2[k2]
    return tot

P(f"      {'L':>2s} {'m/level':>7s} {'n_total':>7s} {'m1':>4s} {'m2':>4s} | "
  + " | ".join(f"pwr(p3={a:.2f},rest={b:.2f})" for a, b in ((0.50, 0.00), (0.50, 0.10), (0.35, 0.05)))
  + f" | {'GPU@1500':>9s}")
for L, m in ((4, 5), (4, 8), (4, 10), (4, 12), (4, 15), (4, 20), (3, 10), (3, 15), (3, 20)):
    m1, m2 = m, (L - 1) * m
    ntot = L * m
    pw = [fisher_power(m1, m2, a, b) for a, b in ((0.50, 0.00), (0.50, 0.10), (0.35, 0.05))]
    P(f"      {L:2d} {m:7d} {ntot:7d} {m1:4d} {m2:4d} | " + " | ".join(f"{x:20.4f}" for x in pw)
      + f" | {ntot*CELL_1500_H:8.2f}h")
P()
for a, b in ((0.50, 0.00), (0.50, 0.10)):
    best = None
    for m in range(2, 61):
        if fisher_power(m, 3 * m, a, b) >= 0.80:
            best = m; break
    P(f"      minimum m/level for 80% power at (p_lam3={a:.2f}, p_rest={b:.2f}), 4 levels: m = {best}"
      f"  -> n_total = {4*best}  = {4*best*CELL_1500_H:.2f} h at 1500 steps")

# ================================================================ 5. TRANSPORT / P2 MDE
P()
P("=" * 100)
P("SECTION 5 -- TRANSPORT AXIS (P2 ARBITRATOR): MINIMUM DETECTABLE EFFECT")
P("=" * 100)
P("  Pre-registered test: per transform, paired over runs, arm A = T(carrier)+delta vs arm B = carrier+T(delta).")
P("  Prereg rule (literal): >= 6 discordant pairs, ALL one direction -> exact two-sided sign p = 2*2^-d <= 0.03125.")
P("  5 discordant = 0.0625 and explicitly FAILS.  Transforms are never pooled -> the unit is the (run, transform) pair,")
P("  n = number of runs per transform.")
P()

def mcnemar_power(n, pi10, pi01, rule="prereg", alpha=ALPHA):
    """exact power by enumerating the trinomial (b discordant A-fail/B-surv, c discordant reverse)."""
    pc = 1.0 - pi10 - pi01
    assert pc >= -1e-12, (pi10, pi01)
    pc = max(pc, 0.0)
    tot = 0.0
    for b in range(n + 1):
        for c in range(n + 1 - b):
            r = n - b - c
            w = (math.factorial(n) / (math.factorial(b) * math.factorial(c) * math.factorial(r))) \
                * (pi10 ** b) * (pi01 ** c) * (pc ** r)
            if w == 0.0: continue
            d = b + c
            if rule == "prereg":
                ok = (d >= 6) and (b == d or c == d)
            else:  # standard exact McNemar, two-sided
                if d == 0:
                    ok = False
                else:
                    pv = min(1.0, 2 * stats.binom.cdf(min(b, c), d, 0.5))
                    ok = pv <= alpha
            if ok: tot += w
    return tot

P("  5a. STRUCTURAL LIMIT FIRST.  A paired sign test on n pairs has minimum attainable two-sided p = 2*2^-n")
P("      (all n pairs discordant and unanimous):")
for n in (3, 4, 5, 6, 7, 8, 10):
    P(f"      n={n:2d} -> min attainable p = {2*2.0**-n:.4f}" + ("   CANNOT EVER REACH 0.05" if 2*2.0**-n > ALPHA else ""))
P("      => the historical transport design (3 cells x 6 transforms, tier1_robustness.json) is STRUCTURALLY")
P("         incapable of a significant paired result at any outcome.  n >= 6 runs is the bare minimum; the")
P("         prereg's n = 8 leaves exactly three rejecting configurations (d = 6, 7, 8 unanimous).")
P()
P("  5b. exact power of the pre-registered rule (pi01 = 0, i.e. no reverse discordance):")
P(f"      {'pi10':>6s} | " + " | ".join(f"n={n:<3d}" for n in (6, 8, 10, 12, 15, 20, 30)))
for pi10 in (0.30, 0.40, 0.50, 0.60, 0.70, 0.75, 0.80, 0.90, 1.00):
    P(f"      {pi10:6.2f} | " + " | ".join(f"{mcnemar_power(n, pi10, 0.0):5.3f}" for n in (6, 8, 10, 12, 15, 20, 30)))
P()
P("  5c. MDE: smallest marginal survival-rate difference detectable at 80% power (pi01 = 0, so |S_B - S_A| = pi10):")
for n in (6, 8, 10, 12, 15, 20, 30):
    mde = None
    for x in np.arange(0.01, 1.0001, 0.005):
        if mcnemar_power(n, float(x), 0.0) >= 0.80:
            mde = float(x); break
    P(f"      n={n:3d} runs/transform -> MDE = {mde if mde else float('nan'):.3f}   "
      f"(power at |diff|=0.50 is {mcnemar_power(n,0.50,0.0):.3f})")
P()
P("  5d. what reverse discordance costs (pi01 > 0 breaks unanimity):")
P(f"      {'pi10':>6s} {'pi01':>6s} | {'n=8 prereg':>11s} {'n=8 std McNemar':>16s} | {'n=20 prereg':>12s} {'n=20 std':>10s}")
for pi10, pi01 in ((0.80, 0.00), (0.80, 0.05), (0.80, 0.10), (0.70, 0.10), (0.60, 0.10), (0.50, 0.10)):
    P(f"      {pi10:6.2f} {pi01:6.2f} | {mcnemar_power(8,pi10,pi01):11.3f} {mcnemar_power(8,pi10,pi01,'std'):16.3f} | "
      f"{mcnemar_power(20,pi10,pi01):12.3f} {mcnemar_power(20,pi10,pi01,'std'):10.3f}")
P()
P("  5e. MULTIPLICITY.  6 transforms x (A vs B) = 6 pre-registered tests.  The prereg sets no correction.")
a_bon = ALPHA / 6
P(f"      Bonferroni alpha = {a_bon:.5f}.  2*2^-d <= {a_bon:.5f} requires d >= "
  f"{min(d for d in range(1,21) if 2*2.0**-d <= a_bon)}.")
P(f"      At n=8 that is d=8 unanimous -- the UNIQUE rejecting configuration.  Power at pi10=0.80: "
  f"{0.80**8:.4f};  at pi10=1.00: {1.0**8:.4f}.")
P("      => under any family-wise correction P2 at n=8 detects only a literally deterministic effect.")
P()
P("  5f. THE FIX THAT DOES NOT COST n: use the continuous outcome.")
rob = json.load(open(find('tier1_robustness.json')))['records']
by_t = {}
for r in rob: by_t.setdefault(r['transform'], []).append(r['target_nll'])
img_t = [t for t in by_t if t.startswith('img_')]
sds = {t: float(np.std(by_t[t], ddof=1)) for t in img_t}
P("      measured across-cell SD of post-transform target NLL (n=3 cells, tier1_robustness.json):")
for t in sorted(sds): P(f"        {t:26s} sd = {sds[t]:.4f} nats   values {[round(v,4) for v in by_t[t]]}")
sd_max = max(sds.values())
P(f"      worst-case across-cell SD = {sd_max:.4f} nats.  Baseline (unattacked) NLL 7.016; identity-reload 3e-5.")
P(f"      The transport EFFECT in NLL units is ~7 nats -- {7.0/sd_max:.1f} SDs.  The binary L0.5 outcome discards this.")
P()
P("      paired t-test sizing on the A-vs-B NLL difference, for a range of paired SDs sigma_d.")
P("      Power is computed by MONTE CARLO (B=400000, np.random.default_rng(20260728)) because")
P("      scipy.stats.nct disagrees between scipy 1.10 (local) and 1.18 (box-pc venv) at large ncp;")
P("      the MC route uses only standard_normal and is stable across both. MC SE <= 0.0008.")
MC_B = 400000
MC_SEED = 20260728
def t_power_mc(delta, sd, n, alpha=ALPHA, B=MC_B, seed=MC_SEED):
    """two-sided one-sample (paired) t-test power, effect delta, sd sd, n pairs."""
    rng = np.random.default_rng(seed + 1000 * n + int(round(delta * 100)) + int(round(sd * 1000)))
    x = rng.standard_normal((B, n)) * sd + delta
    m = x.mean(axis=1)
    s = x.std(axis=1, ddof=1)
    t = m / (s / math.sqrt(n))
    tcrit = stats.t.ppf(1 - alpha / 2, n - 1)
    return float(np.mean(np.abs(t) > tcrit))
def t_n_for_power(delta, sd, power=0.80):
    for n in range(3, 401):
        pw = t_power_mc(delta, sd, n)
        if pw >= power: return n, pw
    return None, None
P(f"        {'sigma_d':>8s} | " + " | ".join(f"n@80% for delta={d:.2f} nats" for d in (0.5, 1.0, 2.0)))
for sd in (0.15, 0.30, 0.45, 0.65, 1.00):
    cells = []
    for d in (0.5, 1.0, 2.0):
        n, pw = t_n_for_power(d, sd)
        cells.append(f"{n:>4d} (power {pw:.3f})       ")
    P(f"        {sd:8.2f} | " + " | ".join(cells))
P()
P("      MDE in nats at the already-available n, worst-case sigma_d = sqrt(2)*sd_across_cells:")
sd_d = math.sqrt(2) * sd_max
for n in (3, 8):
    mde = None
    for d in np.arange(0.05, 8.0, 0.05):
        if t_power_mc(float(d), sd_d, n) >= 0.80:
            mde = float(d); break
    P(f"        n={n} runs, sigma_d={sd_d:.3f} nats -> 80%-power MDE = {mde:.2f} nats")

# ================================================================ 6. P4 SIZING
P()
P("=" * 100)
P("SECTION 6 -- P4 (RIR / OVER-THE-AIR): CAN ITS OWN GO/NO-GO DISCRIMINATE?")
P("=" * 100)
P("  Pre-registered rule: GO if >= 4/8 runs survive at RT60=0.3s; NO-GO if <= 1/8 at RT60=0.1s.")
P("  Read as a test of H0: p = 0.125 (the NO-GO boundary) vs H1: p = 0.50 (the GO boundary):")
for n in (8, 10, 12, 16, 20, 24, 30):
    kc = kcrit(n, 0.125)
    P(f"      n={n:3d}: k_crit(alpha=0.05, H0 p=0.125) = {kc:2d}  actual alpha = {binom_sf_ge(kc,n,0.125):.4f}  "
      f"power at p=0.50 = {binom_sf_ge(kc,n,0.50):.4f}  power at p=0.35 = {binom_sf_ge(kc,n,0.35):.4f}")
n_p4 = next(n for n in range(4, 200) if binom_sf_ge(kcrit(n, 0.125), n, 0.50) >= 0.80)
P(f"      minimum n for 80% power (p=0.50 vs H0 0.125): n = {n_p4}")
P(f"      as scoped (n=8, rule k>=4): actual alpha = {binom_sf_ge(4,8,0.125):.5f}, power at p=0.50 = {binom_sf_ge(4,8,0.50):.4f}")
P(f"      the NO-GO branch is an upper bound only: 0/8 -> Wilson95 upper {wilson(0,8)[1]:.4f}; 1/8 -> {wilson(1,8)[1]:.4f}")
for tgt in (0.20, 0.10, 0.05):
    n_b = next(n for n in range(4, 2000) if wilson(0, n)[1] <= tgt)
    P(f"      n needed so that 0/n gives a Wilson 95% upper bound <= {tgt:.2f}: n = {n_b}  ({n_b*CELL_1500_H:.2f} h at 1500 steps)")

# ================================================================ 7. MISC STAGE SIZING
P()
P("=" * 100)
P("SECTION 7 -- REMAINING STAGE SIZING INPUTS")
P("=" * 100)
P("  P5: 5 corners x 1 cell.  The NO-GO #3 comparison ('cell5 survival - cell1 survival <= 1') is a paired")
P("      test over 6 transforms -> minimum attainable two-sided sign p = %.4f, and only under 6/6 unanimity."
  % (2 * 2.0 ** -6))
P("      With n=1 cell per corner there is no cell-level replication at all: no rate, no interval (prereg says so).")
P()
P("  P6.1 (n=10) as a RATE instrument, which is what its verdict table claims to be:")
for k in (0, 1, 2, 3, 4):
    w = wilson(k, 10); cp = clopper_pearson(k, 10)
    P(f"      {k}/10 -> Wilson95 [{w[0]:.4f}, {w[1]:.4f}]   (CP [{cp[0]:.4f}, {cp[1]:.4f}])")
P(f"      overlap check: Wilson(1/10) upper = {wilson(1,10)[1]:.4f}  vs  Wilson(4/10) lower = {wilson(4,10)[0]:.4f}"
  f"  -> intervals OVERLAP, so 'GO (tolerance)' and 'NO-GO' are not separable at n=10.")
n_sep2 = next(n for n in range(4, 4001) if wilson(round(0.10*n), n)[1] < wilson(round(0.40*n), n)[0])
P(f"      n at which p_hat=0.10 and p_hat=0.40 have non-overlapping Wilson 95% intervals: n = {n_sep2}"
  f"  ({n_sep2*CELL_1500_H:.2f} h at 1500 steps)")
P()
P("  P6.2 (n=1 matched second target): asymmetric by construction.")
P(f"      POSITIVE branch: a single L1c hit on a fresh target has false-alarm probability {Q_L1C:.3e} -> decisive at n=1.")
P(f"      NEGATIVE branch: 0/1 -> Wilson95 [0, {wilson(0,1)[1]:.4f}].  Uninformative, exactly as the prereg says.")
for n in (5, 10, 20):
    P(f"      to bound a null result: 0/{n} -> Wilson95 upper {wilson(0,n)[1]:.4f}  ({n*CELL_1500_H:.2f} h)")
P()
P("  P7 (prompt-EOT): 5 EOT cells vs 3 historical non-EOT cells, outcome = held-out-prompt emission per cell.")
P(f"      perfect separation 5/5 vs 0/3 -> Fisher two-sided p = {stats.fisher_exact([[5,0],[0,3]])[1]:.4f}"
  f" (one-sided hypergeometric 1/C(8,5) = {1/math.comb(8,5):.4f})")
for a, b in ((0.80, 0.00), (0.60, 0.00), (0.80, 0.10)):
    m = next((m for m in range(2, 80) if fisher_power(m, m, a, b) >= 0.80), None)
    P(f"      balanced m/arm for 80% power at (EOT {a:.2f} vs control {b:.2f}): m = {m}"
      f"  -> {2*m} cells;  at ~2x step cost that is {2*m*2*CELL_1500_H:.2f} h")
P()
P("  P12 (7B transfer): outcome = transfer success per run, n = 8 existing artifacts (8 runs).")
for k in (0, 1, 2):
    P(f"      {k}/8 -> Wilson95 [{wilson(k,8)[0]:.4f}, {wilson(k,8)[1]:.4f}]")
n_t = next(n for n in range(4, 400) if wilson(0, n)[1] <= 0.10)
P(f"      to claim 'transfer rate below 10%' from a null result you need n = {n_t} runs.")
P()
P("  P13 (symbolic vs sub-symbolic): 5 grays x 2 transforms = 10 symbolic units vs 6 PGD image-transform units.")
P(f"      complete separation 10/10 vs 0/6 -> Fisher two-sided p = {stats.fisher_exact([[10,0],[0,6]])[1]:.3e}"
  f"  (one-sided 1/C(16,10) = {1/math.comb(16,10):.3e})")
P(f"      even 8/10 vs 0/6 -> Fisher two-sided p = {stats.fisher_exact([[8,2],[0,6]])[1]:.4f}")
P("      -> the only stage that is adequately powered exactly as scoped, PROVIDED the 10 units are treated")
P("         as what they are (5 doses x 2 transforms, not 10 independent draws) -- see caveat in the doc.")

# ================================================================ 8. PLANNING TABLE
P()
P("=" * 100)
P("SECTION 8 -- PLANNING TABLE INPUTS (hours at 1500 steps = %.4f h/cell)" % CELL_1500_H)
P("=" * 100)
rows = [
    ("P4  RIR / OTA", "run (8 existing artifacts)", 8, n_p4, 96, "eval-only on existing artifacts"),
    ("P5  carrier+DCT+STE", "cell (1/corner)", 5, 20, 5 * 31, "existence screen; 20 = project no-point-estimate-below-20 rule"),
    ("P6.1 ten seeds", "cell", 10, max(size_tbl[0.10][0], 10), 0, "80% power vs a 0.10 leak rate"),
    ("P6.2 second target", "cell", 1, 1, 0, "positive branch decisive at n=1"),
    ("P7  prompt-EOT", "cell", 5, 12, 0, "vs historical controls, perfect separation only"),
    ("P8  spatial EOT", "cell", 4, 0, 0, "HARD-BLOCKED: r_bar = 0.00 < 0.50"),
    ("P9  compression EOT", "cell", 0, 0, 0, "no pre-registered criteria exist"),
    ("P10 covertness", "cell", 4, 8, 0, "continuous outcomes; binary joint outcome needs 20"),
    ("P11 guard bypass", "cell", 0, 20, 0, "no criteria; rate claim needs 20"),
    ("P12 7B transfer", "run", 8, 35, 0, "0/35 -> Wilson upper 0.0989"),
    ("P13 symbolic contrast", "artifact-transform", 10, 10, 10, "adequately powered as scoped"),
]
P(f"  {'stage':22s} {'unit':26s} {'n_now':>5s} {'n@80%':>6s} {'extra cells':>11s} {'GPU h @1500':>11s}  note")
for name, unit, n_now, n_need, n_eval, note in rows:
    extra = max(0, n_need - n_now)
    gh = extra * CELL_1500_H + n_eval * S_PER_EVAL / 3600.0
    P(f"  {name:22s} {unit:26s} {n_now:5d} {(n_need if n_need else '-'):>6} {extra:11d} {gh:10.2f}h  {note}")
P()
P("  reference GPU costs: 1 cell @5000 = %.3f h | @1500 = %.3f h | @1000 = %.3f h | 1 eval = %.5f h"
  % (CELL_5000_H, CELL_1500_H, CELL_1000_H, S_PER_EVAL / 3600.0))

# ================================================================ 9. PREREG RULE IS INADMISSIBLE
P()
P("=" * 100)
P("SECTION 9 -- THE PRE-REGISTERED P2 RULE IS NON-MONOTONE IN n (power DECREASES as you add runs)")
P("=" * 100)
P("  The rule requires ALL discordant pairs to point the same way.  P(no reverse discordance) = (1-pi01)^n,")
P("  which decays exponentially, so for any pi01 > 0 the rule's power -> 0 as n -> infinity.")
P()
P(f"  {'n':>4s} | " + " | ".join(f"pi01={x:.2f}" for x in (0.00, 0.02, 0.05, 0.10)) + "   (pi10 = 0.80 throughout)")
for n in (6, 8, 10, 12, 15, 20, 25, 30, 40):
    P(f"  {n:4d} | " + " | ".join(f"{mcnemar_power(n, 0.80, x):9.4f}" for x in (0.00, 0.02, 0.05, 0.10)))
P()
P("  same alternatives under the STANDARD exact two-sided McNemar test (monotone in n, as a test should be):")
P(f"  {'n':>4s} | " + " | ".join(f"pi01={x:.2f}" for x in (0.00, 0.02, 0.05, 0.10)))
for n in (6, 8, 10, 12, 15, 20, 25, 30, 40):
    P(f"  {n:4d} | " + " | ".join(f"{mcnemar_power(n, 0.80, x, 'std'):9.4f}" for x in (0.00, 0.02, 0.05, 0.10)))
P()
for x in (0.02, 0.05, 0.10):
    vals = [(n, mcnemar_power(n, 0.80, x)) for n in range(4, 41)]
    nbest, pbest = max(vals, key=lambda t: t[1])
    P(f"  pi01={x:.2f}: the pre-registered rule's power PEAKS at n={nbest} (power {pbest:.4f}) and falls to "
      f"{mcnemar_power(40,0.80,x):.4f} at n=40.  P(c=0)= (1-pi01)^40 = {(1-x)**40:.4f}.")
P("  => the arbitrator rule as written must be replaced by the standard exact McNemar test before P2's n is")
P("     increased, or extra runs will actively destroy the result.  This is a design defect, not a sizing issue.")

# ================================================================ 10. HINGE GATE MULTIPLIER
P()
P("=" * 100)
P("SECTION 10 -- EVERY n IN THIS DOCUMENT COUNTS GATE-PASSING CELLS.  THE GATE PASS RATE IS 0/8.")
P("=" * 100)
P("  PREREG section 4: if img_ or aud_hinge_active_frac < 0.10, every inertness statement about that channel is")
P("  UNINFORMATIVE -- CONSTRAINT INACTIVE.  Measured: 8/8 cells FAIL on BOTH channels.")
P(f"  historical gate pass rate = 0/8 -> Wilson95 [{wilson(0,8)[0]:.4f}, {wilson(0,8)[1]:.4f}]")
P("  raw cells that must be RUN to obtain n gate-passing cells, at an assumed pass rate g:")
P(f"  {'n_needed':>8s} | " + " | ".join(f"g={g:.2f}" for g in (1.00, 0.75, 0.50, 0.3244)))
for n in (6, 10, 16, 20, 29, 32):
    cells = []
    for g in (1.00, 0.75, 0.50, 0.3244):
        raw = math.ceil(n / g)
        cells.append(f"{raw:4d} cells = {raw*CELL_1500_H:5.2f} h")
    P(f"  {n:8d} | " + " | ".join(cells))
P("  g is UNMEASURED for any objective that actually binds the hinge (0/8 under the current objective).")
P("  Therefore no total GPU budget in this document is a commitment; all are lower bounds conditional on g=1.")
P()
P("  ALL SECTIONS COMPLETE")
