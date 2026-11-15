param([string]$Job,[string]$Worker,[int]$ExpectedSeconds,[long]$Bytes=10000000,[long]$Memory=4294967296)
$ErrorActionPreference='Stop'
$taskRoot=(Get-Location).Path
$taskRound=Join-Path $taskRoot 'ChatGPT/world_model/evidence/bf14'
$taskPython=Join-Path $taskRoot 'ChatGPT/world_model/.venv/Scripts/python.exe'
$taskWorker=Join-Path $taskRoot $Worker
$taskJob=Join-Path $taskRound $Job
$taskCtlPath=Join-Path $taskRound 'CONTROL.json'
$taskCtl=Get-Content -Raw -LiteralPath $taskCtlPath|ConvertFrom-Json
if($taskCtl.closed_utc -or (Test-Path -LiteralPath $taskJob)){throw 'Fresh open test required'}
if($Job -notmatch '^(inspect|baseline|compare|verify|checks)_r[0-9]+$' -or $ExpectedSeconds -le 0 -or $ExpectedSeconds -gt 600){throw 'Named intended-short test and expected duration required'}
if($Bytes -gt $taskCtl.reservation_output_bytes -or $Memory -gt 4294967296){throw 'Existing resource scope exceeded'}
Get-ChildItem -LiteralPath $taskRound -Filter '*_owner.result.json' | ForEach-Object {$v=Get-Content -Raw -LiteralPath $_.FullName|ConvertFrom-Json; if($v.accounting.active_processes -ne 0){throw 'Active owner'}}
$taskCtl.jobs+=@{id=$Job;worker=$Worker;sha256=(Get-FileHash -LiteralPath $taskWorker -Algorithm SHA256).Hash.ToLower();expected_seconds=$ExpectedSeconds;wall_seconds=600;authority='standing_short_test_20261114';output_bytes=$Bytes;memory_bytes=$Memory;status='authorized_to_launch';work=(Join-Path $taskJob 'w');out=(Join-Path $taskJob 'out');report=(Join-Path $taskRound ($Job+'_owner'))}
$taskCtl|ConvertTo-Json -Depth 30|Set-Content -LiteralPath $taskCtlPath -Encoding utf8
New-Item -ItemType Directory -Path $taskJob|Out-Null
$env:PYTHONPATH=(Join-Path $taskRoot 'ChatGPT')+[IO.Path]::PathSeparator+(Join-Path $taskRoot 'v3_new_world/modeling/scripts')
$env:PYTHONDONTWRITEBYTECODE='1'
$env:OPENBLAS_NUM_THREADS=$env:OMP_NUM_THREADS=$env:MKL_NUM_THREADS=$env:NUMBA_NUM_THREADS='1'
$env:NUMBA_CACHE_DIR=(Join-Path $taskJob 'w/n')
& $taskPython -B -m world_model.owned_process_v3 --project $taskRoot --cwd $taskRoot --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out') --report (Join-Path $taskRound ($Job+'_owner')) --memory-bytes $Memory --output-bytes $Bytes --min-free-bytes 68719476736 --wall-seconds 600 --cpu-count 4 -- $taskPython -B $taskWorker --root $taskRoot --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out')
exit $LASTEXITCODE
