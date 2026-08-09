@echo off
cd /d C:\Users\Shane\Code\cosmos-proj
set V5_LIMIT=1
set AUDIT_N=0
C:\Users\Shane\Code\testing-cosmos\.venv\Scripts\python.exe stage12_matrix\run_scale.py 1> stage12_matrix\smoke.out 2>&1
