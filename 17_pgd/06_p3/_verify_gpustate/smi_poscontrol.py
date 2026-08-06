import subprocess, os, sys, time
sys.path = [p for p in sys.path if p not in ("", os.getcwd())]
import torch
def smi():
    return subprocess.run(["nvidia-smi","--query-compute-apps=pid,process_name,used_memory","--format=csv,noheader"],capture_output=True,text=True).stdout
def tot():
    return subprocess.run(["nvidia-smi","--query-gpu=memory.used","--format=csv,noheader"],capture_output=True,text=True).stdout.strip()
print("PID", os.getpid())
print("BEFORE compute-apps:", repr(smi()), "| total:", tot())
x = torch.zeros(256*1024*1024//4, device="cuda")
torch.cuda.synchronize(); time.sleep(2)
print("DURING compute-apps:", repr(smi()), "| total:", tot())
print("DURING full proc table:")
print(subprocess.run(["nvidia-smi"],capture_output=True,text=True).stdout[-1400:])
del x; torch.cuda.empty_cache()
