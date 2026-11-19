param([string]$Job,[string]$Worker,[int]$Wall,[long]$Bytes=10000000,[long]$Memory=4294967296)
# Round rl17: the one real inland comparison of the level-channel plains form (author 2026-11-17 D-38).
# Same owner, CPU, thread and free-disk safeguards as il14/run_job.ps1 and nf15/run_job.ps1.
# Counters live in CONTROL.json: one terrain attempt, one review layout, no automatic retry.
# Does NOT write the shared ledger; receipts stay in this folder for the close.
$ErrorActionPreference='Stop'
$taskRoot=(Get-Location).Path
$taskRound=Join-Path $taskRoot 'ChatGPT/world_model/evidence/rl17'
$taskPython=Join-Path $taskRoot 'ChatGPT/world_model/.venv/Scripts/python.exe'
$taskWorker=Join-Path $taskRoot $Worker
$taskJob=Join-Path $taskRound $Job
if(Test-Path -LiteralPath $taskJob){throw 'Fresh job required'}
if($Job -notmatch '^(tests|preflight|layoutcheck|candidate|verify|render|probe)_r[0-9]+$'){throw 'Named job required'}
if($Wall -le 0 -or $Wall -gt 900){throw 'Wall cap'}
$taskBig=($Job -like 'candidate_r*')
if($Memory -gt 17179869184 -or (-not $taskBig -and $Memory -gt 4294967296)){throw 'Memory scope exceeded'}
if(-not $taskBig -and $Wall -gt 600){throw 'Short-test ceiling'}
if($Bytes -gt 1400000000 -or (-not $taskBig -and $Bytes -gt 50000000)){throw 'Output scope exceeded'}
$taskCtlPath=Join-Path $taskRound 'CONTROL.json'
$taskCtl=Get-Content -Raw -LiteralPath $taskCtlPath|ConvertFrom-Json
Get-ChildItem -LiteralPath $taskRound -Filter '*_owner.result.json' | ForEach-Object {$v=Get-Content -Raw -LiteralPath $_.FullName|ConvertFrom-Json; if($v.accounting.active_processes -ne 0){throw 'Active owner'}}
if($taskBig){
 if($taskCtl.storage_released -ne $true){throw 'Storage for the retained fields is not released'}
 if($taskCtl.attempts_started -ge $taskCtl.terrain_attempts_authorized){throw 'Terrain attempt allowance used'}
 if(-not (Test-Path -LiteralPath (Join-Path $taskRound 'preflight_ok.json'))){throw 'Preflight absent'}
 $taskCtl.attempts_started++
}
if($Job -like 'render_r*'){
 if($taskCtl.layouts_started -ge $taskCtl.layouts_authorized){throw 'Layout allowance used'}
 $taskCtl.layouts_started++
}
$taskCtl.jobs+=@{id=$Job;worker=$Worker;sha256=(Get-FileHash -LiteralPath $taskWorker -Algorithm SHA256).Hash.ToLower();wall_seconds=$Wall;output_bytes=$Bytes;memory_bytes=$Memory}
$taskCtl|ConvertTo-Json -Depth 30|Set-Content -LiteralPath $taskCtlPath -Encoding utf8
New-Item -ItemType Directory -Path $taskJob|Out-Null
$env:PYTHONPATH=(Join-Path $taskRoot 'ChatGPT')+[IO.Path]::PathSeparator+(Join-Path $taskRoot 'v3_new_world/modeling/scripts')
$env:PYTHONDONTWRITEBYTECODE='1'
$env:OPENBLAS_NUM_THREADS=$env:OMP_NUM_THREADS=$env:MKL_NUM_THREADS=$env:NUMBA_NUM_THREADS='1'
$env:NUMBA_CACHE_DIR=(Join-Path $taskJob 'w/n')
& $taskPython -B -m world_model.owned_process_v3 --project $taskRoot --cwd $taskRoot --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out') --report (Join-Path $taskRound ($Job+'_owner')) --memory-bytes $Memory --output-bytes $Bytes --min-free-bytes 68719476736 --wall-seconds $Wall --cpu-count 4 -- $taskPython -B $taskWorker --root $taskRoot --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out')
exit $LASTEXITCODE
