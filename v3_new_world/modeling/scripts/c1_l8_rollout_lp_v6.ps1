# c1_l8_rollout_lp_v6.ps1 (driver v15: capture applied last, distinct rivers) -- R76-2 stage 2: L8 on LP (driver v10: authored rim R78-2, Carrand falls R77-1,
# Riftlands aquifer rule R15-6), then its plate. Failed attempts are renamed aside (_FAILED_a<N>), never deleted.
$ErrorActionPreference = "Continue"
$env:PYTHONFAULTHANDLER = "1"
Set-Location $PSScriptRoot
$rf = Join-Path $PSScriptRoot "..\intermediates\rf1"
$s = "lp"; $tag = "r7_lp"
$gen = Join-Path $rf "l8_routing_20260923_v15_$tag"
$ok = $false
for ($i = 1; $i -le 4; $i++) {
    python c1_tracked_run_v2.py --authority "R76-2 stage 2; R77-1; R78-2; R80; R80-3" --why "L8 on LP: R80-3 captured falls, binding capture" -- c1_l8_route_sheet_v15.py --slug $s --tag $tag
    if ($LASTEXITCODE -eq 0 -and (Test-Path (Join-Path $gen "$($s)_l8.npz"))) { $ok = $true; break }
    Write-Output "ROLL: $s attempt $i failed (rc $LASTEXITCODE)"
    if (Test-Path $gen) { Rename-Item $gen "l8_routing_20260923_v15_$($tag)_FAILED_a$i" }
}
if ($ok) {
    for ($j = 1; $j -le 3; $j++) { python c1_l8_plate_v3.py --gen "l8_routing_20260923_v15_$tag" --slug $s --scale 4; if ($LASTEXITCODE -eq 0) { break } }
    Write-Output "ROLL: $s DONE"
} else { Write-Output "ROLL: $s GAVE UP" }
