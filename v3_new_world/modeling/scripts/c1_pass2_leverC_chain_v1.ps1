# c1_pass2_leverC_chain_v1.ps1 -- R81 pass 2, lever C (seasonal snow albedo, entry 55): the FULL L4 loop + L6-L8.
# The snow-albedo air2d (l4_air2d_20260924_v5_p2c) moves the wind lags (land 107.6 -> 119.5 Ed, circulation 123.9 -> 127.1;
# l5_lag_check_20260924_v1_p2c), so the adopted chain (the R71 replay order) is re-run:
#   F0 air2d=p2c -> winds v7 (--lag-entry air2d) -> F1 -> ocean v7 -> F2 -> thermal core v3 -> F3 -> coupling v3 -> F4
#   -> air2d v5 --snow-wb p2b (tag p2c_loop) -> F5 -> L6 v10 (lever A lake field + lever B p2a land ET, unchanged) -> F6
#   -> L7 -> F7 -> stage A -> L8 x 11 sheets
# Every stage tracked; retries (host); failed generation folders renamed aside, never deleted; strictly sequential.
$ErrorActionPreference = "Continue"
$env:PYTHONFAULTHANDLER = "1"
Set-Location $PSScriptRoot
$rf = (Resolve-Path (Join-Path $PSScriptRoot "..\intermediates\rf1")).Path
$R = "v3_new_world/modeling/intermediates/rf1"
$AUTH = "R81 lever C"
$ov = New-Object System.Collections.ArrayList

function Step($name, $check, [scriptblock]$run, $genPath) {
    if (Test-Path $check) { Write-Host "CHAIN: $name already done"; return $true }
    for ($i = 1; $i -le 12; $i++) {
        & $run *> (Join-Path $rf "_leverC_$($name -replace ' ','_')_attempt$i.log")
        if ((Test-Path $check) -and ((-not $genPath) -or (Test-Path (Join-Path $genPath "PROVENANCE.json")))) { Write-Host "CHAIN: $name DONE (attempt $i)"; return $true }
        if ($genPath -and (Test-Path $genPath)) { Rename-Item $genPath ((Split-Path $genPath -Leaf) + "_FAILED_a$i") }
    }
    Write-Host "CHAIN: $name GAVE UP"; return $false
}
function Freeze($n, $entry, $relpath, $ver) {
    $script:ov = [System.Collections.ArrayList]@($script:ov | Where-Object { -not $_.StartsWith("$entry=") })
    [void]$script:ov.Add("$entry=$relpath@$ver")
    $f = Join-Path $rf "climate_stage_freeze_20260924_exp_p2c_f$n.json"
    $args_ = @("c1_climate_stage_freeze_v6.py", "--out", $f)
    foreach ($o in $script:ov) { $args_ += @("--override", $o) }
    if (-not (Step "freeze f$n" $f { python @args_ } $null)) { exit 1 }
    return $f
}

