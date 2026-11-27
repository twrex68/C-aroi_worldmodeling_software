param(
  [Parameter(Mandatory)][ValidateSet('plan_r1','render_r1')][string]$Job,
  [Parameter(Mandatory)][string]$Python
)
$ErrorActionPreference='Stop'
$taskRoot=(Get-Location).Path
$taskRound=Join-Path $taskRoot 'ChatGPT/world_model/evidence/bp27'
$taskGate=Join-Path $taskRoot 'ChatGPT/world_model/obligations/obligations_gate.py'
$taskDataRoot=(Resolve-Path -LiteralPath $env:CEAROI_ROOT).Path
$taskPython=(Resolve-Path -LiteralPath $Python).Path
$taskCtlPath=Join-Path $taskRound 'CONTROL.json'
$taskCtl=Get-Content -LiteralPath $taskCtlPath -Raw | ConvertFrom-Json
$taskDeclaration=Join-Path $taskRound 'OBLIGATIONS.json'
$taskJob=Join-Path $taskRound $Job
if((Test-Path -LiteralPath (Join-Path $taskRound 'checkpoint/CHECKPOINT.json')) -or (Test-Path -LiteralPath $taskJob)){
  throw 'Expected a fresh review job in an open round'
}
if($taskCtl.round -cne 'bp27' -or $taskCtl.attempts_started -ne 0 -or $taskCtl.layouts_authorized -ne 1 -or $taskCtl.layouts_started -ne 0){throw 'One D-109 cartographic review only'}
$taskResults=@(Get-ChildItem -LiteralPath $taskRound -Filter '*_owner.result.json')
if($taskResults.Count -ne $taskCtl.jobs.Count){throw 'Unclosed owner'}
foreach($entry in $taskResults){
  $prior=Get-Content -LiteralPath $entry.FullName -Raw|ConvertFrom-Json
  if($prior.accounting.active_processes -ne 0){throw 'Active owner'}
}
$render=$Job -ceq 'render_r1'
if($render){
  $taskPlan=Join-Path $taskRound 'plan_r1/out/MAP_PLAN.json'
  if(-not (Test-Path -LiteralPath $taskPlan)){throw 'Map geometry and label placement must pass before spending the layout'}
  $prior=Get-Content -Raw -LiteralPath (Join-Path $taskRound 'plan_r1_owner.result.json') | ConvertFrom-Json
  if($prior.state -ne 'WORKER_EXITED' -or $prior.exit_code -ne 0){throw 'Cartographic preflight failed'}
}
$workerName=if($render){'render.py'}else{'plan.py'}
$worker=Join-Path $taskRound $workerName
$env:PYTHONPATH=(Join-Path $taskRoot 'ChatGPT')+[IO.Path]::PathSeparator+(Join-Path $taskRoot 'v3_new_world/modeling/scripts')
$env:PYTHONDONTWRITEBYTECODE='1'
$env:OPENBLAS_NUM_THREADS=$env:OMP_NUM_THREADS=$env:MKL_NUM_THREADS=$env:NUMBA_NUM_THREADS='1'
& $taskPython -B $taskGate --project $taskDataRoot --declaration $taskDeclaration --report (Join-Path $taskRound ($Job+'_precheck'))
if($LASTEXITCODE -ne 0){throw 'Obligations gate refused the cartographic scope'}
New-Item -ItemType Directory -Path $taskJob -ErrorAction Stop|Out-Null
$taskCtl.jobs+=@{id=$Job;worker='ChatGPT/world_model/evidence/bp27/'+$workerName;sha256=(Get-FileHash -LiteralPath $worker).Hash.ToLower();wall_seconds=300;output_bytes=3500000;memory_bytes=4294967296}
if($render){$taskCtl.layouts_started=1}
$taskCtl|ConvertTo-Json -Depth 15|Set-Content -LiteralPath $taskCtlPath -Encoding utf8
& $taskPython -B $taskGate --project $taskDataRoot --declaration $taskDeclaration --report (Join-Path $taskRound ($Job+'_owner')) -- $taskPython -B -m world_model.owned_process_v4 --project $taskRoot --cwd $taskRoot --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out') --report (Join-Path $taskRound ($Job+'_owner')) --memory-bytes 4294967296 --output-bytes 3500000 --min-free-bytes 68719476736 --wall-seconds 300 --cpu-count 4 -- $taskPython -B $worker --root $taskRoot --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out')
exit $LASTEXITCODE
