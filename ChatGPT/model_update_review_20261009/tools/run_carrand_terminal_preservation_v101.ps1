$ErrorActionPreference = 'Stop'
$carrandPython = 'C:\Users\Zakalwe\AppData\Local\Programs\Python\Python313\python.exe'
$carrandTools = 'ChatGPT/model_update_review_20261009/tools/'
$carrandEvidence = 'ChatGPT/world_model/evidence/'
$carrandStem = 'carrand_v7_terminal_preservation_v101'
$carrandReportPath = $carrandEvidence + $carrandStem + '.json'
$carrandCataloguePath = $carrandEvidence + 'carrand_data_preservation_v101.json'

if (Test-Path -LiteralPath $carrandReportPath) {
    throw 'Catalogue101 worker receipt already exists; inspect it before any retry.'
}
if (Test-Path -LiteralPath $carrandCataloguePath) {
    throw 'Catalogue101 root copy already exists; inspect it before any retry.'
}

& $carrandPython -B ($carrandTools + 'prepare_carrand_v7_terminal_preservation_v101.py')
if ($LASTEXITCODE -ne 0) { throw 'Catalogue101 preparation failed; no bounded audit started.' }
& $carrandPython -B ($carrandTools + 'launch_carrand_scoped_worker_v5.py') --report $carrandReportPath
if ($LASTEXITCODE -ne 0) { throw 'Catalogue101 bounded audit failed; no root copy created.' }

$carrandReport = Get-Content -LiteralPath $carrandReportPath -Raw | ConvertFrom-Json
$carrandControlPath = $carrandEvidence + $carrandStem + '.work/CARRAND_DATA_PRESERVATION_v101.json'
if (-not $carrandReport.passed -or -not $carrandReport.result.passed -or
    $carrandReport.accounting.active_processes -ne 0 -or
    $carrandReport.result.control.path -ne $carrandControlPath -or
    -not (Test-Path -LiteralPath $carrandControlPath)) {
    throw 'Catalogue101 bounded receipt or expected control path failed; no root copy created.'
}
$carrandControl = Get-Item -LiteralPath $carrandControlPath
$carrandControlHash = (Get-FileHash -LiteralPath $carrandControlPath -Algorithm SHA256).Hash.ToLowerInvariant()
$carrandCatalogue = Get-Content -LiteralPath $carrandControlPath -Raw | ConvertFrom-Json
if ($carrandReport.result.control.bytes -ne $carrandControl.Length -or
    $carrandReport.result.control.sha256 -ne $carrandControlHash -or
    $carrandCatalogue.schema -ne 'carrand-data-preservation-audit-v3-bounded' -or
    -not $carrandCatalogue.passed -or @($carrandCatalogue.failures).Count -ne 0 -or
    $carrandCatalogue.previous_catalogue.path -ne ($carrandEvidence + 'carrand_data_preservation_v100.json')) {
    throw 'Catalogue101 control identity or integrity failed; no root copy created.'
}

Copy-Item -LiteralPath $carrandControlPath -Destination $carrandCataloguePath -ErrorAction Stop
$carrandRoot = Get-Item -LiteralPath $carrandCataloguePath
$carrandRootHash = (Get-FileHash -LiteralPath $carrandCataloguePath -Algorithm SHA256).Hash.ToLowerInvariant()
if ($carrandRoot.Length -ne $carrandControl.Length -or $carrandRootHash -ne $carrandControlHash) {
    throw 'Catalogue101 root copy differs from the passing bounded control.'
}
Write-Output ('Catalogue101 preserved and matched: ' + $carrandCataloguePath)
