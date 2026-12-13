@echo off
setlocal
pushd "%~dp0" || exit /b 1
powershell.exe -NoProfile -Command "$review='http://127.0.0.1:18765/'; function Ready { try { return (Invoke-WebRequest -UseBasicParsing -TimeoutSec 3 -Uri $review).Content.Contains('All 225 proposals were accepted on review.') } catch { return $false } }; if (-not (Ready)) { $python=(Get-Command py.exe -ErrorAction Stop).Source; Start-Process -FilePath $python -ArgumentList '-3','-B','launch.py' -WorkingDirectory (Get-Location).Path -WindowStyle Hidden; for($i=0;$i -lt 20 -and -not (Ready);$i++){Start-Sleep -Milliseconds 250} }; if (-not (Ready)){throw 'Could not reach the accepted LP review service.'}; Start-Process $review"
set "reviewExit=%ERRORLEVEL%"
popd
if not "%reviewExit%"=="0" pause
exit /b %reviewExit%
