$ErrorActionPreference = 'Stop'
$carrandPython = 'C:\Users\Zakalwe\AppData\Local\Programs\Python\Python313\python.exe'
$carrandTools = 'ChatGPT/model_update_review_20261009/tools/'
$carrandEvidence = 'ChatGPT/world_model/evidence/'
$carrandStem = 'carrand_v6_terminal_preservation_v100'
$carrandReportPath = $carrandEvidence + $carrandStem + '.json'
$carrandCataloguePath = $carrandEvidence + 'carrand_data_preservation_v100.json'

if (Test-Path -LiteralPath $carrandReportPath) {
    throw 'Catalogue100 worker receipt already exists; inspect it before any retry.'
}
if (Test-Path -LiteralPath $carrandCataloguePath) {
    throw 'Catalogue100 root copy already exists; inspect it before any retry.'
}

& $carrandPython -B ($carrandTools + 'prepare_carrand_v6_terminal_preservation_v100.py')
if ($LASTEXITCODE -ne 0) { throw 'Catalogue100 preparation failed; no bounded audit started.' }
& $carrandPython -B ($carrandTools + 'launch_carrand_scoped_worker_v5.py') --report $carrandReportPath
if ($LASTEXITCODE -ne 0) { throw 'Catalogue100 bounded audit failed; no root copy created.' }

$carrandReport = Get-Content -LiteralPath $carrandReportPath -Raw | ConvertFrom-Json
$carrandControlPath = $carrandEvidence + $carrandStem + '.work/CARRAND_DATA_PRESERVATION_v100.json'
if (-not $carrandReport.passed -or -not $carrandReport.result.passed -or
    $carrandReport.accounting.active_processes -ne 0 -or
    $carrandReport.result.control.path -ne $carrandControlPath -or
    -not (Test-Path -LiteralPath $carrandControlPath)) {
    throw 'Catalogue100 bounded receipt or expected control path failed; no root copy created.'
}
$carrandControl = Get-Item -LiteralPath $carrandControlPath
$carrandControlHash = (Get-FileHash -LiteralPath $carrandControlPath -Algorithm SHA256).Hash.ToLowerInvariant()
$carrandCatalogue = Get-Content -LiteralPath $carrandControlPath -Raw | ConvertFrom-Json
if ($carrandReport.result.control.bytes -ne $carrandControl.Length -or
    $carrandReport.result.control.sha256 -ne $carrandControlHash -or
    $carrandCatalogue.schema -ne 'carrand-data-preservation-audit-v3-bounded' -or
    -not $carrandCatalogue.passed -or @($carrandCatalogue.failures).Count -ne 0 -or
    $carrandCatalogue.previous_catalogue.path -ne ($carrandEvidence + 'carrand_data_preservation_v99.json')) {
    throw 'Catalogue100 control identity or integrity failed; no root copy created.'
}

Copy-Item -LiteralPath $carrandControlPath -Destination $carrandCataloguePath -ErrorAction Stop
$carrandRoot = Get-Item -LiteralPath $carrandCataloguePath
$carrandRootHash = (Get-FileHash -LiteralPath $carrandCataloguePath -Algorithm SHA256).Hash.ToLowerInvariant()
if ($carrandRoot.Length -ne $carrandControl.Length -or $carrandRootHash -ne $carrandControlHash) {
    throw 'Catalogue100 root copy differs from the passing bounded control.'
}
Write-Output ('Catalogue100 preserved and matched: ' + $carrandCataloguePath)
