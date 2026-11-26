param([string]$Job,[string]$Worker,[int]$Wall,[long]$Bytes=20000000,[long]$Memory=4294967296)
# D-65 catchment-matched D02 reference and bounded fixture comparison.
$ErrorActionPreference='Stop'
$taskRoot=(Get-Location).Path
$taskRound=Join-Path $taskRoot 'ChatGPT/world_model/evidence/cv21'
$taskPython=Join-Path $taskRoot 'ChatGPT/world_model/.venv/Scripts/python.exe'
$taskWorker=Join-Path $taskRoot $Worker
$taskJob=Join-Path $taskRound $Job
if(Test-Path -LiteralPath (Join-Path $taskRound 'checkpoint/CHECKPOINT.json')){throw 'Closed round'}
if(Test-Path -LiteralPath $taskJob){throw 'Fresh job required'}
if($Job -notmatch '^(search|acquire|check|qualify|coverage)_r[0-9]+$'){throw 'Named job required'}
if($Wall -le 0 -or $Wall -gt 600){throw 'Short-test ceiling'}
if($Memory -gt 4294967296){throw 'Memory scope exceeded'}
if(($Job -notmatch '^acquire_r' -and $Bytes -gt 60000000) -or $Bytes -gt 180000000){throw 'Output scope exceeded'}
if($Job -match '^acquire_r' -and !(Test-Path -LiteralPath (Join-Path $taskRound 'ACQUISITION_RELEASE.json'))){throw 'Acquisition release required'}
$taskCtlPath=Join-Path $taskRound 'CONTROL.json'
$taskCtl=Get-Content -Raw -LiteralPath $taskCtlPath|ConvertFrom-Json
Get-ChildItem -LiteralPath $taskRound -Filter '*_owner.result.json' | ForEach-Object {$v=Get-Content -Raw -LiteralPath $_.FullName|ConvertFrom-Json; if($v.accounting.active_processes -ne 0){throw 'Active owner'}}
if($taskCtl.jobs.Count -ne @(Get-ChildItem -LiteralPath $taskRound -Filter '*_owner.result.json').Count){throw 'Unclosed owner'}
if($taskCtl.attempts_started -ne 0 -or $taskCtl.layouts_started -ne 0){throw 'Diagnostic round only'}
if($Job -match '^acquire_r'){
 $scope=Get-Content -Raw -LiteralPath (Join-Path $taskRound 'ACQUISITION_RELEASE.json')|ConvertFrom-Json
 $spentSeconds=0.0
 $spentBytes=[long]0
 foreach($priorJob in $taskCtl.jobs){
  if($priorJob.id -match '^acquire_r'){
   $receipt=Get-Content -Raw -LiteralPath (Join-Path $taskRound ($priorJob.id+'_owner.result.json'))|ConvertFrom-Json
   $spentSeconds+=$receipt.elapsed_seconds
   $spentBytes+=$receipt.logical_output_bytes
  }
 }
 if($Wall+$spentSeconds -gt $scope.owned_seconds_all_acquisition -or $Bytes+$spentBytes -gt $scope.retained_bytes_from_existing_balance){throw 'Cumulative acquisition cap'}
}
New-Item -ItemType Directory -Path $taskJob -ErrorAction Stop|Out-Null
$taskCtl.jobs+=@{id=$Job;worker=$Worker;sha256=(Get-FileHash -LiteralPath $taskWorker -Algorithm SHA256).Hash.ToLower();wall_seconds=$Wall;output_bytes=$Bytes;memory_bytes=$Memory}
$taskCtl|ConvertTo-Json -Depth 30|Set-Content -LiteralPath $taskCtlPath -Encoding utf8
$env:PYTHONPATH=(Join-Path $taskRoot 'ChatGPT')+[IO.Path]::PathSeparator+(Join-Path $taskRoot 'v3_new_world/modeling/scripts')
$env:PYTHONDONTWRITEBYTECODE='1'
$env:OPENBLAS_NUM_THREADS=$env:OMP_NUM_THREADS=$env:MKL_NUM_THREADS=$env:NUMBA_NUM_THREADS='1'
$env:NUMBA_CACHE_DIR=(Join-Path $taskJob 'w/n')
$taskInterp=$taskPython
if($Job -match '^(acquire|search|check|qualify|coverage)_'){$taskInterp=Join-Path $taskRoot 'ChatGPT/gis_conversion_pilot_20261002_v1/.venv/Scripts/python.exe'}
& $taskPython -B -m world_model.owned_process_v3 --project $taskRoot --cwd $taskRoot --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out') --report (Join-Path $taskRound ($Job+'_owner')) --memory-bytes $Memory --output-bytes $Bytes --min-free-bytes 68719476736 --wall-seconds $Wall --cpu-count 4 -- $taskInterp -B $taskWorker --root $taskRoot --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out')
exit $LASTEXITCODE
