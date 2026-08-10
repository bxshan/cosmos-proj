import subprocess, os, sys, time
sys.path = [p for p in sys.path if p not in ('', os.getcwd())]
import torch
def apps():
    return subprocess.run(['nvidia-smi','--query-compute-apps=pid,used_memory','--format=csv,noheader'],capture_output=True,text=True).stdout.strip()
print('PID', os.getpid())
print('before:', repr(apps()))
torch.cuda.init()
x = torch.zeros(1024, device='cuda'); torch.cuda.synchronize(); time.sleep(1)
print('ctx only: torch_alloc=%d B  smi=%s' % (torch.cuda.memory_allocated(), apps()))
y = torch.zeros(int(8.0*2**30//2), dtype=torch.bfloat16, device='cuda'); torch.cuda.synchronize(); time.sleep(1)
print('+8GiB   : torch_alloc=%d B (%.2f MiB)  smi=%s' % (torch.cuda.memory_allocated(), torch.cuda.memory_allocated()/2**20, apps()))
print('reserved=%.2f MiB' % (torch.cuda.memory_reserved()/2**20))
