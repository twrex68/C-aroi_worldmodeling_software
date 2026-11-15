param([string]$Job,[string]$Worker,[int]$ExpectedSeconds,[long]$Bytes=10000000,[long]$Memory=4294967296)
# Evidence round (Claude primary writer, shared ledger not yet written) nf15. Same owner, limits and environment as er14/run_job.ps1.
# Does NOT write the shared ledger or a CONTROL file; receipts stay in this folder for the integrator to charge.
$ErrorActionPreference='Stop'
$taskRoot=(Get-Location).Path
$taskRound=Join-Path $taskRoot 'ChatGPT/world_model/evidence/nf15'
$taskPython=Join-Path $taskRoot 'ChatGPT/world_model/.venv/Scripts/python.exe'
$taskWorker=Join-Path $taskRoot $Worker
$taskJob=Join-Path $taskRound $Job
if(Test-Path -LiteralPath $taskJob){throw 'Fresh open test required'}
if($Job -notmatch '^(probe|verify|tests)_r[0-9]+$' -or $ExpectedSeconds -le 0 -or $ExpectedSeconds -gt 600){throw 'Named intended-short test and expected duration required'}
if($Bytes -gt 50000000 -or $Memory -gt 4294967296){throw 'Existing resource scope exceeded'}
Get-ChildItem -LiteralPath $taskRound -Filter '*_owner.result.json' | ForEach-Object {$v=Get-Content -Raw -LiteralPath $_.FullName|ConvertFrom-Json; if($v.accounting.active_processes -ne 0){throw 'Active owner'}}
New-Item -ItemType Directory -Path $taskJob|Out-Null
@{id=$Job;worker=$Worker;sha256=(Get-FileHash -LiteralPath $taskWorker -Algorithm SHA256).Hash.ToLower();expected_seconds=$ExpectedSeconds;wall_seconds=600;authority='standing_short_test_20261114';output_bytes=$Bytes;memory_bytes=$Memory}|ConvertTo-Json|Set-Content -LiteralPath (Join-Path $taskRound ($Job+'_launch.json')) -Encoding utf8
$env:PYTHONPATH=(Join-Path $taskRoot 'ChatGPT')+[IO.Path]::PathSeparator+(Join-Path $taskRoot 'v3_new_world/modeling/scripts')
$env:PYTHONDONTWRITEBYTECODE='1'
$env:OPENBLAS_NUM_THREADS=$env:OMP_NUM_THREADS=$env:MKL_NUM_THREADS=$env:NUMBA_NUM_THREADS='1'
$env:NUMBA_CACHE_DIR=(Join-Path $taskJob 'w/n')
& $taskPython -B -m world_model.owned_process_v3 --project $taskRoot --cwd $taskRoot --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out') --report (Join-Path $taskRound ($Job+'_owner')) --memory-bytes $Memory --output-bytes $Bytes --min-free-bytes 68719476736 --wall-seconds 600 --cpu-count 4 -- $taskPython -B $taskWorker --root $taskRoot --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out')
exit $LASTEXITCODE
