# c1_l8_rollout_polnaria_v1.ps1 -- R76-2 stage 3a: L8 on Polnaria (driver v11 via cearoi_sheet_geom_v2: the R10-4
# azimuthal-equidistant sheet, partition v4), then its plate. Failed attempts renamed aside, never deleted.
$ErrorActionPreference = "Continue"
$env:PYTHONFAULTHANDLER = "1"
Set-Location $PSScriptRoot
$rf = Join-Path $PSScriptRoot "..\intermediates\rf1"
$s = "polnaria"; $tag = "r3_polnaria"
$gen = Join-Path $rf "l8_routing_20260923_v11_$tag"
$ok = $false
for ($i = 1; $i -le 4; $i++) {
    python c1_tracked_run_v2.py --authority "R76-2 stage 3" --why "L8 on Polnaria (polar azeq sheet)" -- c1_l8_route_sheet_v11.py --slug $s --tag $tag
    if ($LASTEXITCODE -eq 0 -and (Test-Path (Join-Path $gen "$($s)_l8.npz"))) { $ok = $true; break }
    Write-Output "ROLL: $s attempt $i failed (rc $LASTEXITCODE)"
    if (Test-Path $gen) { Rename-Item $gen "l8_routing_20260923_v11_$($tag)_FAILED_a$i" }
}
if ($ok) {
    for ($j = 1; $j -le 3; $j++) { python c1_l8_plate_v3.py --gen "l8_routing_20260923_v11_$tag" --slug $s --scale 4; if ($LASTEXITCODE -eq 0) { break } }
    Write-Output "ROLL: $s DONE"
} else { Write-Output "ROLL: $s GAVE UP" }
