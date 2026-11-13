param([Parameter(Mandatory=$true)][ValidateSet('build','focused','prepare','verify','cost','publish','memory','tests')][string]$Step,[string]$Suffix='r1')
$ErrorActionPreference='Stop'
$projectRoot=(Resolve-Path (Join-Path $PSScriptRoot '../../../..')).Path
$modelPython=Join-Path $projectRoot 'ChatGPT/world_model/.venv/Scripts/python.exe'
$env:PYTHONPATH=(Join-Path $projectRoot 'ChatGPT')+';'+(Join-Path $projectRoot 'v3_new_world/modeling/scripts')
$env:PYTHONDONTWRITEBYTECODE='1';$env:OPENBLAS_NUM_THREADS=$env:OMP_NUM_THREADS=$env:MKL_NUM_THREADS=$env:NUMBA_NUM_THREADS='1'
$roundRoot=Join-Path $projectRoot 'ChatGPT/world_model/evidence/LP_R04_20261025/rss12'
$jobRoot=Join-Path $roundRoot ($Step+'_'+$Suffix);$outputRoot=Join-Path $jobRoot 'out'
New-Item -ItemType Directory -Path $jobRoot -ErrorAction Stop | Out-Null
$env:NUMBA_CACHE_DIR=Join-Path $jobRoot 'work/numba'
$arguments=@('-B')
switch ($Step) {
 'build' {$cap=15;$arguments+=@('v3_new_world/modeling/scripts/_s12_patchers/make_plains_stage_v140.py')}
 'focused' {$cap=45;$arguments+=@('v3_new_world/modeling/scripts/_scratch/check_receiving_stencil_20261112.py','--out',$outputRoot)}
 'prepare' {$cap=45;$arguments+=@('v3_new_world/modeling/scripts/_scratch/prepare_metric_controls_20261112_v2.py','--out',$outputRoot)}
 'verify' {$cap=30;$arguments+=@('v3_new_world/modeling/scripts/_scratch/verify_metric_controls_20261112_v2.py','--out',$outputRoot)}
 'cost' {$cap=60;$arguments+=@('v3_new_world/modeling/scripts/_scratch/measure_receiving_roots_20261112.py','--out',$outputRoot)}
 'publish' {$cap=30;$arguments+=@('v3_new_world/modeling/scripts/_scratch/measure_file_checkpoint_20261112.py','--out',$outputRoot)}
 'memory' {$memorySpent=(Get-ChildItem -LiteralPath $roundRoot -Filter 'memory_*_owner.result.json' | ForEach-Object {(Get-Content -LiteralPath $_.FullName -Raw | ConvertFrom-Json).elapsed_seconds} | Measure-Object -Sum).Sum;$cap=60-$memorySpent;if($cap -le 0){throw 'Memory diagnostic allocation exhausted'};$arguments+=@('v3_new_world/modeling/scripts/_scratch/measure_carver_liveness_20261112.py','--out',$outputRoot)}
 'tests' {$cap=300;$arguments+=@('ChatGPT/world_model/tools/run_contract_tests_v5.py','--report',(Join-Path $outputRoot 'TESTS.json'))}
}
& $modelPython -B -m world_model.owned_process_v3 --project $projectRoot --cwd $projectRoot --work (Join-Path $jobRoot 'work') --out $outputRoot --report (Join-Path $roundRoot ($Step+'_'+$Suffix+'_owner')) --memory-bytes 4294967296 --output-bytes 100000000 --min-free-bytes 68719476736 --wall-seconds $cap --cpu-count 4 -- $modelPython @arguments
exit $LASTEXITCODE
