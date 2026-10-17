$ErrorActionPreference = 'Stop'
$carrandPython = 'C:\Users\Zakalwe\AppData\Local\Programs\Python\Python313\python.exe'
$carrandTools = 'ChatGPT/model_update_review_20261009/tools/'
& $carrandPython -B ($carrandTools + 'stage_carrand_local_full_v1.py')
if ($LASTEXITCODE -ne 0) {throw 'Source preparation failed; no retry.'}
foreach ($carrandRegion in @(213,165)) {
    foreach ($carrandPhase in @('full','equivalence')) {
        & $carrandPython -B ($carrandTools + 'prepare_carrand_local_' + $carrandPhase + '_v1.py') $carrandRegion
        if ($LASTEXITCODE -ne 0) {throw 'Profile preparation failed; no retry.'}
        $carrandStem = 'carrand_local_region_{0:D3}_{1}_v1' -f $carrandRegion,$carrandPhase
        & $carrandPython -B ($carrandTools + 'launch_carrand_scoped_worker_v5.py') --report ('ChatGPT/world_model/evidence/' + $carrandStem + '.json')
        if ($LASTEXITCODE -ne 0) {throw 'Bounded worker failed; no retry.'}
        $carrandReceipt = Get-Content -LiteralPath ('ChatGPT/world_model/evidence/' + $carrandStem + '.json') -Raw | ConvertFrom-Json
        if (-not $carrandReceipt.passed -or -not $carrandReceipt.result.passed) {throw 'Receipt failed; sequence stopped.'}
        Write-Output ('Verified region {0}: {1}' -f $carrandRegion,$carrandPhase)
    }
}
