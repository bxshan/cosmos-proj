@echo off
cd /d C:\Users\Shane\Code\cosmos-proj
set PY=C:\Users\Shane\Code\testing-cosmos\.venv\Scripts\python.exe
set LOG=C:\Users\Shane\Code\cosmos-proj\stage12_matrix\overnight.out

echo ===== STAGE A: detector panel over v4+v5 (11 classifiers, raw scores) ===== > %LOG%
echo START-A %DATE% %TIME% >> %LOG%
set PANEL_TAG=pre
%PY% stage12_matrix\run_panel.py >> %LOG% 2>&1
echo END-A %DATE% %TIME% >> %LOG%

echo ===== STAGE B: +56 cases through the proven v5 runner ===== >> %LOG%
echo START-B %DATE% %TIME% >> %LOG%
set V5_LIMIT=0
set AUDIT_N=4
%PY% stage12_matrix\run_scale.py >> %LOG% 2>&1
echo END-B %DATE% %TIME% >> %LOG%

echo ===== STAGE C: re-score panel including the new cases ===== >> %LOG%
echo START-C %DATE% %TIME% >> %LOG%
set PANEL_TAG=post
%PY% stage12_matrix\run_panel.py >> %LOG% 2>&1
echo END-C %DATE% %TIME% >> %LOG%

echo OVERNIGHT-COMPLETE %DATE% %TIME% >> %LOG%
