# c1_pass2_leverA_chain_v1.ps1 -- R81 pass 2, lever A (L8 lake surfaces into L6): the downstream chain.
#   1 experiment freeze (precip -> l6_precip_20260924_v9_p2a; nothing else changed)
#   2 L7 Koppen   3 stage A water balance   4 L8 routing on all eleven sheets
# Host instability: every step retries up to 12 times; failed generation folders are renamed aside, never deleted.
# Strictly sequential (tracked runs must not overlap).
$ErrorActionPreference = "Continue"
$env:PYTHONFAULTHANDLER = "1"
Set-Location $PSScriptRoot
$rf = Join-Path $PSScriptRoot "..\intermediates\rf1"
$fz = Join-Path $rf "climate_stage_freeze_20260924_exp_p2a_v1.json"
$l6 = "v3_new_world/modeling/intermediates/rf1/l6_precip_20260924_v9_p2a/l6_precip_v1.npz"

function Step($name, $check, [scriptblock]$run, $genPath) {
    for ($i = 1; $i -le 12; $i++) {
        & $run *> $null
        if (Test-Path $check) { Write-Output "CHAIN: $name DONE (attempt $i)"; return $true }
        if ($genPath -and (Test-Path $genPath)) { Rename-Item $genPath ((Split-Path $genPath -Leaf) + "_FAILED_a$i") }
    }
    Write-Output "CHAIN: $name GAVE UP"; return $false
}

Step "freeze" $fz { python c1_climate_stage_freeze_v6.py --out $fz --override "precip=$l6@20260924_v9_p2a" } $null | Out-Null
if (-not (Test-Path $fz)) { Write-Output "CHAIN: stop (no freeze)"; exit 1 }
$g7 = Join-Path $rf "l7_koppen_20260922_v3_p2a"
Step "L7" (Join-Path $g7 "l7_koppen_v1.npz") { python c1_tracked_run_v2.py --authority "R81 lever A" --why "pass 2 lever A: Koppen on L6 v9 p2a" -- c1_l7_koppen_v3.py --l6 l6_precip_20260924_v9_p2a --tag p2a } $g7
$gA = Join-Path $rf "l8_water_balance_20260923_v2_p2a"
Step "stageA" (Join-Path $gA "water_balance_v1.npz") { python c1_tracked_run_v2.py --authority "R81 lever A" --why "pass 2 lever A: stage A water balance on L6 v9 p2a" -- c1_l8_water_balance_v2.py --tag p2a --freeze $fz --purpose experiment } $gA
$slugs = @("kal_ushar", "arisca_ulthwain", "kethara", "karas_guran", "alturasia", "kal_torith", "sironia", "maris", "ela_tarem", "lp", "polnaria")
foreach ($s in $slugs) {
    $tag = "p2a_$s"
    $g = Join-Path $rf "l8_routing_20260923_v15_$tag"
    Step "L8 $s" (Join-Path $g "$($s)_l8.npz") { python c1_tracked_run_v2.py --authority "R81 lever A" --why "pass 2 lever A: L8 routing $s on L6 v9 p2a" -- c1_l8_route_sheet_v15.py --slug $s --tag $tag --freeze $fz --purpose experiment } $g
}
Write-Output "CHAIN: lever A finished"
