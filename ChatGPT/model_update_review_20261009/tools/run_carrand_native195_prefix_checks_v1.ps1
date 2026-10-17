$ErrorActionPreference = 'Stop'
$carrandPython = 'C:\Users\Zakalwe\AppData\Local\Programs\Python\Python313\python.exe'
$carrandTools = 'ChatGPT/model_update_review_20261009/tools/'
function Invoke-CarrandStep {
    param([string]$Script,[string[]]$Arguments)
    & $carrandPython -B ($carrandTools + $Script) @Arguments
    if ($LASTEXITCODE -ne 0) {throw ('Stopped at ' + $Script + '; no retry.')}
}
$carrandPilot = Get-Content -LiteralPath 'ChatGPT/world_model/evidence/carrand_native195_prefix025_v2.json' -Raw | ConvertFrom-Json
if (-not $carrandPilot.passed -or -not $carrandPilot.result.passed) {throw 'Passing completed native25-step pilot required.'}
Invoke-CarrandStep 'prepare_carrand_native195_growth_v2.py' @('recovery')
Invoke-CarrandStep 'launch_carrand_native_worker_v1.py' @('--report','ChatGPT/world_model/evidence/carrand_native195_recovery_v2.json')
Invoke-CarrandStep 'stage_carrand_native195_segment_v1.py' @()
Invoke-CarrandStep 'prepare_carrand_native195_segment_v1.py' @('carrand_native195_prefix025_v2','50')
Invoke-CarrandStep 'launch_carrand_native_worker_v1.py' @('--report','ChatGPT/world_model/evidence/carrand_native195_segment_050_v1.json')
$carrandSecond = Get-Content -LiteralPath 'ChatGPT/world_model/evidence/carrand_native195_segment_050_v1.json' -Raw | ConvertFrom-Json
if (-not $carrandSecond.passed -or -not $carrandSecond.result.passed) {throw 'Passing native continuation required.'}
# Timing allowance uses the slower actual25-step job plus setup reserve. The
# supervisor still enforces the unchanged1800-second hard limit independently.
$carrandReferenceEstimate = 2 * [Math]::Max($carrandPilot.seconds,$carrandSecond.seconds) + 60
if ($carrandReferenceEstimate -ge 1800) {throw 'Measured native timing requires a shorter independent comparison within1800 seconds; no reference launched.'}
Invoke-CarrandStep 'prepare_carrand_native195_growth_v2.py' @('reference')
Invoke-CarrandStep 'launch_carrand_native_worker_v1.py' @('--report','ChatGPT/world_model/evidence/carrand_native195_reference050_v2.json')
Invoke-CarrandStep 'prepare_carrand_native195_prefix_check_v1.py' @()
Invoke-CarrandStep 'launch_carrand_scoped_worker_v5.py' @('--report','ChatGPT/world_model/evidence/carrand_native195_prefix_verified_v1.json')
