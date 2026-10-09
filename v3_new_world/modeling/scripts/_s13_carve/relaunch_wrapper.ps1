# Relaunches kt_recarve_until_done.py detached IF no kt_* python process is running and LOOP_DONE.json absent.
# Prints RELAUNCHED <pid>, ALIVE, or DONE. Used by the integrator session's watchdog monitor (R146-2).
$proj = "C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding"
$runDir = "$proj\v3_new_world\modeling\intermediates\_work_s13_kt_recarve\run_v1"
if (Test-Path "$runDir\LOOP_DONE.json") { "DONE"; exit 0 }
$live = Get-CimInstance Win32_Process -Filter "Name='python.exe'" -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -match 'kt_recarve_until_done|kt_exhaustive_carve_harness|l3_glacial_v9' }
if ($live) { "ALIVE"; exit 0 }
$py = "C:\Users\Zakalwe\AppData\Local\Programs\Python\Python313\python.exe"
$stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$log = "$proj\v3_new_world\modeling\logs\kt_recarve_loop_launcher_auto_$stamp.log"
$p = Start-Process -FilePath $py -ArgumentList @("`"$proj\v3_new_world\modeling\scripts\_s13_carve\kt_recarve_until_done.py`"") `
    -RedirectStandardOutput $log -RedirectStandardError "$log.err" -WindowStyle Hidden -PassThru
"RELAUNCHED $($p.Id)"
