param([string]$Round,[string]$Job,[string]$Worker,[int]$Wall,[long]$Bytes=3500000,[long]$Memory=4294967296,[string]$Python,[string]$Ticket,[string]$ControlRoot,[switch]$CheckOnly)
# Launcher for a new evidence round, with the obligations gate in front of the supervisor.
# Copy to ChatGPT/world_model/evidence/<round>/run_job.ps1 and set the round's own limits below.
# The round must carry OBLIGATIONS.json beside this file: the regions of the world its jobs touch,
# or a statement that they touch none, with a reason. See ChatGPT/world_model/obligations/README.md.
# A worker that reads or writes real cells calls declared.require_inside(sheet, box) before loading world data.
$ErrorActionPreference='Stop'
$taskRoot=(Get-Location).Path
$taskInputs=if($ControlRoot){(Resolve-Path -LiteralPath $ControlRoot).Path}else{$taskRoot}
if($Round -notmatch '^[a-z0-9_]+$'){throw 'Named round required'}
$taskRound=Join-Path $taskRoot ('ChatGPT/world_model/evidence/'+$Round)
$taskPython=Join-Path $taskRoot 'ChatGPT/world_model/.venv/Scripts/python.exe'
if($Python){$taskPython=(Resolve-Path -LiteralPath $Python).Path}
$taskGate=Join-Path $taskRoot 'ChatGPT/world_model/obligations/obligations_gate.py'
$taskDeclaration=Join-Path $taskRound 'OBLIGATIONS.json'
$taskWorker=Join-Path $taskRoot $Worker
$taskReplayWorker=Join-Path $taskRoot 'ChatGPT/world_model/frozen_replay.py'
$taskReleased=($Ticket -eq 'LP-T001S' -or $Round -eq 't001s04')
$taskReleaseArgs=@()
$taskByteCeiling=3500000
if($taskReleased){
    if($Ticket -cne 'LP-T001S' -or $Round -cne 't001s04' -or $Job -cnotin @('small_r1','large_r1') -or
       [IO.Path]::GetFullPath($taskWorker) -ne [IO.Path]::GetFullPath($taskReplayWorker)){throw 'Unreleased replay command'}
    if($Wall -ne 300 -or $Bytes -ne 25165824 -or $Memory -ne 4294967296){throw 'Unexpected replay owner limits'}
    $taskByteCeiling=25165824
    $taskReleaseArgs=@('--ticket',$Ticket,'--round',$Round)
    $taskDeclaration=Join-Path $taskRound (($Job.Split('_')[0])+'.json')
}elseif([IO.Path]::GetFullPath($taskWorker) -eq [IO.Path]::GetFullPath($taskReplayWorker)){
    if($Ticket -ne 'LP-T001I' -or $Round -ne 't001i04' -or $Job -notmatch '^(small|large)_r[0-9]+$'){throw 'Expected the frozen replay comparison ticket and crop'}
    $taskDeclaration=Join-Path $taskRound (($Job.Split('_')[0])+'.json')
}
$taskJob=Join-Path $taskRound $Job
if(Test-Path -LiteralPath (Join-Path $taskRound 'checkpoint/CHECKPOINT.json')){throw 'Closed round'}
if(-not (Test-Path -LiteralPath $taskDeclaration)){throw 'OBLIGATIONS.json required'}
if(Test-Path -LiteralPath $taskJob){throw 'Fresh job required'}
if($Job -notmatch '^[a-z]+_r[0-9]+$'){throw 'Named job required'}
if($Wall -le 0 -or $Wall -gt 600){throw 'Short-test ceiling'}
if($Memory -gt 4294967296){throw 'Memory scope exceeded'}
if($Bytes -le 0 -or $Bytes -gt $taskByteCeiling){throw 'Output scope exceeded'}
$taskCtlPath=Join-Path $taskRound 'CONTROL.json'
$taskCtl=Get-Content -Raw -LiteralPath $taskCtlPath|ConvertFrom-Json
Get-ChildItem -LiteralPath $taskRound -Filter '*_owner.result.json' | ForEach-Object {$v=Get-Content -Raw -LiteralPath $_.FullName|ConvertFrom-Json; if($v.accounting.active_processes -ne 0){throw 'Active owner'}}
if($taskCtl.jobs.Count -ne @(Get-ChildItem -LiteralPath $taskRound -Filter '*_owner.result.json').Count){throw 'Unclosed owner'}
if($taskCtl.attempts_started -ne 0 -or $taskCtl.layouts_started -ne 0){throw 'Diagnostic round only'}
$env:PYTHONPATH=(Join-Path $taskRoot 'ChatGPT')+[IO.Path]::PathSeparator+(Join-Path $taskRoot 'v3_new_world/modeling/scripts')
$env:PYTHONDONTWRITEBYTECODE='1'
# Ask the gate before anything is recorded, so a refused job leaves no job folder and no control entry.
$taskPrecheckArgs=@('--worker',$taskWorker,'--job',$Job)
if($CheckOnly){$taskPrecheckArgs+='--check-only'}
$taskPrecheck=if($CheckOnly -and $taskReleased){$Job+'_inputs'}else{$Job+'_precheck'}
& $taskPython -B $taskGate --project $taskInputs --declaration $taskDeclaration --report (Join-Path $taskRound $taskPrecheck) @taskPrecheckArgs @taskReleaseArgs
if($LASTEXITCODE -ne 0){throw 'Obligations gate refused; see the precheck report'}
if($CheckOnly){return}
$taskSource = Join-Path $taskRound ($Job+'_source.py')
if(Test-Path -LiteralPath $taskSource){throw 'Fresh worker source snapshot required'}
$taskWorkerHash = (Get-FileHash -LiteralPath $taskWorker -Algorithm SHA256).Hash.ToLower()
$taskTicketArgs = @("--ticket=$Ticket", "--round=$Round", "--job=$Job")
& $taskPython -B -m world_model.harness.ticket_budget reserve @taskTicketArgs --wall $Wall
if ($LASTEXITCODE -ne 0) {throw 'Ticket refused before job creation'}
New-Item -ItemType Directory -Path $taskJob -ErrorAction Stop|Out-Null
[IO.File]::Copy($taskWorker,$taskSource,$false)
if ((Get-FileHash -LiteralPath $taskSource -Algorithm SHA256).Hash.ToLower() -ne $taskWorkerHash){throw 'Worker changed during source capture'}
$taskCtl.jobs+=@{id=$Job;ticket=$Ticket;control_root=$taskInputs;worker=$Worker;sha256=$taskWorkerHash;wall_seconds=$Wall;output_bytes=$Bytes;memory_bytes=$Memory}
$taskCtl|ConvertTo-Json -Depth 30|Set-Content -LiteralPath $taskCtlPath -Encoding utf8
$env:OPENBLAS_NUM_THREADS=$env:OMP_NUM_THREADS=$env:MKL_NUM_THREADS=$env:NUMBA_NUM_THREADS='1'
$env:NUMBA_CACHE_DIR=(Join-Path $taskJob 'w/n')
# Keep compiler cache files inside the owned tree on long Windows worktree paths.
if($env:NUMBA_CACHE_DIR -match '^[A-Za-z]:\\'){$env:NUMBA_CACHE_DIR='\\?\'+$env:NUMBA_CACHE_DIR}
$taskInterp=$taskPython
& $taskPython -B $taskGate --project $taskInputs --declaration $taskDeclaration --report (Join-Path $taskRound ($Job+'_owner')) --worker $taskWorker --job $Job @taskReleaseArgs -- $taskPython -B -m world_model.owned_process_v4 --project $taskRoot --cwd $taskRoot --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out') --report (Join-Path $taskRound ($Job+'_owner')) --memory-bytes $Memory --output-bytes $Bytes --min-free-bytes 68719476736 --wall-seconds $Wall --cpu-count 4 -- $taskInterp -B $taskWorker --root $taskInputs --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out')
$taskExit = $LASTEXITCODE
& $taskPython -B -m world_model.harness.ticket_budget settle @taskTicketArgs
if ($LASTEXITCODE -ne 0) {throw 'Ticket settlement pending: inspect the owner receipt before starting another job'}
if ($taskExit -eq 0) {
    $owner = Get-Content -Raw -LiteralPath (Join-Path $taskRound ($Job+'_owner.result.json')) | ConvertFrom-Json
    $taskExit = [int]$owner.exit_code
}
exit $taskExit