$F0 = Freeze 0 "air2d" "$R/l4_air2d_20260924_v5_p2c/air2d_v1.npz" "20260924_v5_p2c"
$g = Join-Path $rf "l5_winds_20260922_v7_p2c"
if (-not (Step "winds" (Join-Path $g "l5_winds_v7.npz") { python c1_tracked_run_v2.py --authority $AUTH --why "lever C: winds with the lag derived from the snow-albedo air2d (p2c)" -- c1_l5_winds_v7.py --tag p2c --freeze $F0 --purpose experiment --lag-entry air2d } $g)) { exit 1 }
$F1 = Freeze 1 "winds" "$R/l5_winds_20260922_v7_p2c/l5_winds_v7.npz" "20260922_v7_p2c"
$g = Join-Path $rf "l4_ocean_20260922_v7_p2c_ocean"
if (-not (Step "ocean" (Join-Path $g "psi_annual.npz") { python c1_tracked_run_v2.py --authority $AUTH --why "lever C: ocean on the p2c winds" -- c1_l4_ocean_repointed_v7.py --run --topo flat --tag p2c_ocean --freeze $F1 --purpose experiment } $g)) { exit 1 }
$F2 = Freeze 2 "ocean_psi" "$R/l4_ocean_20260922_v7_p2c_ocean/psi_annual.npz" "20260922_v7_p2c_ocean"
$g = Join-Path $rf "l4_thermal_core_20260922_v3_p2c"
if (-not (Step "thermal core" (Join-Path $g "thermal_core_v1.npz") { python c1_tracked_run_v2.py --authority $AUTH --why "lever C: thermal core on the p2c ocean" -- c1_l4_thermal_core_v3.py --tag p2c --freeze $F2 --purpose experiment } $g)) { exit 1 }
$F3 = Freeze 3 "thermal_core" "$R/l4_thermal_core_20260922_v3_p2c/thermal_core_v1.npz" "20260922_v3_p2c"
$g = Join-Path $rf "l4_ocean_ebm_couple_20260922_v3_p2c"
$core = Join-Path $rf "l4_thermal_core_20260922_v3_p2c\thermal_core_v1.npz"
if (-not (Step "coupling" (Join-Path $g "coupled_v1.npz") { python c1_tracked_run_v2.py --authority $AUTH --why "lever C: ocean-EBM coupling on the p2c core (R71-2 constants: B_sea 15, s0 1.002, greenhouse 1.065)" -- c1_l4_ocean_ebm_couple_v3.py --b-sea 15 --tag p2c --s0-scale 1.002 --greenhouse 1.065 --core $core --freeze $F3 --purpose experiment } $g)) { exit 1 }
$F4 = Freeze 4 "climate_coupled" "$R/l4_ocean_ebm_couple_20260922_v3_p2c/coupled_v1.npz" "20260922_v3_p2c"
$g = Join-Path $rf "l4_air2d_20260924_v5_p2c_loop"
$cp = Join-Path $rf "l4_ocean_ebm_couple_20260922_v3_p2c"
if (-not (Step "air2d" (Join-Path $g "air2d_v1.npz") { python c1_tracked_run_v2.py --authority $AUTH --why "lever C: air2d v5 (seasonal snow albedo, p2b snow) on the p2c coupling and winds" -- c1_l4_air2d_v5.py --tag p2c_loop --coupled $cp --s0-scale 1.002 --freeze $F4 --purpose experiment --snow-wb l8_water_balance_20260923_v2_p2b } $g)) { exit 1 }
$F5 = Freeze 5 "air2d" "$R/l4_air2d_20260924_v5_p2c_loop/air2d_v1.npz" "20260924_v5_p2c_loop"
$g = Join-Path $rf "l6_precip_20260924_v10_p2c"
$lf = Join-Path $rf "l8_lake_field_20260923_v1\lake_field_v1.npz"
$et = Join-Path $rf "l8_water_balance_20260923_v2_p2a\water_balance_v1.npz"
if (-not (Step "L6" (Join-Path $g "l6_precip_v1.npz") { python c1_tracked_run_v2.py --authority $AUTH --why "lever C: L6 v10 on the p2c loop (levers A and B carried unchanged: lake field v1, p2a land ET)" -- c1_l6_precip_v10.py --lake-field $lf --land-et $et --storm-frac 0.5 --tag p2c --freeze $F5 --purpose experiment } $g)) { exit 1 }
$F6 = Freeze 6 "precip" "$R/l6_precip_20260924_v10_p2c/l6_precip_v1.npz" "20260924_v10_p2c"
$g = Join-Path $rf "l7_koppen_20260922_v3_p2c"
if (-not (Step "L7" (Join-Path $g "l7_koppen_v1.npz") { python c1_tracked_run_v2.py --authority $AUTH --why "lever C: Koppen on the p2c loop" -- c1_l7_koppen_v3.py --l6 l6_precip_20260924_v10_p2c --tag p2c --freeze $F6 --purpose experiment } $g)) { exit 1 }
$F7 = Freeze 7 "koppen" "$R/l7_koppen_20260922_v3_p2c/l7_koppen_v1.npz" "20260922_v3_p2c"
$g = Join-Path $rf "l8_water_balance_20260923_v2_p2c"
if (-not (Step "stageA" (Join-Path $g "water_balance_v1.npz") { python c1_tracked_run_v2.py --authority $AUTH --why "lever C: stage A water balance on the p2c loop" -- c1_l8_water_balance_v2.py --tag p2c --freeze $F7 --purpose experiment } $g)) { exit 1 }
foreach ($s in @("kal_ushar", "arisca_ulthwain", "kethara", "karas_guran", "alturasia", "kal_torith", "sironia", "maris", "ela_tarem", "lp", "polnaria")) {
    $tag = "p2c_$s"
    $g = Join-Path $rf "l8_routing_20260923_v15_$tag"
    Step "L8 $s" (Join-Path $g "$($s)_l8.npz") { python c1_tracked_run_v2.py --authority $AUTH --why "lever C: L8 routing $s on the p2c loop" -- c1_l8_route_sheet_v15.py --slug $s --tag $tag --freeze $F7 --purpose experiment } $g | Out-Host
}
Write-Host "CHAIN: lever C finished"
