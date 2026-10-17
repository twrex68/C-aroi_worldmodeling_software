$ErrorActionPreference = 'Stop'
$carrandPython = 'C:\Users\Zakalwe\AppData\Local\Programs\Python\Python313\python.exe'
$carrandTools = 'ChatGPT/model_update_review_20261009/tools/'
$carrandInputs = Get-Content -LiteralPath 'ChatGPT/world_model/evidence/carrand_local_inputs_verified_v1.work/CARRAND_LOCAL_INPUTS_VERIFIED_v1.json' -Raw | ConvertFrom-Json
$carrandPilot = Get-Content -LiteralPath 'ChatGPT/world_model/evidence/carrand_context_region_125_full_v1.json' -Raw | ConvertFrom-Json
if (-not $carrandInputs.passed -or -not $carrandPilot.passed) {throw 'Verified inputs and region125 required.'}
$carrandRows = @($carrandInputs.regions | Where-Object { $_.initial_region -notin @(125,165,213) } | Sort-Object model_cells -Descending)
if ($carrandRows.Count -ne 48) {throw 'Expected48 remaining rows-up regions.'}
foreach ($carrandRow in $carrandRows) {
    $carrandRegion = [int]$carrandRow.initial_region
    & $carrandPython -B ($carrandTools + 'prepare_carrand_context_full_v1.py') $carrandRegion
    if ($LASTEXITCODE -ne 0) {throw 'Profile preparation failed; no retry.'}
    $carrandStem = 'carrand_context_region_{0:D3}_full_v1' -f $carrandRegion
    & $carrandPython -B ($carrandTools + 'launch_carrand_scoped_worker_v5.py') --report ('ChatGPT/world_model/evidence/' + $carrandStem + '.json')
    if ($LASTEXITCODE -ne 0) {throw 'Bounded worker failed; no retry.'}
    $carrandReceipt = Get-Content -LiteralPath ('ChatGPT/world_model/evidence/' + $carrandStem + '.json') -Raw | ConvertFrom-Json
    if (-not $carrandReceipt.passed -or -not $carrandReceipt.result.passed) {throw 'Receipt failed; sequence stopped.'}
    Write-Output ('Verified complete context region {0}' -f $carrandRegion)
}
