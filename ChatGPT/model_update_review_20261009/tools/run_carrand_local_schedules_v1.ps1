$ErrorActionPreference = 'Stop'
$carrandPython = 'C:\Users\Zakalwe\AppData\Local\Programs\Python\Python313\python.exe'
$carrandTools = 'ChatGPT/model_update_review_20261009/tools/'
foreach ($carrandRegion in @(213,165)) {
    $carrandTotal = if ($carrandRegion -eq 213) {300} else {600}
    $carrandDone = 26
    $carrandParent = 'carrand_local_region_{0:D3}_segment_026_v1' -f $carrandRegion
    while ($carrandDone -lt $carrandTotal) {
        $carrandTarget = [Math]::Min($carrandDone + 25, $carrandTotal)
        & $carrandPython -B ($carrandTools + 'prepare_carrand_local_segment_v2.py') $carrandRegion $carrandParent $carrandTarget
        if ($LASTEXITCODE -ne 0) {throw 'Preparation failed; no retry.'}
        $carrandStem = 'carrand_local_region_{0:D3}_segment_{1:D3}_v1' -f $carrandRegion,$carrandTarget
        & $carrandPython -B ($carrandTools + 'launch_carrand_scoped_worker_v5.py') --report ('ChatGPT/world_model/evidence/' + $carrandStem + '.json')
        if ($LASTEXITCODE -ne 0) {throw 'Bounded worker failed; no retry.'}
        $carrandReceipt = Get-Content -LiteralPath ('ChatGPT/world_model/evidence/' + $carrandStem + '.json') -Raw | ConvertFrom-Json
        if (-not $carrandReceipt.passed -or -not $carrandReceipt.result.passed) {throw 'Receipt failed; sequence stopped.'}
        $carrandDone = $carrandTarget
        $carrandParent = $carrandStem
        Write-Output ('Verified region {0}: {1}/{2}' -f $carrandRegion,$carrandDone,$carrandTotal)
    }
}
