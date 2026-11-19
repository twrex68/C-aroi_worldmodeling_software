param([string]$Job,[string]$Worker,[int]$Wall,[long]$Bytes=10000000,[long]$Memory=4294967296,[string]$Targets='')
# Round lv18: level-plain class bounded source discovery/screening (author 2026-11-18 D-42).
# Same owner, CPU, thread and free-disk safeguards as rl17/run_job.ps1.
# Counters live in CONTROL.json: zero terrain attempts, one review layout, no automatic retry.
# Every job runs under the standing 600-second/4 GiB short-test limits; the 1,800-second
# round self-cap is enforced at the close from actual receipts.
# Does NOT write the shared ledger; receipts stay in this folder for the close.
$ErrorActionPreference='Stop'
$taskRoot=(Get-Location).Path
$taskRound=Join-Path $taskRoot 'ChatGPT/world_model/evidence/lv18'
$taskPython=Join-Path $taskRoot 'ChatGPT/world_model/.venv/Scripts/python.exe'
$taskGis=Join-Path $taskRoot 'ChatGPT/gis_conversion_pilot_20261002_v1/.venv/Scripts/python.exe'
$taskWorker=Join-Path $taskRoot $Worker
$taskJob=Join-Path $taskRound $Job
if(Test-Path -LiteralPath $taskJob){throw 'Fresh job required'}
if($Job -notmatch '^(fetch|screen|render|verify|probe)_r[0-9]+$'){throw 'Named job required'}
if($Wall -le 0 -or $Wall -gt 600){throw 'Short-test ceiling'}
if($Memory -gt 4294967296){throw 'Memory scope exceeded'}
$taskFetch=($Job -like 'fetch_r*')
if(($taskFetch -and $Bytes -gt 900000000) -or (-not $taskFetch -and $Bytes -gt 60000000)){throw 'Output scope exceeded'}
$taskCtlPath=Join-Path $taskRound 'CONTROL.json'
$taskCtl=Get-Content -Raw -LiteralPath $taskCtlPath|ConvertFrom-Json
Get-ChildItem -LiteralPath $taskRound -Filter '*_owner.result.json' | ForEach-Object {$v=Get-Content -Raw -LiteralPath $_.FullName|ConvertFrom-Json; if($v.accounting.active_processes -ne 0){throw 'Active owner'}}
if($Job -like 'render_r*'){
 if($taskCtl.layouts_started -ge $taskCtl.layouts_authorized){throw 'Layout allowance used'}
 $taskCtl.layouts_started++
}
$taskCtl.jobs+=@{id=$Job;worker=$Worker;targets=$Targets;sha256=(Get-FileHash -LiteralPath $taskWorker -Algorithm SHA256).Hash.ToLower();wall_seconds=$Wall;output_bytes=$Bytes;memory_bytes=$Memory}
$taskCtl|ConvertTo-Json -Depth 30|Set-Content -LiteralPath $taskCtlPath -Encoding utf8
New-Item -ItemType Directory -Path $taskJob|Out-Null
$env:PYTHONPATH=(Join-Path $taskRoot 'ChatGPT')+[IO.Path]::PathSeparator+(Join-Path $taskRoot 'v3_new_world/modeling/scripts')
$env:PYTHONDONTWRITEBYTECODE='1'
$env:OPENBLAS_NUM_THREADS=$env:OMP_NUM_THREADS=$env:MKL_NUM_THREADS=$env:NUMBA_NUM_THREADS='1'
$env:CEAROI_LV18_TARGETS=$Targets
$taskInterp=$taskPython
if($Job -like 'fetch_r*' -or $Job -like 'screen_r*'){$taskInterp=$taskGis}
& $taskPython -B -m world_model.owned_process_v3 --project $taskRoot --cwd $taskRoot --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out') --report (Join-Path $taskRound ($Job+'_owner')) --memory-bytes $Memory --output-bytes $Bytes --min-free-bytes 68719476736 --wall-seconds $Wall --cpu-count 4 -- $taskInterp -B $taskWorker --root $taskRoot --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out')
exit $LASTEXITCODE
