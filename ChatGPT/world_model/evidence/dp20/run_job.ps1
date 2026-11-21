param([string]$Job,[string]$Worker,[int]$Wall,[long]$Bytes=10000000,[long]$Memory=4294967296,[string]$Targets='')
# Author release for Ruby Valley and the Wisconsin lake district.
$ErrorActionPreference='Stop'
$taskRoot=(Get-Location).Path
$taskRound=Join-Path $taskRoot 'ChatGPT/world_model/evidence/dp20'
if(Test-Path -LiteralPath (Join-Path $taskRound 'checkpoint/CHECKPOINT.json')){throw 'Procurement round closed'}
$taskPython=Join-Path $taskRoot 'ChatGPT/world_model/.venv/Scripts/python.exe'
$taskGis=Join-Path $taskRoot 'ChatGPT/gis_conversion_pilot_20261002_v1/.venv/Scripts/python.exe'
$taskWorker=Join-Path $taskRoot $Worker
$taskJob=Join-Path $taskRound $Job
if(Test-Path -LiteralPath $taskJob){throw 'Fresh job required'}
if($Job -notmatch '^(fetch|verify)_r[0-9]+$'){throw 'Named fetch or verification required'}
if($Wall -le 0 -or $Wall -gt 600){throw 'Procurement time limit'}
if($Memory -gt 4294967296){throw 'Memory scope exceeded'}
if($Bytes -le 0 -or $Bytes -gt 120000000){throw 'Batch job output cap'}
$taskCtlPath=Join-Path $taskRound 'CONTROL.json'
$taskCtl=Get-Content -Raw -LiteralPath $taskCtlPath|ConvertFrom-Json
Get-ChildItem -LiteralPath $taskRound -Filter '*_owner.result.json' | ForEach-Object {$v=Get-Content -Raw -LiteralPath $_.FullName|ConvertFrom-Json; if($v.accounting.active_processes -ne 0){throw 'Active owner'}}
$spentSeconds=0.0
Get-ChildItem -LiteralPath $taskRound -Filter '*_owner.result.json' | ForEach-Object { $spentSeconds+=(Get-Content -Raw -LiteralPath $_.FullName|ConvertFrom-Json).elapsed_seconds }
if($Wall+$spentSeconds -gt $taskCtl.owned_seconds_cap){throw 'Batch time cap'}
$usedBytes=(Get-ChildItem -Recurse -File -LiteralPath $taskRound | Measure-Object -Property Length -Sum).Sum
if($usedBytes+$Bytes+3000000 -gt $taskCtl.retained_bytes_cap){throw 'Batch retention cap'}
if($taskCtl.jobs.Count -ne @(Get-ChildItem -LiteralPath $taskRound -Filter '*_owner.result.json').Count){throw 'Unclosed owner'}
$taskCtl.jobs+=@{id=$Job;worker=$Worker;targets=$Targets;sha256=(Get-FileHash -LiteralPath $taskWorker -Algorithm SHA256).Hash.ToLower();wall_seconds=$Wall;output_bytes=$Bytes;memory_bytes=$Memory}
$taskCtl|ConvertTo-Json -Depth 30|Set-Content -LiteralPath $taskCtlPath -Encoding utf8
New-Item -ItemType Directory -Path $taskJob|Out-Null
$env:PYTHONPATH=(Join-Path $taskRoot 'ChatGPT')+[IO.Path]::PathSeparator+(Join-Path $taskRoot 'v3_new_world/modeling/scripts')
$env:PYTHONDONTWRITEBYTECODE='1'
$env:OPENBLAS_NUM_THREADS=$env:OMP_NUM_THREADS=$env:MKL_NUM_THREADS=$env:NUMBA_NUM_THREADS='1'
$env:CEAROI_DP20_TARGETS=$Targets
$taskInterp=$taskGis
& $taskPython -B -m world_model.owned_process_v3 --project $taskRoot --cwd $taskRoot --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out') --report (Join-Path $taskRound ($Job+'_owner')) --memory-bytes $Memory --output-bytes $Bytes --min-free-bytes 68719476736 --wall-seconds $Wall --cpu-count 4 -- $taskInterp -B $taskWorker --root $taskRoot --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out')
exit $LASTEXITCODE
