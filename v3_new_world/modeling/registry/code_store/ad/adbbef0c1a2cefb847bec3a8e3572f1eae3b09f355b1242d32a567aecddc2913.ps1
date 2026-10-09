# c1_pass2_leverD_chain_v1.ps1 -- R81 pass 2, lever D (level-pool lake storage routing in L8). L8-only: runs on the
# lever-C freeze of record (climate_stage_freeze_20260924_exp_p2c_f7), nothing upstream changes.
#   1 NULL regression: driver v16 WITHOUT --lake-storage on kal_torith must reproduce l8_routing_20260923_v15_p2c_kal_torith
#   2 the lever: v16 --lake-storage on all eleven sheets (tag p2d_<slug>)
# Tracked; retries (host); failed folders renamed aside; done-check requires PROVENANCE.json; strictly sequential.
$ErrorActionPreference = "Continue"
$env:PYTHONFAULTHANDLER = "1"
Set-Location $PSScriptRoot
$rf = (Resolve-Path (Join-Path $PSScriptRoot "..\intermediates\rf1")).Path
$fz = Join-Path $rf "climate_stage_freeze_20260924_exp_p2c_f7.json"
$AUTH = "R81 lever D"

function Step($name, $check, [scriptblock]$run, $genPath) {
    if ((Test-Path $check) -and (Test-Path (Join-Path $genPath "PROVENANCE.json"))) { Write-Host "CHAIN: $name already done"; return $true }
    for ($i = 1; $i -le 12; $i++) {
        & $run *> (Join-Path $rf "_leverD_$($name -replace ' ','_')_attempt$i.log")
        if ((Test-Path $check) -and (Test-Path (Join-Path $genPath "PROVENANCE.json"))) { Write-Host "CHAIN: $name DONE (attempt $i)"; return $true }
        if (Test-Path $genPath) { Rename-Item $genPath ((Split-Path $genPath -Leaf) + "_FAILED_a$i") }
    }
    Write-Host "CHAIN: $name GAVE UP"; return $false
}

$g = Join-Path $rf "l8_routing_20260924_v16_p2d_null_kal_torith"
if (-not (Step "null kal_torith" (Join-Path $g "kal_torith_l8.npz") { python c1_tracked_run_v2.py --authority $AUTH --why "lever D null regression: driver v16 without --lake-storage must reproduce v15 p2c kal_torith" -- c1_l8_route_sheet_v16.py --slug kal_torith --tag p2d_null_kal_torith --freeze $fz --purpose experiment } $g)) { exit 1 }
python -c "import numpy as np,sys; a=np.load(sys.argv[1]); b=np.load(sys.argv[2]); bad=[k for k in b.files if not np.array_equal(a[k],b[k],equal_nan=True)]; print('NULL REGRESSION', 'IDENTICAL' if not bad else 'DIFFERS '+str(bad), len(b.files), 'arrays'); sys.exit(1 if bad else 0)" (Join-Path $g "kal_torith_l8.npz") (Join-Path $rf "l8_routing_20260923_v15_p2c_kal_torith\kal_torith_l8.npz") | Out-Host
if ($LASTEXITCODE -ne 0) { Write-Host "CHAIN: STOP -- null regression failed"; exit 1 }
foreach ($s in @("kal_ushar", "arisca_ulthwain", "kethara", "karas_guran", "alturasia", "kal_torith", "sironia", "maris", "ela_tarem", "lp", "polnaria")) {
    $tag = "p2d_$s"
    $g = Join-Path $rf "l8_routing_20260924_v16_$tag"
    Step "L8 $s" (Join-Path $g "$($s)_l8.npz") { python c1_tracked_run_v2.py --authority $AUTH --why "pass 2 lever D: L8 $s with level-pool lake storage routing (w_coef 5), on the lever-C freeze" -- c1_l8_route_sheet_v16.py --slug $s --tag $tag --freeze $fz --purpose experiment --lake-storage } $g | Out-Null
}
Write-Host "CHAIN: lever D finished"
