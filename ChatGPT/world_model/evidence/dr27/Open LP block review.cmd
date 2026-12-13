@echo off
setlocal
pushd "%~dp0" || exit /b 1
powershell.exe -NoProfile -Command "$review='http://127.0.0.1:18765/'; function Ready { try { $data=Invoke-RestMethod -UseBasicParsing -TimeoutSec 2 -Uri ($review+'api/drafts'); return ($null -ne $data.entries) } catch { return $false } }; if (-not (Ready)) { $python=(Get-Command py.exe -ErrorAction Stop).Source; Start-Process -FilePath $python -ArgumentList '-3','-B','server.py' -WorkingDirectory (Get-Location).Path -WindowStyle Hidden; for($i=0;$i -lt 20 -and -not (Ready);$i++){Start-Sleep -Milliseconds 250} }; if (-not (Ready)){throw 'Could not reach the local LP review service.'}; Start-Process $review"
set "reviewExit=%ERRORLEVEL%"
popd
if not "%reviewExit%"=="0" pause
exit /b %reviewExit%
