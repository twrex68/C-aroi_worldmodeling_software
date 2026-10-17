$ErrorActionPreference = 'Stop'
$carrandPython = 'C:\Users\Zakalwe\AppData\Local\Programs\Python\Python313\python.exe'
$carrandTools = 'ChatGPT/model_update_review_20261009/tools/'
$carrandEvidence = 'ChatGPT/world_model/evidence/'
$carrandChain = $carrandEvidence + 'carrand_continuation_chain_v7/'

$carrandLaunch = Get-Content -LiteralPath ($carrandEvidence + 'carrand_continuation_chain_v7_launch.json') -Raw | ConvertFrom-Json
$carrandPlan = Get-Content -LiteralPath 'ChatGPT/world_model/profiles/carrand_continuation_plan_v7.json' -Raw | ConvertFrom-Json
if ($carrandLaunch.schema -ne 'carrand-controller-launch-v7' -or
    $carrandLaunch.controller_pid -ne 22436 -or
    $carrandLaunch.creation_filetime -ne 134367248914068530 -or
    $carrandPlan.remaining_jobs -ne 497 -or
    (Test-Path -LiteralPath ($carrandChain + 'STOPPED.json')) -or
    -not (Test-Path -LiteralPath ($carrandChain + 'COMPLETE.json'))) {
    throw 'The exact v7 continuation has not completed cleanly; terminal work is held.'
}
$carrandComplete = Get-Content -LiteralPath ($carrandChain + 'COMPLETE.json') -Raw | ConvertFrom-Json
$carrandLast = Get-Content -LiteralPath ($carrandChain + 'JOB_0497_RESULT.json') -Raw | ConvertFrom-Json
if (-not $carrandComplete.passed -or
    -not $carrandComplete.all_requested_raw_growth_complete -or
    $carrandComplete.completed_jobs -ne $carrandPlan.remaining_jobs -or
    -not $carrandLast.passed -or
    $carrandLast.task.region -ne 12 -or
    $carrandLast.task.step -ne $carrandLast.task.total -or
    (Get-Process -Id $carrandLaunch.controller_pid -ErrorAction SilentlyContinue)) {
    throw 'The v7 completion, final receipt, or exited controller check failed.'
}

$carrandPreservationStem = 'carrand_v7_terminal_preservation_v101'
$carrandPreservationReportPath = $carrandEvidence + $carrandPreservationStem + '.json'
$carrandCataloguePath = $carrandEvidence + 'carrand_data_preservation_v101.json'
if (-not (Test-Path -LiteralPath $carrandPreservationReportPath) -or
    -not (Test-Path -LiteralPath $carrandCataloguePath)) {
    throw 'Catalogue101 and its bounded receipt must pass before terminal native returns.'
}
$carrandPreservationReport = Get-Content -LiteralPath $carrandPreservationReportPath -Raw | ConvertFrom-Json
$carrandCatalogue = Get-Content -LiteralPath $carrandCataloguePath -Raw | ConvertFrom-Json
$carrandCatalogueFile = Get-Item -LiteralPath $carrandCataloguePath
$carrandCatalogueHash = (Get-FileHash -LiteralPath $carrandCataloguePath -Algorithm SHA256).Hash.ToLowerInvariant()
$carrandBoundCataloguePath = $carrandPreservationReport.result.control.path
if ($carrandBoundCataloguePath -ne ($carrandEvidence + $carrandPreservationStem + '.work/CARRAND_DATA_PRESERVATION_v101.json') -or
    -not (Test-Path -LiteralPath $carrandBoundCataloguePath)) {
    throw 'The bounded catalogue101 control file is missing or points outside its exact work directory.'
}
$carrandBoundCatalogueFile = Get-Item -LiteralPath $carrandBoundCataloguePath
$carrandBoundCatalogueHash = (Get-FileHash -LiteralPath $carrandBoundCataloguePath -Algorithm SHA256).Hash.ToLowerInvariant()
if (-not $carrandPreservationReport.passed -or
    -not $carrandPreservationReport.result.passed -or
    $carrandPreservationReport.accounting.active_processes -ne 0 -or
    -not $carrandCatalogue.passed -or
    @($carrandCatalogue.failures).Count -ne 0 -or
    $carrandCatalogue.schema -ne 'carrand-data-preservation-audit-v3-bounded' -or
    $carrandCatalogue.previous_catalogue.path -ne ($carrandEvidence + 'carrand_data_preservation_v100.json') -or
    $carrandPreservationReport.result.control.bytes -ne $carrandCatalogueFile.Length -or
    $carrandPreservationReport.result.control.sha256 -ne $carrandCatalogueHash -or
    $carrandPreservationReport.result.control.bytes -ne $carrandBoundCatalogueFile.Length -or
    $carrandPreservationReport.result.control.sha256 -ne $carrandBoundCatalogueHash) {
    throw 'Catalogue101 failed or its root copy differs from the bounded worker control.'
}

