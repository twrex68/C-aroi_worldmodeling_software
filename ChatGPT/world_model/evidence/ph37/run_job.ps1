param([string]$Round,[string]$Job,[string]$Worker,[int]$Wall,[long]$Bytes=3500000,[long]$Memory=4294967296,[string]$Python)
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
$taskDataRoot=(Resolve-Path -LiteralPath $env:CEAROI_ROOT).Path
$taskGate=Join-Path $taskRoot 'ChatGPT/world_model/obligations/obligations_gate.py'
$taskDeclaration=Join-Path $taskRound 'OBLIGATIONS.json'
$taskWorker=Join-Path $taskRoot $Worker
if(($Worker -like '*/carve_fast.py' -or $Worker -like '*/route.py' -or $Worker -like '*/export.py') -and (Test-Path -LiteralPath (Join-Path $taskRound 'R151_CORRECTION_PENDING'))){throw 'R151 effective summit binding is being prepared'}
$taskJob=Join-Path $taskRound $Job
if(Test-Path -LiteralPath (Join-Path $taskRound 'checkpoint/CHECKPOINT.json')){throw 'Closed round'}
if(-not (Test-Path -LiteralPath $taskDeclaration)){throw 'OBLIGATIONS.json required'}
if(Test-Path -LiteralPath $taskJob){throw 'Fresh job required'}
if($Job -notmatch '^[a-z]+_r[0-9]+$'){throw 'Named job required'}
if($Wall -le 0 -or $Wall -gt 600){throw 'Short-test ceiling'}
if($Memory -gt 4294967296){throw 'Memory scope exceeded'}
$taskScratchLimit=3500000
if($Worker -like '*/carve.py' -or $Worker -like '*/carve_fast.py' -or $Worker -like '*/recover.py'){$taskScratchLimit=134217728}
if($Worker -like '*/route.py' -or $Worker -like '*/repair.py' -or $Worker -like '*/selective.py' -or $Worker -like '*/partial*.py' -or $Worker -like '*/export.py'){$taskScratchLimit=402653184}
if($Bytes -le 0 -or $Bytes -gt $taskScratchLimit){throw 'Per-worker temporary storage scope exceeded'}
$taskCtlPath=Join-Path $taskRound 'CONTROL.json'
$taskCtl=Get-Content -Raw -LiteralPath $taskCtlPath|ConvertFrom-Json
Get-ChildItem -LiteralPath $taskRound -Filter '*_owner.result.json' | ForEach-Object {$v=Get-Content -Raw -LiteralPath $_.FullName|ConvertFrom-Json; if($v.accounting.active_processes -ne 0){throw 'Active owner'}}
if($taskCtl.jobs.Count -ne @(Get-ChildItem -LiteralPath $taskRound -Filter '*_owner.result.json').Count){throw 'Unclosed owner'}
if($taskCtl.attempts_started -ne 0 -or $taskCtl.layouts_started -ne 0){throw 'Diagnostic round only'}
# The host has 32 logical CPUs. Give this worker its own four-CPU group while
# keeping the standard WindowsJob CPU count, memory and wall-clock enforcement.
$taskLauncher=Get-Process -Id $PID
$taskCpuGroup=[int64]0xF00000
if(($taskLauncher.ProcessorAffinity.ToInt64() -band $taskCpuGroup) -eq $taskCpuGroup){$taskLauncher.ProcessorAffinity=[IntPtr]$taskCpuGroup}
$env:PYTHONPATH=(Join-Path $taskRoot 'ChatGPT')+[IO.Path]::PathSeparator+(Join-Path $taskRoot 'v3_new_world/modeling/scripts')
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PROJ_NETWORK='OFF'
# Ask the gate before anything is recorded, so a refused job leaves no job folder and no control entry.
& $taskPython -B $taskGate --project $taskDataRoot --declaration $taskDeclaration --report (Join-Path $taskRound ($Job+'_precheck'))
if($LASTEXITCODE -ne 0){throw 'Obligations gate refused; see the precheck report'}
New-Item -ItemType Directory -Path $taskJob -ErrorAction Stop|Out-Null
Copy-Item -LiteralPath $taskWorker -Destination (Join-Path $taskRound ($Job+'_source.py')) -ErrorAction Stop
$taskCtl.jobs+=@{id=$Job;worker=$Worker;sha256=(Get-FileHash -LiteralPath $taskWorker -Algorithm SHA256).Hash.ToLower();wall_seconds=$Wall;output_bytes=$Bytes;memory_bytes=$Memory}
$taskCtl|ConvertTo-Json -Depth 30|Set-Content -LiteralPath $taskCtlPath -Encoding utf8
$env:OPENBLAS_NUM_THREADS=$env:OMP_NUM_THREADS=$env:MKL_NUM_THREADS=$env:NUMBA_NUM_THREADS='1'
if($Worker -like '*/efficiency.py' -or $Worker -like '*/carve_fast.py'){$env:NUMBA_NUM_THREADS='4'}
$env:NUMBA_CACHE_DIR=(Join-Path $taskJob 'w/n')
# Keep compiler cache files inside the owned tree on long Windows worktree paths.
if($env:NUMBA_CACHE_DIR -match '^[A-Za-z]:\\'){$env:NUMBA_CACHE_DIR='\\?\'+$env:NUMBA_CACHE_DIR}
$taskInterp=$taskPython
if($Worker -like '*/export.py' -or $Worker -like '*/verify*.py'){$taskInterp=Join-Path $taskDataRoot 'ChatGPT/gis_conversion_pilot_20261002_v1/.venv/Scripts/python.exe'}
& $taskPython -B $taskGate --project $taskDataRoot --declaration $taskDeclaration --report (Join-Path $taskRound ($Job+'_owner')) -- $taskPython -B -m world_model.owned_process_v4 --project $taskRoot --cwd $taskRoot --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out') --report (Join-Path $taskRound ($Job+'_owner')) --memory-bytes $Memory --output-bytes $Bytes --min-free-bytes 68719476736 --wall-seconds $Wall --cpu-count 4 -- $taskInterp -B $taskWorker --root $taskRoot --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out')
exit $LASTEXITCODE

