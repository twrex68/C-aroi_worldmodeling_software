param([string]$Round,[string]$Job,[string]$Worker,[int]$Wall,[long]$Bytes=27262976,[long]$Memory=4294967296,[string]$Python)
# Launcher for a new evidence round, with the obligations gate in front of the supervisor.
# Copy to ChatGPT/world_model/evidence/<round>/run_job.ps1 and set the round's own limits below.
# The round must carry OBLIGATIONS.json beside this file: the regions of the world its jobs touch,
# or a statement that they touch none, with a reason. See ChatGPT/world_model/obligations/README.md.
# A worker that reads or writes real cells calls declared.require_inside(sheet, box) before loading world data.
$ErrorActionPreference='Stop'
$taskRoot=(Get-Location).Path
if($Round -notmatch '^[a-z0-9_]+$'){throw 'Named round required'}
$taskRound=Join-Path $taskRoot ('ChatGPT/world_model/evidence/'+$Round)
$taskPython=Join-Path $taskRoot 'ChatGPT/world_model/.venv/Scripts/python.exe'
if($Python){$taskPython=(Resolve-Path -LiteralPath $Python).Path}
$taskDataRoot=if($env:CEAROI_ROOT){(Resolve-Path -LiteralPath $env:CEAROI_ROOT).Path}else{$taskRoot}
$taskGate=Join-Path $taskRoot 'ChatGPT/world_model/obligations/obligations_gate.py'
$taskDeclaration=Join-Path $taskRound 'OBLIGATIONS.json'
$taskCandidate=Get-Content -Raw -LiteralPath (Join-Path $taskRoot 'ChatGPT/world_model/evidence/rv29/prepare_r1/out/CANDIDATE.json')|ConvertFrom-Json
$taskActive=(Get-FileHash -LiteralPath (Join-Path $taskRoot 'ChatGPT/world_model/obligations/REGISTRY.json') -Algorithm SHA256).Hash.ToLower()
if($taskActive -eq $taskCandidate.registry_sha256){
$taskDeclaration=Join-Path $taskRoot 'ChatGPT/world_model/evidence/rv29/OBLIGATIONS_READBACK.json'
if((Get-FileHash -LiteralPath $taskDeclaration -Algorithm SHA256).Hash.ToLower() -ne $taskCandidate.declaration_sha256){throw 'D-121 declaration identity mismatch'}
}elseif($taskActive -ne $taskCandidate.source_registry_sha256){throw 'Unknown active terrain registry'}
$taskWorker=Join-Path $taskRoot $Worker
if($Round -cne 'fd29' -or $Worker -cnotin @('ChatGPT/world_model/evidence/fd29/inlet.py','ChatGPT/world_model/evidence/fd29/heads.py','ChatGPT/world_model/evidence/fd29/check.py','ChatGPT/world_model/evidence/fd29/repair.py','ChatGPT/world_model/evidence/fd29/verify2.py','ChatGPT/world_model/evidence/fd29/higher.py','ChatGPT/world_model/evidence/fd29/finalcheck.py','ChatGPT/world_model/evidence/fd29/cross.py','ChatGPT/world_model/evidence/fd29/topology.py','ChatGPT/world_model/evidence/fd29/crosswalk.py','ChatGPT/world_model/evidence/fd29/finish.py','ChatGPT/world_model/evidence/fd29/verify4.py','ChatGPT/world_model/evidence/fd29/gaps.py','ChatGPT/world_model/evidence/fd29/gapcheck.py','ChatGPT/world_model/evidence/fd29/last.py','ChatGPT/world_model/evidence/fd29/combinedcheck.py','ChatGPT/world_model/evidence/fd29/joint.py','ChatGPT/world_model/evidence/fd29/jointcheck.py','ChatGPT/world_model/evidence/fd29/tertiaryprobe.py','ChatGPT/world_model/evidence/fd29/tertiary.py','ChatGPT/world_model/evidence/fd29/tertiarycheck.py','ChatGPT/world_model/evidence/fd29/improve.py','ChatGPT/world_model/evidence/fd29/lengthcheck.py','ChatGPT/world_model/evidence/fd29/flanks.py')){throw 'Outside registered LP fjord dry valleys'}
$taskJob=Join-Path $taskRound $Job
if(Test-Path -LiteralPath (Join-Path $taskRound 'checkpoint/CHECKPOINT.json')){throw 'Closed round'}
if(-not (Test-Path -LiteralPath $taskDeclaration)){throw 'OBLIGATIONS.json required'}
if(Test-Path -LiteralPath $taskJob){throw 'Fresh job required'}
if($Job -notmatch '^[a-z]+_r[0-9]+$'){throw 'Named job required'}
if($Wall -le 0 -or $Wall -gt 600){throw 'Short-test ceiling'}
if($Memory -gt 4294967296){throw 'Memory scope exceeded'}
if($Bytes -le 0 -or $Bytes -gt 27262976){throw 'Output scope exceeded'}
$taskCtlPath=Join-Path $taskRound 'CONTROL.json'
$taskCtl=Get-Content -Raw -LiteralPath $taskCtlPath|ConvertFrom-Json
Get-ChildItem -LiteralPath $taskRound -Filter '*_owner.result.json' | ForEach-Object {$v=Get-Content -Raw -LiteralPath $_.FullName|ConvertFrom-Json; if($v.accounting.active_processes -ne 0){throw 'Active owner'}}
if($taskCtl.jobs.Count -ne @(Get-ChildItem -LiteralPath $taskRound -Filter '*_owner.result.json').Count){throw 'Unclosed owner'}
if($taskCtl.attempts_started -ne 0 -or $taskCtl.layouts_started -ne 0){throw 'Whole-sheet attempts and review layouts have separate controls'}
$env:PYTHONPATH=(Join-Path $taskRoot 'ChatGPT')+[IO.Path]::PathSeparator+(Join-Path $taskRoot 'v3_new_world/modeling/scripts')
$env:PYTHONDONTWRITEBYTECODE='1'
# Ask the gate before anything is recorded, so a refused job leaves no job folder and no control entry.
& $taskPython -B $taskGate --project $taskDataRoot --declaration $taskDeclaration --report (Join-Path $taskRound ($Job+'_precheck'))
if($LASTEXITCODE -ne 0){throw 'Obligations gate refused; see the precheck report'}
New-Item -ItemType Directory -Path $taskJob -ErrorAction Stop|Out-Null
Copy-Item -LiteralPath $taskWorker -Destination (Join-Path $taskRound ($Job+'_source.py')) -ErrorAction Stop
$taskCtl.jobs+=@{id=$Job;worker=$Worker;sha256=(Get-FileHash -LiteralPath $taskWorker -Algorithm SHA256).Hash.ToLower();wall_seconds=$Wall;output_bytes=$Bytes;memory_bytes=$Memory}
$taskCtl|ConvertTo-Json -Depth 30|Set-Content -LiteralPath $taskCtlPath -Encoding utf8
$env:OPENBLAS_NUM_THREADS=$env:OMP_NUM_THREADS=$env:MKL_NUM_THREADS=$env:NUMBA_NUM_THREADS='1'
$env:NUMBA_CACHE_DIR=(Join-Path $taskJob 'w/n')
# Keep compiler cache files inside the owned tree on long Windows worktree paths.
if($env:NUMBA_CACHE_DIR -match '^[A-Za-z]:\\'){$env:NUMBA_CACHE_DIR='\\?\'+$env:NUMBA_CACHE_DIR}
$taskInterp=$taskPython
& $taskPython -B $taskGate --project $taskDataRoot --declaration $taskDeclaration --report (Join-Path $taskRound ($Job+'_owner')) -- $taskPython -B -m world_model.owned_process_v4 --project $taskRoot --cwd $taskRoot --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out') --report (Join-Path $taskRound ($Job+'_owner')) --memory-bytes $Memory --output-bytes $Bytes --min-free-bytes 68719476736 --wall-seconds $Wall --cpu-count 4 -- $taskInterp -B $taskWorker --root $taskRoot --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out')
exit $LASTEXITCODE
