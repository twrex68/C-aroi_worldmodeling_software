# c1_pass2_leverB_recycling_v1.ps1 -- R81 lever B Earth check: the land-recycling ratio of l6_precip_20260924_v10_p2b.
# Retries (host instability); the phase checkpoints in _ckpt_l6_recycling_diag_20260924_v1_p2b resume. Failed folders renamed aside.
$ErrorActionPreference = "Continue"
$env:PYTHONFAULTHANDLER = "1"
Set-Location $PSScriptRoot
$rf = Join-Path $PSScriptRoot "..\intermediates\rf1"
$g = Join-Path $rf "l6_recycling_diag_20260924_v1_p2b"
$lf = (Resolve-Path (Join-Path $rf "l8_lake_field_20260923_v1\lake_field_v1.npz")).Path
$et = (Resolve-Path (Join-Path $rf "l8_water_balance_20260923_v2_p2a\water_balance_v1.npz")).Path
for ($i = 1; $i -le 20; $i++) {
    python c1_tracked_run_v2.py --authority "R81 lever B" --why "lever B Earth check: share of land precipitation recycled from land evaporation in L6 v10 p2b (tagged land-source solve)" -- c1_l6_recycling_diag_v1.py --lake-field $lf --land-et $et --storm-frac 0.5 --tag p2b --check l6_precip_20260924_v10_p2b *> (Join-Path $rf "_recycling_diag_p2b_attempt$i.log")
    if ((Test-Path (Join-Path $g "report.json")) -and (Test-Path (Join-Path $g "PROVENANCE.json"))) { Write-Output "RECYCLING DIAG DONE (attempt $i)"; exit 0 }
    if (Test-Path $g) { Rename-Item $g ((Split-Path $g -Leaf) + "_FAILED_a$i") }
    Write-Output "attempt $i failed"
}
Write-Output "RECYCLING DIAG GAVE UP"; exit 1
