param([string]$Round,[string]$Job,[string]$Worker,[int]$Wall,[long]$Bytes=3500000,[long]$Memory=4294967296,[string]$Python)
# Launcher for a new evidence round, with the obligations gate in front of the supervisor.
# Copy to ChatGPT/world_model/evidence/<round>/run_job.ps1 and set the round's own limits below.
# The round must carry OBLIGATIONS.json beside this file: the regions of the world its jobs touch,
# or a statement that they touch none, with a reason. See ChatGPT/world_model/obligations/README.md.
# A worker that reads or writes real cells calls declared.require_inside(sheet, box) before loading world data.
$ErrorActionPreference='Stop'
$fjordLauncher=[Diagnostics.Process]::GetCurrentProcess()
if(($fjordLauncher.ProcessorAffinity.ToInt64() -band 0xF00) -eq 0xF00){
    $fjordLauncher.ProcessorAffinity=[IntPtr]0xF00
}
$taskRoot=(Get-Location).Path
if($Round -notmatch '^[a-z0-9_]+$'){throw 'Named round required'}
$taskRound=Join-Path $taskRoot ('ChatGPT/world_model/evidence/'+$Round)
$taskPython=Join-Path $taskRoot 'ChatGPT/world_model/.venv/Scripts/python.exe'
if($Python){$taskPython=(Resolve-Path -LiteralPath $Python).Path}
$taskDataRoot=(Resolve-Path -LiteralPath $env:CEAROI_ROOT).Path
$taskGate=Join-Path $taskRoot 'ChatGPT/world_model/obligations/obligations_gate.py'
$taskDeclaration=Join-Path $taskRound 'OBLIGATIONS.json'
$taskWorker=Join-Path $taskRoot $Worker
if($Round -cne 'pm46' -or $Worker -cnotin @('ChatGPT/world_model/evidence/pm46/prepare.py','ChatGPT/world_model/evidence/pm46/arcmap.py')){throw 'Outside this bounded production review map'}
$taskJob=Join-Path $taskRound $Job
if(Test-Path -LiteralPath (Join-Path $taskRound 'checkpoint/CHECKPOINT.json')){throw 'Closed round'}
if(-not (Test-Path -LiteralPath $taskDeclaration)){throw 'OBLIGATIONS.json required'}
if(Test-Path -LiteralPath $taskJob){throw 'Fresh job required'}
if($Job -notmatch '^[a-z]+_r[0-9]+$'){throw 'Named job required'}
if($Wall -le 0 -or $Wall -gt 600){throw 'Short-test ceiling'}
if($Memory -gt 4294967296){throw 'Memory scope exceeded'}
$pm46Limit=if($Worker -like '*/prepare.py'){100663296}else{25165824}
if($Bytes -le 0 -or $Bytes -gt $pm46Limit){throw 'Output scope exceeded'}
$taskCtlPath=Join-Path $taskRound 'CONTROL.json'
$taskCtl=Get-Content -Raw -LiteralPath $taskCtlPath|ConvertFrom-Json
Get-ChildItem -LiteralPath $taskRound -Filter '*_owner.result.json' | ForEach-Object {$v=Get-Content -Raw -LiteralPath $_.FullName|ConvertFrom-Json; if($v.accounting.active_processes -ne 0){throw 'Active owner'}}
if($taskCtl.jobs.Count -ne @(Get-ChildItem -LiteralPath $taskRound -Filter '*_owner.result.json').Count){throw 'Unclosed owner'}
if($taskCtl.attempts_started -ne 0 -or $taskCtl.layouts_started -ne 0){throw 'Diagnostic round only'}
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
$env:NUMBA_CACHE_DIR=(Join-Path $taskJob 'w/n')
# Keep compiler cache files inside the owned tree on long Windows worktree paths.
if($env:NUMBA_CACHE_DIR -match '^[A-Za-z]:\\'){$env:NUMBA_CACHE_DIR='\\?\'+$env:NUMBA_CACHE_DIR}
$taskInterp=$taskPython
if($Worker -like '*/arcmap.py'){$taskInterp='C:/Program Files/ArcGIS/Pro/bin/Python/envs/arcgispro-py3/python.exe'}
& $taskPython -B $taskGate --project $taskDataRoot --declaration $taskDeclaration --report (Join-Path $taskRound ($Job+'_owner')) -- $taskPython -B -m world_model.owned_process_v4 --project $taskRoot --cwd $taskRoot --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out') --report (Join-Path $taskRound ($Job+'_owner')) --memory-bytes $Memory --output-bytes $Bytes --min-free-bytes 68719476736 --wall-seconds $Wall --cpu-count 4 -- $taskInterp -B $taskWorker --root $taskRoot --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out')
$jobExit=$LASTEXITCODE
$precheck=Join-Path $taskRound ($Job+'_precheck.obligations.json')
$declaration=Join-Path $taskRound ($Job+'_owner.obligations.json')
$final=Join-Path $taskRound ($Job+'_owner.result.json')
if($jobExit -eq 0 -and (Test-Path -LiteralPath $final) -and (Test-Path -LiteralPath $precheck) -and (Test-Path -LiteralPath $declaration)){
    $closed=Get-Content -Raw -LiteralPath $final|ConvertFrom-Json
    $before=(Get-FileHash -LiteralPath $precheck -Algorithm SHA256).Hash.ToLower()
    $after=(Get-FileHash -LiteralPath $declaration -Algorithm SHA256).Hash.ToLower()
    if($closed.exit_code -eq 0 -and $closed.accounting.active_processes -eq 0 -and $before -ceq $after){
        @{path=(Split-Path -Leaf $precheck);retained_exact_copy=(Split-Path -Leaf $declaration);sha256=$after;bytes=(Get-Item -LiteralPath $precheck).Length}|ConvertTo-Json|Set-Content -LiteralPath (Join-Path $taskRound ($Job+'_precheck.alias.json')) -Encoding utf8
        Remove-Item -LiteralPath $precheck
    }
}
$cache=Join-Path $taskJob 'w/n'
if((Test-Path -LiteralPath $final) -and (Test-Path -LiteralPath $cache)){
    $closed=Get-Content -Raw -LiteralPath $final|ConvertFrom-Json
    $actual=(Resolve-Path -LiteralPath $cache).Path
    $expected=[IO.Path]::GetFullPath((Join-Path $taskJob 'w/n'))
    if($closed.accounting.active_processes -eq 0 -and $actual -ceq $expected){
        Remove-Item -LiteralPath $actual -Recurse -Force
    }
}
exit $jobExit







