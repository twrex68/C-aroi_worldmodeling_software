param([Parameter(Mandatory)][string]$Python)
$ErrorActionPreference='Stop'
$taskRoot=(Get-Location).Path
$taskPython=(Resolve-Path -LiteralPath $Python).Path
$taskRound=Join-Path $taskRoot 'ChatGPT/world_model/evidence/bp27'
$taskGate=Join-Path $taskRoot 'ChatGPT/world_model/obligations/obligations_gate.py'
$taskCtlPath=Join-Path $taskRound 'CONTROL.json'
$taskCtl=Get-Content -Raw -LiteralPath $taskCtlPath|ConvertFrom-Json
$taskJob=Join-Path $taskRound 'annotate_r1'
$taskDeclaration=Join-Path $taskRound 'OBLIGATIONS_ANNOTATION.json'
$taskWorker=Join-Path $taskRound 'annotate.py'
$taskResults=@(Get-ChildItem -LiteralPath $taskRound -Filter '*_owner.result.json')
if((Test-Path -LiteralPath $taskJob) -or (Test-Path -LiteralPath (Join-Path $taskRound 'checkpoint/CHECKPOINT.json')) -or $taskCtl.jobs.Count -ne 2 -or $taskResults.Count -ne 2 -or $taskCtl.attempts_started -ne 0 -or $taskCtl.layouts_started -ne 1 -or $taskCtl.layouts_authorized -ne 1){throw 'Expected the completed original plate and its two owned jobs'}
foreach($file in $taskResults){$r=Get-Content -Raw -LiteralPath $file.FullName | ConvertFrom-Json; if($r.state -ne 'WORKER_EXITED' -or $r.exit_code -ne 0 -or $r.accounting.active_processes -ne 0){throw 'Original worker failure or active process'}}
$env:PYTHONPATH=(Join-Path $taskRoot 'ChatGPT')+[IO.Path]::PathSeparator+(Join-Path $taskRoot 'v3_new_world/modeling/scripts')
$env:PYTHONDONTWRITEBYTECODE='1'
$env:OPENBLAS_NUM_THREADS=$env:OMP_NUM_THREADS=$env:MKL_NUM_THREADS=$env:NUMBA_NUM_THREADS='1'
& $taskPython -B $taskGate --project $env:CEAROI_ROOT --declaration $taskDeclaration --report (Join-Path $taskRound 'annotate_r1_precheck')
if($LASTEXITCODE -ne 0){throw 'Fresh annotation gate refused'}
New-Item -ItemType Directory -Path $taskJob|Out-Null
$taskCtl.jobs+=@{id='annotate_r1';worker='ChatGPT/world_model/evidence/bp27/annotate.py';sha256=(Get-FileHash -LiteralPath $taskWorker).Hash.ToLower();wall_seconds=300;output_bytes=3500000;memory_bytes=4294967296;additional_layouts=0}
$taskCtl|ConvertTo-Json -Depth 15|Set-Content -LiteralPath $taskCtlPath -Encoding utf8
& $taskPython -B $taskGate --project $env:CEAROI_ROOT --declaration $taskDeclaration --report (Join-Path $taskRound 'annotate_r1_owner') -- $taskPython -B -m world_model.owned_process_v4 --project $taskRoot --cwd $taskRoot --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out') --report (Join-Path $taskRound 'annotate_r1_owner') --memory-bytes 4294967296 --output-bytes 3500000 --min-free-bytes 68719476736 --wall-seconds 300 --cpu-count 4 -- $taskPython -B $taskWorker --root $taskRoot --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out')
exit $LASTEXITCODE
