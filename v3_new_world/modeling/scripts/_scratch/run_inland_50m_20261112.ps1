param([Parameter(Mandatory=$true)][ValidateSet('build','focused','prepare','tests','candidate','verify','render')][string]$Step,[string]$Suffix='r1')
$ErrorActionPreference='Stop'
$projectRoot=(Resolve-Path (Join-Path $PSScriptRoot '../../../..')).Path
$modelPython=Join-Path $projectRoot 'ChatGPT/world_model/.venv/Scripts/python.exe'
$env:PYTHONPATH=(Join-Path $projectRoot 'ChatGPT')+';'+(Join-Path $projectRoot 'v3_new_world/modeling/scripts')
$env:PYTHONDONTWRITEBYTECODE='1';$env:OPENBLAS_NUM_THREADS=$env:OMP_NUM_THREADS=$env:MKL_NUM_THREADS=$env:NUMBA_NUM_THREADS='1'
$roundRoot=Join-Path $projectRoot 'ChatGPT/world_model/evidence/LP_R04_20261025/lp5012'
$jobRoot=Join-Path $roundRoot ($Step+'_'+$Suffix);$outputRoot=Join-Path $jobRoot 'out'
New-Item -ItemType Directory -Path $jobRoot -ErrorAction Stop | Out-Null
$env:NUMBA_CACHE_DIR=Join-Path $jobRoot 'w/n'
$arguments=@('-B');$memory=4294967296;$bytes=100000000
switch($Step){
 'build' {$cap=15;$arguments+=@('v3_new_world/modeling/scripts/_s12_patchers/make_plains_stage_v141.py')}
 'focused' {$cap=60;$arguments+=@('v3_new_world/modeling/scripts/_scratch/check_inland_50m_20261112.py','--out',$outputRoot)}
 'prepare' {$cap=60;$arguments+=@('v3_new_world/modeling/scripts/_scratch/prepare_inland_50m_20261112.py','--out',$outputRoot)}
 'tests' {$cap=300;$arguments+=@('ChatGPT/world_model/tools/run_contract_tests_v5.py','--report',(Join-Path $outputRoot 'TESTS.json'))}
 'candidate' {$cap=900;$memory=17179869184;$bytes=2500000000;$arguments+=@('v3_new_world/modeling/scripts/_scratch/execute_inland_50m_20261112.py','--out',$outputRoot)}
 'verify' {$cap=240;$memory=8589934592;$arguments+=@('v3_new_world/modeling/scripts/_scratch/verify_inland_50m_20261112.py','--out',$outputRoot)}
 'render' {$cap=60;$bytes=30000000;$arguments+=@('v3_new_world/modeling/scripts/_scratch/render_inland_50m_20261112.py','--out',$outputRoot)}
}
$prior=Get-ChildItem -LiteralPath $roundRoot -Filter '*_owner.result.json' | ForEach-Object {Get-Content -LiteralPath $_.FullName -Raw | ConvertFrom-Json}
$spent=($prior | Measure-Object -Property elapsed_seconds -Sum).Sum
if ($spent+$cap -gt 1800) {throw 'Round allocation exceeded'}
if ($Step -eq 'verify' -and $Suffix -eq 'r2') {
 $generation=Get-Content -LiteralPath (Join-Path $roundRoot 'candidate_r1_owner.result.json') -Raw | ConvertFrom-Json
 $firstCheck=Get-Content -LiteralPath (Join-Path $roundRoot 'verify_r1_owner.result.json') -Raw | ConvertFrom-Json
 if($generation.exit_code -ne 0 -or $firstCheck.state -ne 'TIME_LIMIT' -or 900-$generation.elapsed_seconds -lt $cap){throw 'No unused generation allocation for diagnosed verifier retry'}
}
if($Step -in 'build','focused','prepare'){
 $partSpent=($prior | Where-Object {$_.start_record -match '(build|focused|prepare)_'} | Measure-Object -Property elapsed_seconds -Sum).Sum
 if($partSpent+$cap -gt 180){throw 'Integration allocation exceeded'}
}
& $modelPython -B -m world_model.owned_process_v3 --project $projectRoot --cwd $projectRoot --work (Join-Path $jobRoot 'w') --out $outputRoot --report (Join-Path $roundRoot ($Step+'_'+$Suffix+'_owner')) --memory-bytes $memory --output-bytes $bytes --min-free-bytes 68719476736 --wall-seconds $cap --cpu-count 4 -- $modelPython @arguments
exit $LASTEXITCODE
