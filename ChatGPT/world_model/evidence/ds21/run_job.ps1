param([Parameter(Mandatory=$true)][string]$Job)
$ErrorActionPreference='Stop'
$taskRoot=(Get-Location).Path
$taskRound=$PSScriptRoot
$taskCtl=Get-Content -LiteralPath (Join-Path $taskRound 'CONTROL.json') -Raw -Encoding utf8|ConvertFrom-Json
$task=$taskCtl.jobs.$Job
if(-not $task -or (Test-Path (Join-Path $taskRound 'checkpoint/CHECKPOINT.json'))){throw 'Unreleased or closed'}
$taskJob=Join-Path $taskRound $Job
if(Test-Path -LiteralPath $taskJob){throw 'One launch per job'}
foreach($r in (Get-ChildItem $taskRound -Filter '*_owner.start.json')){
    $result=$r.FullName.Replace('_owner.start.json','_owner.result.json')
    if(-not (Test-Path -LiteralPath $result) -or (Get-Content -LiteralPath $result -Raw|ConvertFrom-Json).accounting.active_processes -ne 0){throw 'Previous owner not closed'}
}
if($Job -eq 'plane100'){
    $prev=Get-Content -LiteralPath (Join-Path $taskRound 'plane50/out/RESULT.json') -Raw|ConvertFrom-Json
    if(-not $prev.integrity -or -not $prev.gate.passed){throw '50 km stop condition'}
}
$taskScope=$taskCtl.scopes.($task.scope)
$taskUsed=0.0
$taskBytes=0L
foreach($def in $taskCtl.jobs.psobject.Properties){
    if($def.Value.scope -ne $task.scope){continue}
    $p=Join-Path $taskRound ($def.Name+'_owner.result.json')
    if(Test-Path $p){$taskUsed+=(Get-Content -Raw -LiteralPath $p|ConvertFrom-Json).elapsed_seconds}
    $dir=Join-Path $taskRound $def.Name
    if(Test-Path $dir){$taskBytes+=(Get-ChildItem -Recurse -File -LiteralPath $dir|Measure-Object Length -Sum).Sum}
}
if($taskUsed+$task.seconds -gt $taskScope.seconds -or $taskBytes+$task.bytes+5000000 -gt $taskScope.bytes){throw 'Group cap'}
if($Job -notin @('plane50','plane100','verify','catalogue')){
   if(-not (Test-Path (Join-Path $taskRound 'catalogue/out/CATALOGUE.json'))){throw 'Catalogue first'}
}
$taskPython=Join-Path $taskRoot 'ChatGPT/world_model/.venv/Scripts/python.exe'
$taskInterp=$taskPython
if($task.scope -eq 'cores'){$taskInterp=Join-Path $taskRoot 'ChatGPT/gis_conversion_pilot_20261002_v1/.venv/Scripts/python.exe'}
$taskWorker=Join-Path $taskRound $task.file
if(-not (Test-Path -LiteralPath $taskWorker)){throw 'Worker missing'}
New-Item -ItemType Directory -Path $taskJob|Out-Null
$env:CEAROI_DS21_JOB=$Job
$env:PYTHONPATH=(Join-Path $taskRoot 'ChatGPT')+[IO.Path]::PathSeparator+(Join-Path $taskRoot 'v3_new_world/modeling/scripts')
$env:PYTHONDONTWRITEBYTECODE='1'
$env:OPENBLAS_NUM_THREADS=$env:OMP_NUM_THREADS=$env:MKL_NUM_THREADS=$env:NUMBA_NUM_THREADS='1'
& $taskPython -B -m world_model.owned_process_v3 --project $taskRoot --cwd $taskRoot --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out') --report (Join-Path $taskRound ($Job+'_owner')) --memory-bytes $taskCtl.memory --output-bytes $task.bytes --min-free-bytes 68719476736 --wall-seconds $task.seconds --cpu-count 4 -- $taskInterp -B $taskWorker --root $taskRoot --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out')
exit $LASTEXITCODE
