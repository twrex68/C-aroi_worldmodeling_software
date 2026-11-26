param([string]$Job,[string]$Worker,[int]$Wall,[long]$Bytes=20000000,[long]$Memory=4294967296)
# D-62 single real attempt; per-phase caps and one immutable launch slot.
$ErrorActionPreference='Stop'
$taskRoot=(Get-Location).Path
$taskRound=Join-Path $taskRoot 'ChatGPT/world_model/evidence/jn21'
$taskPython=Join-Path $taskRoot 'ChatGPT/world_model/.venv/Scripts/python.exe'
$taskWorker=Join-Path $taskRoot $Worker
$taskJob=Join-Path $taskRound $Job
if(Test-Path -LiteralPath (Join-Path $taskRound 'checkpoint/CHECKPOINT.json')){throw 'Closed round'}
if(Test-Path -LiteralPath $taskJob){throw 'Fresh job required'}
$caps=@{candidate_r1=@('candidate.py',600,220000000,8589934592);verify_r1=@('verify.py',180,55000000,8589934592);render_r1=@('render.py',120,15000000,8589934592)}
if($Job -match '^preflight_r[0-9]+$'){
 $cap=@('preflight.py',240,60000000,4294967296)
}else{
 if(!$caps.ContainsKey($Job)){throw 'Unreleased job'}
 $cap=$caps[$Job]
}
if($Worker -ne "ChatGPT/world_model/evidence/jn21/$($cap[0])" -or $Wall -gt $cap[1] -or $Wall -le 0 -or $Bytes -gt $cap[2] -or $Memory -gt $cap[3]){throw 'Job exceeds release'}
$taskCtlPath=Join-Path $taskRound 'CONTROL.json'
$taskCtl=Get-Content -Raw -LiteralPath $taskCtlPath|ConvertFrom-Json
Get-ChildItem -LiteralPath $taskRound -Filter '*_owner.result.json' | ForEach-Object {$v=Get-Content -Raw -LiteralPath $_.FullName|ConvertFrom-Json; if($v.accounting.active_processes -ne 0){throw 'Active owner'}}
if($taskCtl.jobs.Count -ne @(Get-ChildItem -LiteralPath $taskRound -Filter '*_owner.result.json').Count){throw 'Unclosed owner'}
$release=Get-Content -Raw (Join-Path $taskRound 'APPROVAL.json')|ConvertFrom-Json
if($release.attempt -ne 26 -or !$release.execution_authorized -or $release.automatic_retries -ne 0){throw 'Release disagrees'}
if($Job -in @('verify_r1','render_r1') -and ($taskCtl.attempts_started -ne 1 -or !(Test-Path -LiteralPath (Join-Path $taskRound 'candidate_r1_owner.result.json')))){throw 'Candidate receipt required'}
if($Job -eq 'candidate_r1'){
 if($taskCtl.attempts_started -ne 0){throw 'Attempt already consumed'}
 $pre=Get-Content -Raw (Join-Path $taskRound 'PREFLIGHT.json')|ConvertFrom-Json
 if(!$pre.passed -or (Get-FileHash -LiteralPath $taskWorker).Hash -ne $pre.candidate_sha256){throw 'Unverified candidate'}
}
if($Job -eq 'render_r1' -and $taskCtl.layouts_started -ne 0){throw 'Layout already consumed'}
# Atomic directory creation precedes counters, preventing two launchers claiming the single slot.
New-Item -ItemType Directory -Path $taskJob -ErrorAction Stop|Out-Null
if($Job -eq 'candidate_r1'){$taskCtl.attempts_started++}
if($Job -eq 'render_r1'){$taskCtl.layouts_started++}
$taskCtl.jobs+=@{id=$Job;worker=$Worker;sha256=(Get-FileHash -LiteralPath $taskWorker -Algorithm SHA256).Hash.ToLower();wall_seconds=$Wall;output_bytes=$Bytes;memory_bytes=$Memory}
$taskCtl|ConvertTo-Json -Depth 30|Set-Content -LiteralPath $taskCtlPath -Encoding utf8
$env:PYTHONPATH=(Join-Path $taskRoot 'ChatGPT')+[IO.Path]::PathSeparator+(Join-Path $taskRoot 'v3_new_world/modeling/scripts')
$env:PYTHONDONTWRITEBYTECODE='1'
$env:OPENBLAS_NUM_THREADS=$env:OMP_NUM_THREADS=$env:MKL_NUM_THREADS=$env:NUMBA_NUM_THREADS='1'
$env:NUMBA_CACHE_DIR=(Join-Path $taskJob 'w/n')
$taskInterp=$taskPython
& $taskPython -B -m world_model.owned_process_v3 --project $taskRoot --cwd $taskRoot --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out') --report (Join-Path $taskRound ($Job+'_owner')) --memory-bytes $Memory --output-bytes $Bytes --min-free-bytes 68719476736 --wall-seconds $Wall --cpu-count 4 -- $taskInterp -B $taskWorker --root $taskRoot --work (Join-Path $taskJob 'w') --out (Join-Path $taskJob 'out')
exit $LASTEXITCODE
