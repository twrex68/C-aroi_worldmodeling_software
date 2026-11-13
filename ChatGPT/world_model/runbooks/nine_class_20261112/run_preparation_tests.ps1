# Preparation validation only. This does not launch any roster stage.
$ErrorActionPreference='Stop'
$projectRoot=(Resolve-Path (Join-Path $PSScriptRoot '../../../..')).Path
$modelPython=Join-Path $projectRoot 'ChatGPT/world_model/.venv/Scripts/python.exe'
$roundRoot=Join-Path $projectRoot 'ChatGPT/world_model/evidence/rbp12'
$jobRoot=Join-Path $roundRoot 'tests_r1'
New-Item -ItemType Directory -Path $jobRoot -ErrorAction Stop | Out-Null
$outputRoot=Join-Path $jobRoot 'out'
$env:PYTHONPATH=(Join-Path $projectRoot 'ChatGPT')+[IO.Path]::PathSeparator+(Join-Path $projectRoot 'v3_new_world/modeling/scripts')
$env:PYTHONDONTWRITEBYTECODE='1'
$env:OPENBLAS_NUM_THREADS=$env:OMP_NUM_THREADS=$env:MKL_NUM_THREADS=$env:NUMBA_NUM_THREADS='1'
$env:NUMBA_CACHE_DIR=Join-Path $jobRoot 'w/n'
& $modelPython -B -m world_model.owned_process_v3 --project $projectRoot --cwd $projectRoot --work (Join-Path $jobRoot 'w') --out $outputRoot --report (Join-Path $roundRoot 'tests_r1_owner') --memory-bytes 4294967296 --output-bytes 100000000 --min-free-bytes 68719476736 --wall-seconds 300 --cpu-count 4 -- $modelPython -B (Join-Path $projectRoot 'ChatGPT/world_model/tools/run_contract_tests_v5.py') --report (Join-Path $outputRoot 'TESTS.json')
exit $LASTEXITCODE