function Invoke-CarrandStep {
    param([string]$Script, [string[]]$Arguments)
    & $carrandPython -B ($carrandTools + $Script) @Arguments
    if ($LASTEXITCODE -ne 0) { throw ('Stopped at ' + $Script + '; no retry.') }
}

function Confirm-CarrandReceipt {
    param([string]$Stem)
    $path = $carrandEvidence + $Stem + '.json'
    $receipt = Get-Content -LiteralPath $path -Raw | ConvertFrom-Json
    if (-not $receipt.passed -or -not $receipt.result.passed -or $receipt.accounting.active_processes -ne 0) {
        throw ('Failed or active bounded receipt: ' + $path)
    }
}

$carrandPrevious = 'carrand_texture_native_returns_v1'
$carrandPreviousProof = 'carrand_texture_native_returns_verified_v1'
foreach ($carrandRegion in @(121, 143, 4, 12)) {
    $carrandStem = 'carrand_principal_region_{0:D3}_return_v1' -f $carrandRegion
    $carrandArgs = @('return', '--region', [string]$carrandRegion, '--stem', $carrandStem,
                     '--previous', $carrandPrevious, '--previous-proof', $carrandPreviousProof)
    Invoke-CarrandStep 'prepare_carrand_terminal_large_return_v5.py' $carrandArgs
    Invoke-CarrandStep 'launch_carrand_scoped_worker_v5.py' @('--report', ($carrandEvidence + $carrandStem + '.json'))
    Confirm-CarrandReceipt $carrandStem

    $carrandArgs[0] = 'verify'
    Invoke-CarrandStep 'prepare_carrand_terminal_large_return_v5.py' $carrandArgs
    Invoke-CarrandStep 'launch_carrand_scoped_worker_v5.py' @('--report', ($carrandEvidence + $carrandStem + '_verified.json'))
    Confirm-CarrandReceipt ($carrandStem + '_verified')
    $carrandPrevious = $carrandStem
    $carrandPreviousProof = $carrandStem + '_verified'
    Write-Output ('Verified terminal native return: region ' + $carrandRegion)
}

$carrandLatestProof = $carrandEvidence + $carrandPreviousProof + '.work/CARRAND_LARGE_NATIVE_RETURN_VERIFIED_v1.json'
Invoke-CarrandStep 'plan_carrand_native_assembly_v1.py' @('--latest-proof', $carrandLatestProof,
    '--output', ($carrandEvidence + 'carrand_native_assembly_plan_v2.json'))
Invoke-CarrandStep 'prepare_carrand_complete_native_assembly_v1.py' @('build',
    '--latest-proof-stem', $carrandPreviousProof)
Invoke-CarrandStep 'launch_carrand_scoped_worker_v5.py' @('--report',
    ($carrandEvidence + 'carrand_complete_owned_native_v1.json'))
Confirm-CarrandReceipt 'carrand_complete_owned_native_v1'
Invoke-CarrandStep 'prepare_carrand_complete_native_assembly_v1.py' @('verify',
    '--latest-proof-stem', $carrandPreviousProof)
Invoke-CarrandStep 'launch_carrand_scoped_worker_v5.py' @('--report',
    ($carrandEvidence + 'carrand_complete_owned_native_v1_verified.json'))
Confirm-CarrandReceipt 'carrand_complete_owned_native_v1_verified'
Write-Output 'Verified complete raw native ownership assembly.'

Invoke-CarrandStep 'prepare_carrand_fit_raw_support_v1.py' @('build')
Invoke-CarrandStep 'launch_carrand_scoped_worker_v5.py' @('--report',
    ($carrandEvidence + 'carrand_fit_raw_support_v1.json'))
Confirm-CarrandReceipt 'carrand_fit_raw_support_v1'
Invoke-CarrandStep 'prepare_carrand_fit_raw_support_v1.py' @('verify')
Invoke-CarrandStep 'launch_carrand_scoped_worker_v5.py' @('--report',
    ($carrandEvidence + 'carrand_fit_raw_support_v1_verified.json'))
Confirm-CarrandReceipt 'carrand_fit_raw_support_v1_verified'
Write-Output 'Verified sparse raw support for the original whole fit; ordered fitting remains pending.'
