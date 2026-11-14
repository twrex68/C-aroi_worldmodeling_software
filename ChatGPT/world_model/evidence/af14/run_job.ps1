param([string]$Job,[string]$Worker,[int]$Wall,[long]$Bytes,[long]$Memory=4294967296,[switch]$GIS,[string]$Manifest='')
$ErrorActionPreference='Stop'
$taskRoot=(Get-Location).Path
$taskRound=Join-Path $taskRoot 'ChatGPT/world_model/evidence/af14'
$taskPython=Join-Path $taskRoot 'ChatGPT/world_model/.venv/Scripts/python.exe'
$taskInterpreter=if($GIS){Join-Path $taskRoot 'ChatGPT/gis_conversion_pilot_20261002_v1/.venv/Scripts/python.exe'}else{$taskPython}
$taskWorker=Join-Path $taskRoot $Worker
$taskJob=Join-Path $taskRound $Job
if(Test-Path -LiteralPath $taskJob){throw 'Fresh job required'}
$taskCtlPath=Join-Path $taskRound 'CONTROL.json'
$taskCtl=Get-Content -Raw -LiteralPath $taskCtlPath|ConvertFrom-Json
if($taskCtl.closed_utc){throw 'Closed round cannot launch'}
$taskSpent=[double]$taskCtl.unowned_failed_launch_seconds
Get-ChildItem -LiteralPath $taskRound -Filter '*_owner.result.json' | ForEach-Object {$v=Get-Content -Raw -LiteralPath $_.FullName|ConvertFrom-Json; if($v.accounting.active_processes -ne 0){throw 'Active owner'}; $taskSpent+=$v.elapsed_seconds}
if($taskSpent+$Wall -gt $taskCtl.reservation_owned_seconds){throw 'Round time cap'}
$taskTestsDone=$false
$taskTestPath=Join-Path $taskRoot 'ChatGPT/world_model/evidence/ib14/checks_r1/out/TESTS.json'
$taskTestOwner=Join-Path $taskRoot 'ChatGPT/world_model/evidence/ib14/checks_r1_owner.result.json'
if((Test-Path -LiteralPath $taskTestPath) -and (Test-Path -LiteralPath $taskTestOwner)){
 $taskTest=Get-Content -Raw -LiteralPath $taskTestPath|ConvertFrom-Json
 $taskTestResult=Get-Content -Raw -LiteralPath $taskTestOwner|ConvertFrom-Json
 $taskTestsDone=($taskTest.passed -eq $true -and $taskTest.skipped.Count -eq 0 -and $taskTestResult.exit_code -eq 0 -and $taskTestResult.accounting.active_processes -eq 0)
 if($taskTestsDone){
  & $taskPython -B (Join-Path $taskRound 'check_test_scope.py')
  if($LASTEXITCODE -ne 0){throw 'Test scope changed; old pass cannot release reservation'}
 }
}
if($Job -notlike 'checks*' -and -not $taskTestsDone -and $taskSpent+$Wall+$taskCtl.mandatory_test_reserve_seconds -gt $taskCtl.reservation_owned_seconds){throw 'Mandatory test reserve'}
if($Job -like 'candidate*'){
 if(-not $taskTestsDone -or $taskCtl.attempts_started -ge $taskCtl.terrain_attempts_authorized){throw 'Candidate allowance or fresh complete tests absent'}
 $taskCtl.attempts_started++
}
if($Job -like 'render_r*'){
 if($taskCtl.render_jobs_started -ge $taskCtl.layouts_authorized){throw 'Layout allowance exhausted'}
 $taskCtl.render_jobs_started++
}
$taskCtl.jobs+=@{id=$Job;worker=$Worker;sha256=(Get-FileHash -LiteralPath $taskWorker -Algorithm SHA256).Hash.ToLower();wall_seconds=$Wall;output_bytes=$Bytes;memory_bytes=$Memory;interpreter=$taskInterpreter;status='approved_to_launch';work=(Join-Path $taskJob 'w');out=(Join-Path $taskJob 'out');report=(Join-Path $taskRound ($Job+'_owner'));manifest=$Manifest}
$taskCtl|ConvertTo-Json -Depth 30|Set-Content -LiteralPath $taskCtlPath -Encoding utf8
New-Item -ItemType Directory -Path $taskJob|Out-Null
$env:PYTHONPATH=(Join-Path $taskRoot 'ChatGPT')+[IO.Path]::PathSeparator+(Join-Path $taskRoot 'v3_new_world/modeling/scripts')
$env:PYTHONDONTWRITEBYTECODE='1'
$env:OPENBLAS_NUM_THREADS=$env:OMP_NUM_THREADS=$env:MKL_NUM_THREADS=$env:NUMBA_NUM_THREADS='1'
$env:NUMBA_CACHE_DIR=(Join-Path $taskJob 'w/n')
$taskExtra=@()
if($Manifest){$taskExtra=@('--manifest',(Join-Path $taskRoot $Manifest))}
& $taskPython -B -m world_model.owned_process_v3 --project $taskRoot --cwd $taskRoot --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out') --report (Join-Path $taskRound ($Job+'_owner')) --memory-bytes $Memory --output-bytes $Bytes --min-free-bytes 68719476736 --wall-seconds $Wall --cpu-count 4 -- $taskInterpreter -B $taskWorker --root $taskRoot --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out') @taskExtra
exit $LASTEXITCODE
