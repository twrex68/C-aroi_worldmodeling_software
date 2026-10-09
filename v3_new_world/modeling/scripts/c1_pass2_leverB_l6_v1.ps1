# c1_pass2_leverB_l6_v1.ps1 -- R81 pass 2, lever B: L6 v10 with land evaporation from L8 stage A (p2a) + lever A lake field.
# Retries up to 20 times (host instability); the phase checkpoints in _ckpt_l6_precip_20260924_v10_p2b resume the solve.
# Failed generation folders are renamed aside, never deleted.
$ErrorActionPreference = "Continue"
$env:PYTHONFAULTHANDLER = "1"
Set-Location $PSScriptRoot
$rf = Join-Path $PSScriptRoot "..\intermediates\rf1"
$g = Join-Path $rf "l6_precip_20260924_v10_p2b"
$lf = (Resolve-Path (Join-Path $rf "l8_lake_field_20260923_v1\lake_field_v1.npz")).Path
$et = (Resolve-Path (Join-Path $rf "l8_water_balance_20260923_v2_p2a\water_balance_v1.npz")).Path
for ($i = 1; $i -le 20; $i++) {
    python c1_tracked_run_v2.py --authority "R81 lever B" --why "pass 2 lever B: L8 stage A (p2a) land evaporation replaces the fixed 40% recycling; lever A lake field retained" -- c1_l6_precip_v10.py --lake-field $lf --land-et $et --storm-frac 0.5 --tag p2b *> (Join-Path $rf "_l6_v10_p2b_attempt$i.log")
    if (Test-Path (Join-Path $g "l6_precip_v1.npz")) { Write-Output "L6 v10 p2b DONE (attempt $i)"; exit 0 }
    if (Test-Path $g) { Rename-Item $g ((Split-Path $g -Leaf) + "_FAILED_a$i") }
    Write-Output "attempt $i failed"
}
Write-Output "L6 v10 p2b GAVE UP"; exit 1
