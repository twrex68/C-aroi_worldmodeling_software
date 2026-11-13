param([Parameter(Mandatory=$true)][ValidateSet('diagnose','refusals','pit','focused','prepare','candidate','verify','tests')][string]$Step,[string]$Suffix='r1')
$ErrorActionPreference='Stop'
$projectRoot=(Resolve-Path (Join-Path $PSScriptRoot '../../../..')).Path
$modelPython=Join-Path $projectRoot 'ChatGPT/world_model/.venv/Scripts/python.exe'
$env:PYTHONPATH=(Join-Path $projectRoot 'ChatGPT')+';'+(Join-Path $projectRoot 'v3_new_world/modeling/scripts')
$env:PYTHONDONTWRITEBYTECODE='1';$env:OPENBLAS_NUM_THREADS=$env:OMP_NUM_THREADS=$env:MKL_NUM_THREADS=$env:NUMBA_NUM_THREADS='1'
$roundRoot=Join-Path $projectRoot 'ChatGPT/world_model/evidence/LP_R04_20261025/dcr12'
$jobRoot=Join-Path $roundRoot ($Step+'_'+$Suffix);$outputRoot=Join-Path $jobRoot 'out'
New-Item -ItemType Directory -Path $jobRoot -ErrorAction Stop | Out-Null
$arguments=@('-B')
switch ($Step) {
 'diagnose' {$cap=60;$arguments+=@('v3_new_world/modeling/scripts/_scratch/diagnose_connectivity_20261112.py','--out',$outputRoot)}
 'pit' {$cap=60;$arguments+=@('v3_new_world/modeling/scripts/_scratch/diagnose_remaining_pit_20261112.py','--out',$outputRoot)}
 'refusals' {$cap=60;$arguments+=@('v3_new_world/modeling/scripts/_scratch/diagnose_breach_refusals_20261112.py','--out',$outputRoot)}
 'focused' {$cap=120;$arguments+=@('v3_new_world/modeling/scripts/_scratch/focused_connectivity_20261112.py','--out',$outputRoot)}
 'prepare' {$cap=30;$arguments+=@('v3_new_world/modeling/scripts/_scratch/prepare_connectivity_20261112.py','--out',$outputRoot)}
 'candidate' {$cap=180;$arguments+=@('v3_new_world/modeling/scripts/_scratch/capture_carver_chain_20261112.py','v3_new_world/modeling/scripts/c1_s12_medium_chain_v64.py','--district-carver',(Join-Path $roundRoot 'prepare_r4/out/PROFILE.json'),'--out',$outputRoot)}
 'verify' {$cap=90;$arguments+=@('v3_new_world/modeling/scripts/_scratch/verify_connectivity_20261112.py','--out',$outputRoot)}
 'tests' {$cap=300;$arguments+=@('ChatGPT/world_model/tools/run_contract_tests_v5.py','--report',(Join-Path $outputRoot 'TESTS.json'))}
}
& $modelPython -B -m world_model.owned_process_v3 --project $projectRoot --cwd $projectRoot --work (Join-Path $jobRoot 'work') --out $outputRoot --report (Join-Path $roundRoot ($Step+'_'+$Suffix+'_owner')) --memory-bytes 4294967296 --output-bytes 100000000 --min-free-bytes 68719476736 --wall-seconds $cap --cpu-count 4 -- $modelPython @arguments
exit $LASTEXITCODE
