$ErrorActionPreference = 'Stop'
$carrandPython = 'C:\Users\Zakalwe\AppData\Local\Programs\Python\Python313\python.exe'
$carrandTools = 'ChatGPT/model_update_review_20261009/tools/'
function Invoke-CarrandStep {
    param([string]$Script,[string[]]$Arguments)
    & $carrandPython -B ($carrandTools + $Script) @Arguments
    if ($LASTEXITCODE -ne 0) {throw ('Stopped at ' + $Script + '; no retry.')}
}
Invoke-CarrandStep 'prepare_carrand_native195_return_v1.py' @('build')
Invoke-CarrandStep 'launch_carrand_scoped_worker_v5.py' @('--report','ChatGPT/world_model/evidence/carrand_native195_return_v1.json')
Invoke-CarrandStep 'prepare_carrand_native195_return_v1.py' @('verify')
Invoke-CarrandStep 'launch_carrand_scoped_worker_v5.py' @('--report','ChatGPT/world_model/evidence/carrand_native195_return_verified_v1.json')
Invoke-CarrandStep 'stage_carrand_native195_completion_commit_v1.py' @()
Invoke-CarrandStep 'prepare_carrand_held_delivery_v3.py' @('--stem','carrand_native195_completion_metadata_v1','--base-profile','ChatGPT/world_model/profiles/carrand_native195_return_verified_v1.json','--verification-stem','carrand_native195_return_verified_v1','--hold','native195_growth_v1','--contract','142','--catalogue','90')
Invoke-CarrandStep 'launch_carrand_scoped_worker_v5.py' @('--report','ChatGPT/world_model/evidence/carrand_native195_completion_metadata_v1.json')
Invoke-CarrandStep 'prepare_carrand_bounded_preservation_v3.py' @('--diagnostic','carrand_native195_completion_metadata_v1','--stem','carrand_bounded_preservation_v35','--hold','native195_growth_v1','--catalogue','91')
Invoke-CarrandStep 'launch_carrand_scoped_worker_v5.py' @('--report','ChatGPT/world_model/evidence/carrand_bounded_preservation_v35.json')
Invoke-CarrandStep 'record_carrand_native195_completion_v1.py' @()
Invoke-CarrandStep 'prepare_carrand_held_delivery_v3.py' @('--stem','carrand_native195_completion_delivery_v1','--base-profile','ChatGPT/world_model/profiles/carrand_native195_return_verified_v1.json','--verification-stem','carrand_native195_return_verified_v1','--hold','native195_growth_v1','--contract','143','--catalogue','91')
Invoke-CarrandStep 'launch_carrand_scoped_worker_v5.py' @('--report','ChatGPT/world_model/evidence/carrand_native195_completion_delivery_v1.json')
Invoke-CarrandStep 'commit_carrand_native195_completion_v1.py' @('commit')
Invoke-CarrandStep 'commit_carrand_native195_completion_v1.py' @('release')
Invoke-CarrandStep 'commit_carrand_restart_v1.py' @('observe')
