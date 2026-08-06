# Independent external check: trap ANY CUDA lazy-init while running p31_selftest.py.
import runpy, sys, os
import torch
_orig = torch.cuda._lazy_init
def trap(*a, **k):
    raise RuntimeError("CUDA LAZY INIT ATTEMPTED -- selftest is NOT CPU-only")
torch.cuda._lazy_init = trap
if hasattr(torch.cuda, "init"):
    torch.cuda.init = trap
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "p31_selftest.py")
sys.argv = [p]
runpy.run_path(p, run_name="__main__")
print("EXTERNAL CHECK: torch.cuda._lazy_init was NEVER called; is_initialized=%s"
      % torch.cuda.is_initialized())
