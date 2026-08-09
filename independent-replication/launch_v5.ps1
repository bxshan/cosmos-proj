# Launch the v5 doctrine run detached, so it survives an SSH disconnect.
# A run started attached over SSH dies with the session - that killed the
# previous attempt mid-audit.
$proj = 'C:\users\shane\code\cosmos-proj'
$py   = 'C:\Users\Shane\Code\testing-cosmos\.venv\Scripts\python.exe'
$out  = "$proj\stage11_doctrine\results\run_v5.out"

New-Item -ItemType Directory -Force -Path "$proj\stage11_doctrine\results" | Out-Null
if (Test-Path $out) { Remove-Item -Force $out }

$cmd = "cmd /c cd /d $proj && set AUDIT_N=10&& $py stage11_doctrine\run_v5.py > `"$out`" 2>&1"
$r = Invoke-WmiMethod -Class Win32_Process -Name Create -ArgumentList $cmd
Write-Output "ReturnValue=$($r.ReturnValue) PID=$($r.ProcessId)"
Write-Output "log: $out"
