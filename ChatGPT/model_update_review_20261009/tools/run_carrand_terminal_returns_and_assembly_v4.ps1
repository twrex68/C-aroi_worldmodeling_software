$ErrorActionPreference = 'Stop'
$carrandPython = 'C:\Users\Zakalwe\AppData\Local\Programs\Python\Python313\python.exe'
$carrandTools = 'ChatGPT/model_update_review_20261009/tools/'
$carrandEvidence = 'ChatGPT/world_model/evidence/'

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
    Invoke-CarrandStep 'prepare_carrand_terminal_large_return_v3.py' $carrandArgs
    Invoke-CarrandStep 'launch_carrand_scoped_worker_v5.py' @('--report', ($carrandEvidence + $carrandStem + '.json'))
    Confirm-CarrandReceipt $carrandStem

    $carrandArgs[0] = 'verify'
    Invoke-CarrandStep 'prepare_carrand_terminal_large_return_v3.py' $carrandArgs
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
