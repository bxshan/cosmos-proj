import os, sys, subprocess, tempfile

D = "/home/bxshan/cosmos-proj/17_pgd/06_p3"
src = open(os.path.join(D, "p31_selftest.py")).read()

print("__debug__ =", __debug__, " PYTHONOPTIMIZE =", repr(os.environ.get("PYTHONOPTIMIZE")))
print("try/except count:", src.count("except "), " sys.exit count:", src.count("sys.exit"))

OLD = 'assert s[' + chr(34) + 'do_sample' + chr(34) + '] is True, s'
NEW = 'assert s[' + chr(34) + 'do_sample' + chr(34) + '] is False, s'
assert OLD in src, "anchor not found"
bad = src.replace(OLD, NEW, 1)
bad = bad.replace('HERE = os.path.dirname(os.path.abspath(__file__))',
                  'HERE = ' + repr(D), 1)
p = os.path.join(tempfile.mkdtemp(), "canary_selftest.py")
open(p, "w").write(bad)
r = subprocess.run([sys.executable, p], capture_output=True, text=True)
print("CANARY EXIT =", r.returncode)
last = (r.stderr.strip().splitlines() or ["<no stderr>"])[-1]
print("CANARY last stderr line:", last)
npass = sum(1 for l in r.stdout.splitlines() if l.startswith("  PASS"))
print("CANARY PASS lines:", npass)
