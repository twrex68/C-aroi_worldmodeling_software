# c1_pass2_leverC_air2d_v1.ps1 -- R81 pass 2, lever C (seasonal snow albedo, entry 55): air2d v5.
#   1 NULL regression: v5 without --snow-wb (tag p2c_null) must reproduce the adopted l4_air2d_20260922_v4_r69_sth
#   2 the lever run: v5 --snow-wb l8_water_balance_20260923_v2_p2b (tag p2c)
# Inputs as the adopted air2d (coupled v3_r69_sth, s0 1.002); winds/ocean/stitch through the p2b experiment freeze
# (identical to production v16 for those entries). Retries (host); checkpoints resume; failed folders renamed aside.
$ErrorActionPreference = "Continue"
$env:PYTHONFAULTHANDLER = "1"
Set-Location $PSScriptRoot
$rf = (Resolve-Path (Join-Path $PSScriptRoot "..\intermediates\rf1")).Path
$fz = Join-Path $rf "climate_stage_freeze_20260924_exp_p2b_v1.json"
$cp = Join-Path $rf "l4_ocean_ebm_couple_20260922_v3_r69_sth"

function Run($tag, $why, $extra) {
    $g = Join-Path $rf "l4_air2d_20260924_v5_$tag"
    for ($i = 1; $i -le 15; $i++) {
        $cmd = @("c1_tracked_run_v2.py", "--authority", "R81 lever C", "--why", $why, "--", "c1_l4_air2d_v5.py", "--tag", $tag,
                 "--coupled", $cp, "--s0-scale", "1.002", "--freeze", $fz, "--purpose", "experiment") + $extra
        python @cmd *> (Join-Path $rf "_air2d_v5_$($tag)_attempt$i.log")
        if ((Test-Path (Join-Path $g "air2d_v1.npz")) -and (Test-Path (Join-Path $g "PROVENANCE.json"))) { Write-Output "air2d $tag DONE (attempt $i)"; return $true }
        if (Test-Path $g) { Rename-Item $g ((Split-Path $g -Leaf) + "_FAILED_a$i") }
        Write-Output "air2d $tag attempt $i failed"
    }
    Write-Output "air2d $tag GAVE UP"; return $false
}

if (-not (Run "p2c_null" "lever C null regression: air2d v5 without snow must reproduce v4_r69_sth" @())) { exit 1 }
python -c "import numpy as np,sys; a=np.load(sys.argv[1]); b=np.load(sys.argv[2]); bad=[k for k in b.files if not np.array_equal(a[k],b[k])]; print('NULL REGRESSION', 'IDENTICAL' if not bad else 'DIFFERS '+str(bad), len(b.files), 'arrays'); sys.exit(1 if bad else 0)" (Join-Path $rf "l4_air2d_20260924_v5_p2c_null\air2d_v1.npz") (Join-Path $rf "l4_air2d_20260922_v4_r69_sth\air2d_v1.npz")
if ($LASTEXITCODE -ne 0) { Write-Output "STOP: null regression failed"; exit 1 }
if (-not (Run "p2c" "pass 2 lever C: seasonal L8 snow albedo (p2b snow cover) on the air2d land column, energy-neutral" @("--snow-wb", "l8_water_balance_20260923_v2_p2b"))) { exit 1 }
Write-Output "LEVER C air2d finished"
