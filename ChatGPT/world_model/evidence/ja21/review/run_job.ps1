# Save the originally specified sheet once, within the unspent D-60 review time.
$ErrorActionPreference='Stop'
$taskRoot=(Get-Location).Path
$taskRound=Join-Path $taskRoot 'ChatGPT/world_model/evidence/ja21'
$taskCtlPath=Join-Path $taskRound 'CONTROL.json'
$taskCtl=Get-Content -Raw -LiteralPath $taskCtlPath|ConvertFrom-Json
$first=Get-Content -Raw -LiteralPath (Join-Path $taskRound 'render_r1_owner.result.json')|ConvertFrom-Json
$auth=Get-Content -Raw -LiteralPath (Join-Path $taskRound 'APPROVAL.json')|ConvertFrom-Json
if($taskCtl.attempts_started -ne 1 -or $taskCtl.layouts_started -ne 1 -or $auth.attempt -ne 25 -or !$auth.execution_authorized -or $auth.layouts -ne 1){throw 'Review release mismatch'}
if($first.accounting.active_processes -ne 0 -or $first.state -ne 'WORKER_FAILURE' -or $first.logical_output_bytes -ne 0 -or (Test-Path -LiteralPath (Join-Path $taskRound 'render_r1/out'))){throw 'Expected stopped empty review output'}
if(Test-Path -LiteralPath (Join-Path $taskRound 'checkpoint/CHECKPOINT.json')){throw 'Round already closed'}
$prior=@($taskCtl.jobs|Where-Object id -eq 'render_r1')
if($prior.Count -ne 1 -or $prior[0].sha256 -ne (Get-FileHash -LiteralPath (Join-Path $taskRound 'render.py')).Hash){throw 'Original layout changed'}
$taskWall=[int][math]::Floor($auth.owned_seconds[2]-$first.elapsed_seconds)
if($taskWall -lt 1 -or $taskWall -gt 119){throw 'Review time exhausted or invalid'}
$taskJob=Join-Path $taskRound 'render_r2'
New-Item -ItemType Directory -Path $taskJob -ErrorAction Stop|Out-Null
$taskWorker='ChatGPT/world_model/evidence/ja21/save_review.py'
$taskCtl.jobs+=@{id='render_r2';worker=$taskWorker;sha256=(Get-FileHash -LiteralPath $taskWorker).Hash.ToLower();wall_seconds=$taskWall;output_bytes=15000000;memory_bytes=8589934592;completes_layout='render_r1';reason='Original worker did not create its output directory and saved zero bytes.'}
$taskCtl|ConvertTo-Json -Depth 30|Set-Content -LiteralPath $taskCtlPath -Encoding utf8
$taskPython=Join-Path $taskRoot 'ChatGPT/world_model/.venv/Scripts/python.exe'
$env:PYTHONPATH=(Join-Path $taskRoot 'ChatGPT')+[IO.Path]::PathSeparator+(Join-Path $taskRoot 'v3_new_world/modeling/scripts')
$env:PYTHONDONTWRITEBYTECODE='1'
$env:OPENBLAS_NUM_THREADS=$env:OMP_NUM_THREADS=$env:MKL_NUM_THREADS=$env:NUMBA_NUM_THREADS='1'
$env:NUMBA_CACHE_DIR=(Join-Path $taskJob 'w/n')
& $taskPython -B -m world_model.owned_process_v3 --project $taskRoot --cwd $taskRoot --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out') --report (Join-Path $taskRound 'render_r2_owner') --memory-bytes 8589934592 --output-bytes 15000000 --min-free-bytes 68719476736 --wall-seconds $taskWall --cpu-count 4 -- $taskPython -B $taskWorker --root $taskRoot --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out')
exit $LASTEXITCODE
