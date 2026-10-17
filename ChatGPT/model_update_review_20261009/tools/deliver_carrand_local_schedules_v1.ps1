$ErrorActionPreference = 'Stop'
$carrandPython = 'C:\Users\Zakalwe\AppData\Local\Programs\Python\Python313\python.exe'
$carrandTools = 'ChatGPT/model_update_review_20261009/tools/'
function Invoke-CarrandStep {
    param([string]$Script,[string[]]$Arguments)
    & $carrandPython -B ($carrandTools + $Script) @Arguments
    if ($LASTEXITCODE -ne 0) {throw ('Stopped at ' + $Script + '; no retry.')}
}
Invoke-CarrandStep 'stage_carrand_local_commit_v1.py' @()
Invoke-CarrandStep 'prepare_carrand_held_delivery_v3.py' @('--stem','carrand_local_schedules_metadata_v1','--base-profile','ChatGPT/world_model/profiles/carrand_local_region_165_equivalence_v1.json','--verification-stem','carrand_local_region_165_equivalence_v1','--hold','local_schedules_v1','--contract','140','--catalogue','88')
Invoke-CarrandStep 'launch_carrand_scoped_worker_v5.py' @('--report','ChatGPT/world_model/evidence/carrand_local_schedules_metadata_v1.json')
Invoke-CarrandStep 'prepare_carrand_bounded_preservation_v3.py' @('--diagnostic','carrand_local_schedules_metadata_v1','--stem','carrand_bounded_preservation_v33','--hold','local_schedules_v1','--catalogue','89')
Invoke-CarrandStep 'launch_carrand_scoped_worker_v5.py' @('--report','ChatGPT/world_model/evidence/carrand_bounded_preservation_v33.json')
Invoke-CarrandStep 'record_carrand_local_schedules_v1.py' @()
Invoke-CarrandStep 'prepare_carrand_held_delivery_v3.py' @('--stem','carrand_local_schedules_delivery_v1','--base-profile','ChatGPT/world_model/profiles/carrand_local_region_165_equivalence_v1.json','--verification-stem','carrand_local_region_165_equivalence_v1','--hold','local_schedules_v1','--contract','141','--catalogue','89')
Invoke-CarrandStep 'launch_carrand_scoped_worker_v5.py' @('--report','ChatGPT/world_model/evidence/carrand_local_schedules_delivery_v1.json')
Invoke-CarrandStep 'commit_carrand_local_schedules_v1.py' @('commit')
Invoke-CarrandStep 'commit_carrand_local_schedules_v1.py' @('release')
Invoke-CarrandStep 'commit_carrand_restart_v1.py' @('observe')
