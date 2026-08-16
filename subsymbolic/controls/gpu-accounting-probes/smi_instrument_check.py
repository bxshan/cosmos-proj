import subprocess, os, sys, time
sys.path = [p for p in sys.path if p not in ("", os.getcwd())]
import torch
def apps():
    r = subprocess.run(["nvidia-smi","--query-compute-apps=pid,used_memory","--format=csv,noheader"],
                       capture_output=True, text=True)
    return r.stdout.strip()
def used():
    r = subprocess.run(["nvidia-smi","--query-gpu=memory.used","--format=csv,noheader"],
                       capture_output=True, text=True)
    return r.stdout.strip()
print("PID", os.getpid())
print("before: apps=%r used=%s" % (apps(), used()))
torch.cuda.init(); x = torch.zeros(1024, device="cuda"); torch.cuda.synchronize(); time.sleep(1)
print("ctx    : apps=%r used=%s torch_alloc=%d" % (apps(), used(), torch.cuda.memory_allocated()))
y = torch.zeros(int(1.0*2**30//2), dtype=torch.bfloat16, device="cuda"); torch.cuda.synchronize(); time.sleep(1)
print("+1GiB  : apps=%r used=%s torch_alloc=%.1f MiB" % (apps(), used(), torch.cuda.memory_allocated()/2**20))
del x, y; torch.cuda.empty_cache(); time.sleep(1)
print("after  : apps=%r used=%s" % (apps(), used()))
