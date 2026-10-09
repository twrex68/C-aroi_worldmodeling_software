# c1_l8_rollout_stage1_v1.ps1 -- R76-2 stage 1: L8 routing on the eight straightforward sheets.
# One tracked generation per sheet (l8_routing_20260923_v8_r1_<slug>), then its plate.
# Host instability (derivation 40): a failed attempt's generation folder is RENAMED aside
# (_FAILED_a<N>, never deleted) and the sheet is retried fresh, up to 4 attempts.
$ErrorActionPreference = "Continue"
$env:PYTHONFAULTHANDLER = "1"
Set-Location $PSScriptRoot
$rf = Join-Path $PSScriptRoot "..\intermediates\rf1"
$slugs = @("kal_ushar", "arisca_ulthwain", "kethara", "karas_guran", "alturasia", "kal_torith", "sironia", "maris")
foreach ($s in $slugs) {
    $tag = "r1_$s"
    $gen = Join-Path $rf "l8_routing_20260923_v8_$tag"
    $ok = $false
    for ($i = 1; $i -le 4; $i++) {
        python c1_tracked_run_v1.py --authority "R76-2 (stage 1)" --why "L8 rollout stage 1: $s (approved pilot method p8)" -- c1_l8_route_sheet_v8.py --slug $s --tag $tag
        if ($LASTEXITCODE -eq 0 -and (Test-Path (Join-Path $gen "$($s)_l8.npz"))) { $ok = $true; break }
        Write-Output "ROLL: $s attempt $i failed (rc $LASTEXITCODE)"
        if (Test-Path $gen) { Rename-Item $gen "l8_routing_20260923_v8_$($tag)_FAILED_a$i" }
    }
    if ($ok) {
        for ($j = 1; $j -le 3; $j++) {
            python c1_l8_plate_v2.py --gen "l8_routing_20260923_v8_$tag" --slug $s --scale 4
            if ($LASTEXITCODE -eq 0) { break }
        }
        Write-Output "ROLL: $s DONE"
    } else { Write-Output "ROLL: $s GAVE UP" }
}
Write-Output "ROLL: stage 1 finished"
