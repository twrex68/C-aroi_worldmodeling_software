$ErrorActionPreference = 'Stop'
$carrandPython = 'C:\Users\Zakalwe\AppData\Local\Programs\Python\Python313\python.exe'
$carrandTools = 'ChatGPT/model_update_review_20261009/tools/'
$carrandProof = Get-Content -LiteralPath 'ChatGPT/world_model/evidence/carrand_native195_prefix_verified_v1.json' -Raw | ConvertFrom-Json
if (-not $carrandProof.passed -or -not $carrandProof.result.passed) {throw 'Native continuation comparison must pass first.'}
& $carrandPython -B ($carrandTools + 'stage_carrand_native195_continuation_v1.py')
if ($LASTEXITCODE -ne 0) {throw 'Source setup failed; no retry.'}
$carrandParent = 'carrand_native195_segment_050_v1'
for ($carrandTarget=75; $carrandTarget -le 600; $carrandTarget+=25) {
    & $carrandPython -B ($carrandTools + 'prepare_carrand_native195_segment_v2.py') $carrandParent $carrandTarget
    if ($LASTEXITCODE -ne 0) {throw 'Profile preparation failed; no retry.'}
    $carrandStem = 'carrand_native195_segment_{0:D3}_v1' -f $carrandTarget
    & $carrandPython -B ($carrandTools + 'launch_carrand_native_worker_v1.py') --report ('ChatGPT/world_model/evidence/' + $carrandStem + '.json')
    if ($LASTEXITCODE -ne 0) {throw 'Bounded native worker failed; no retry.'}
    $carrandReceipt = Get-Content -LiteralPath ('ChatGPT/world_model/evidence/' + $carrandStem + '.json') -Raw | ConvertFrom-Json
    if (-not $carrandReceipt.passed -or -not $carrandReceipt.result.passed) {throw 'Native receipt failed; sequence stopped.'}
    $carrandParent = $carrandStem
    Write-Output ('Verified native195: {0}/600' -f $carrandTarget)
}
