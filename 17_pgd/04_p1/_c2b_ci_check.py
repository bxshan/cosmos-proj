import math
try:
    from scipy.stats import beta
    HAVE = True
except Exception as e:
    HAVE = False
    print("no scipy:", e)

Z = 1.959963984540054


def wilson(k, n, z=Z):
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = (z / d) * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (max(0.0, c - h), min(1.0, c + h))


def cp(k, n, alpha=0.05):
    lo = 0.0 if k == 0 else beta.ppf(alpha / 2, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - alpha / 2, k + 1, n - k)
    return (lo, hi)


cases = [(0, 50), (1, 50), (2, 50), (5, 250), (0, 160), (1, 160), (3, 160),
         (4, 160), (5, 160), (0, 10), (0, 32), (0, 2), (2, 8), (0, 8)]
print("%8s  %10s  %26s  %26s" % ("k/n", "phat", "Wilson95", "CP95 two-sided"))
for k, n in cases:
    lo, hi = wilson(k, n)
    s = "[%.6f, %.6f]" % (lo, hi)
    c = ""
    if HAVE:
        a, b = cp(k, n)
        c = "[%.6f, %.6f]" % (a, b)
    print("%3d/%-4d  %10.6f  %26s  %26s" % (k, n, k / n, s, c))

print()
for n in (50, 100, 160, 250):
    kmax = math.floor(0.02 * n)
    print("n=%d: largest k with k/n <= 0.02 is k=%d (%.6f); k=%d gives %.6f > 0.02 -> FALSIFIED"
          % (n, kmax, kmax / n, kmax + 1, (kmax + 1) / n))
