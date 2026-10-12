$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
$encoding=[Text.UTF8Encoding]::new($false)
function Read-Json([string]$Relative) {[IO.File]::ReadAllText((Join-Path $taskRoot $Relative),[Text.Encoding]::UTF8)|ConvertFrom-Json}
function Ref([string]$Relative) {$p=Join-Path $taskRoot $Relative;[ordered]@{path=$Relative;sha256=(Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $p).Length}}
function Write-New([string]$Relative,$Value) {
    $stream=[IO.File]::Open((Join-Path $taskRoot $Relative),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
    $writer=[IO.StreamWriter]::new($stream,$encoding)
    try{$writer.Write(($Value|ConvertTo-Json -Depth 100));$writer.Write("`n")}finally{$writer.Dispose()}
}
$prefix='ChatGPT/world_model/evidence/'
$jobs=@('carrand_global_growth_support_v1','carrand_global_lone_membership_v1','carrand_region_lp6_v1','carrand_region_lp2_v1','carrand_region_lp4_v1','carrand_global_land_membership_v1','carrand_global_growth_support_v2','carrand_global_growth_support_verified_v1')
foreach($name in $jobs){$r=Read-Json ($prefix+$name+'.json');if(!$r.passed -or $r.accounting.active_processes -ne 0 -or $r.reason -or $r.exit_code -ne 0){throw "Unexpected job outcome: $name"}}
$preservation=Read-Json ($prefix+'carrand_data_preservation_v11.json')
if(!$preservation.passed -or $preservation.summary.matching_existing_binding -ne 485 -or $preservation.summary.prior_assets_checked -ne 476){throw 'Preservation incomplete'}
$verification=Read-Json ($prefix+'carrand_global_growth_support_verified_v1.work/CARRAND_GLOBAL_GROWTH_SUPPORT_VERIFIED_v1.json')
if(!$verification.passed -or @($verification.checks.PSObject.Properties).Count -ne 12){throw 'Global support verification incomplete'}
$contract=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v62.json'
$contract.supersedes=Ref 'ChatGPT/world_model/profiles/carrand_system_contract_v62.json'
$contract.status='Exact whole-native lone and island memberships and all eight complete LP regional memberships are retained. A refined conservative initial growth envelope puts all three contact mountains in one northern group: 2,383,913 possible source cells, 2,535,413 cells after grouping dilation. Twelve independent topology/retention checks pass. Actual prepared driver and whole fitting groups, expanded source fields, growth and receiving carving remain.'
$evidence=[ordered]@{}
foreach($row in @(
    @('coarse_upper_bound','carrand_global_growth_support_v1.work/CARRAND_GLOBAL_GROWTH_SUPPORT_v1.json'),
    @('global_lone_membership','carrand_global_lone_membership_v1.work/CARRAND_GLOBAL_LONE_MEMBERSHIP_v1.json'),
    @('global_land_membership','carrand_global_land_membership_v1.work/CARRAND_GLOBAL_LAND_MEMBERSHIP_v1.json'),
    @('complete_region_lp2','carrand_region_lp2_v1.work/CARRAND_REGION_LP-2_v2.json'),
    @('complete_region_lp4','carrand_region_lp4_v1.work/CARRAND_REGION_LP-4_v2.json'),
    @('complete_region_lp6','carrand_region_lp6_v1.work/CARRAND_REGION_LP-6_v2.json'),
    @('refined_initial_support','carrand_global_growth_support_v2.work/CARRAND_GLOBAL_GROWTH_SUPPORT_v2.json'),
    @('verification','carrand_global_growth_support_verified_v1.work/CARRAND_GLOBAL_GROWTH_SUPPORT_VERIFIED_v1.json')
)){$evidence[$row[0]]=Ref ($prefix+$row[1])}
$contract.lone_contact_source_preparation|Add-Member -NotePropertyName global_driver_support -NotePropertyValue ([ordered]@{
    evidence=$evidence;receipts=@($jobs|ForEach-Object {Ref ($prefix+$_.ToString()+'.json')})
    verification_checks=12;whole_native_shape=@(7572,8192)
    exact_global_lone_membership_cells=1923671;accepted_lone_clusters=66
    native_inventory_land_components=265;mainland_component=8;mainland_cells=24755053;nonmain_land_cells=1770404
    all_eight_rough_regions_have_complete_membership=$true
    global_possible_source_cells=11134893;refinement_removed_possible_cells=3769954
    contact_mountains_share_refined_initial_upper_group=$true;target_components=@(100,103,108)
    initial_possible_source_cells=2383913;initial_dilated_group_cells=2535413
    initial_dilated_group_bbox=@(124,1710,84,4808)
    initial_source_rectangle_with_24_cell_buffer=@(100,1734,60,4832);initial_source_rectangle_cells=7797448
    original_rectangular_upper_group_cells=8652651;original_rectangular_upper_group_bbox=@(124,5158,84,4825)
    exact_prepared_driver_group=$false;driver_absorbed_pass_pockets_covered=$false;whole_fit_groups_proven=$false
    expanded_source_fields_complete=$false;driver_ready=$false;terrain_adopted=$false
    scope='Whole-native support preparation and conservative initial topology only. Exact memberships replace broad bounding rectangles without changing author geography. Remaining zero-uplift margin, island eligibility, enclosed-hole and pass differences must be resolved before a true prepared driver plan. Fitting groups can cross growth groups. Retained raw labels, remaps and packed masks are scientific support arrays, not terrain heights.'
})
$contract.data_retention.previous_audit=$contract.data_retention.audit
$contract.data_retention.audit=Ref ($prefix+'carrand_data_preservation_v11.json')
$contract.next_work[0]='Use CARRAND_GLOBAL_GROWTH_SUPPORT_v2 and its independent verification to close the actual prepared driver domain, including zero-uplift margins, island eligibility and absorbed pass pockets. All three contact mountains lie in the same conservative northern group (2,383,913 possible source cells; buffered rectangle [100,1734,60,4832]). Determine complete upland fitting support separately, then build expanded current source fields through the existing serial bounds. Preserve exact saved cores and global memberships; do not run the crop as an independent draining terrain tile or treat the envelope as final driver topology. Carry the 38 released-pass source start/ceiling dependencies through real preparation/growth/fits, and migrate downstream lake-ID consumers.'
$contract.next_work[-1]='Before delivery compare retained assets with catalogue v11. All 476 prior assets are unchanged; 485 current assets have matching producer/prior bindings. Preserve every original, failed, partial and superseded generation. Independent backup remains unverified.'
Write-New 'ChatGPT/world_model/profiles/carrand_system_contract_v63.json' $contract
$status='**Current Saral integration:** [Contract v63](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v63.json>) binds exact whole-native lone/island memberships and all eight complete regional memberships. Refinement reduces the conservative initial group around the contact mountains from 8.65 million to 2.54 million dilated cells; 12 independent topology/retention checks pass. Actual prepared driver/fitting groups and expanded source fields remain before growth and carving. The prior current lake/datum carry stays verified. All 476 prior assets are unchanged (485 now catalogued). No visual decision is pending.'
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md')){
    $path=Join-Path $taskRoot ('ChatGPT/world_model/'+$name);$text=[IO.File]::ReadAllText($path)
    if([regex]::Matches($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*').Count -ne 1){throw "Current status marker mismatch: $name"}
    $text=[regex]::Replace($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',$status)
    $text=[regex]::Replace($text,'(?m)^\*\*Data preservation:\*\*[^\r\n]*',{param($m)$m.Value.Replace('integrity catalogue v10','integrity catalogue v11').Replace('/evidence/carrand_data_preservation_v10.json','/evidence/carrand_data_preservation_v11.json')})
    if($name -eq 'HANDOFF_CARRAND_PILOT.md'){$text=[regex]::Replace($text,'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',{param($m)$m.Value.Replace('contract v62 for the exact next work','contract v63 for the exact next work')})}
    [IO.File]::WriteAllText($path,$text,$encoding)
}
$audit=@'


## SI-112: full-native source support instead of artificial crop outlets

The previous goal turn was progress: f0b255f recorded current separate water identities and source datum carry, 75 independent checks and the initial driver-edge diagnosis. This continuation revalidated that commit and contract v62; unrelated untracked files remain untouched. The task is active with no repeated blocking condition or pending author decision.

A streamed conservative screen covers the entire 7,572-by-8,192 native LP grid. It includes original stamp/margin classes, the authored fjord district, accepted lone-cluster and regional bounds, nonmain island bounds, accepted hole bounds and every possible nonwater pass class. It covers all actual domain cells in the saved current source cores. Rectangular supersets initially put all three contact mountains in one 8,652,651-cell dilated group, bbox [124,5158,84,4825]. This is an upper bound, never a terrain run or proof that the southern connection is real. Its packed native mask is retained.

## SI-113: exact global memberships and the remaining complete regions

The existing verified lone-membership strip kernel now exposes its provisional labels through a retention-only hook. Both whole-native provisional labels and the final accepted mask/remap are saved. All historical component statistics match: 152 candidates, 66 accepted clusters, 1,923,671 accepted support cells. Both earlier contact-domain masks match exactly. No crop renormalization or changed noise key is used.

The whole inventory-land scan also retains provisional labels and the exact nonmain mask/remap. All 265 components match their original geometry. Mainland component 8 has 24,755,053 cells; all other bodies total 1,770,404. Both contact-domain ownership masks match. This identifies actual island land, rather than treating every land cell in an island's rectangular extent as that island. It does not assume every island is eligible for a plateau.

LP-2, LP-4 and LP-6 are evaluated through the existing bounded complete-region producer, preserving original full extent, province identities, geodesic support and noise keys. All eight LP regions now have complete saved memberships. These three runs pass their finite/range/water/unreachable-support checks; the earlier original-source LP-3 and full synthetic oracle remain the adapter evidence. No new independent original-equation replay on these three regions is claimed. One read-only lookup used the guessed name carrand_regions_verified_v1.json for a profile; that path is absent. The existing verifier identifies carrand_regions_verification_v1.json. No substitute file was used or changed.

## SI-114: refined support and independent whole-group check

Replacing the rectangles with exact accepted lone membership, all eight actual regional memberships and exact nonmain land removes 3,769,954 false possible-source cells from the full-native screen. Every refined bit is a subset of the original envelope, and every actual current source-domain cell remains covered in both cores. The three target mountains remain together in conservative initial group 4, now 2,535,413 cells after the actual four-pixel grouping dilation, containing 2,383,913 possible source cells. Its bbox is [124,1710,84,4808]; a 24-cell surrounding rectangle is [100,1734,60,4832], 7,797,448 cells. The apparent link into the southern interior was a bounding-rectangle artifact and is absent from the refined envelope; no actual terrain was edited to remove it.

Twelve independent checks pass. A monolithic read of the complete saved northern mask reconstructs the disk dilation by integer horizontal intervals rather than the producer's binary-dilation call, reproducing the target component bounds and count exactly. All three seeds share that component and it is closed inside the known mask. Independent 47-row reads reproduce every global lone/island membership bit from its retained component remap, and reproduce the whole-native refinement subset and cell totals.

The remaining envelope is intentionally conservative: zero-uplift margins, island recipe eligibility, enclosed-hole rectangles and pass classes may still enlarge it. Actual driver absorbed pass pockets and final pass preparation are not covered by this source screen. Whole upland fitting groups must be determined separately because they can cross growth groups. Neither the initial group nor its buffered rectangle is driver-ready. Continue exact domain/fitting closure and expanded source construction under the serial policy, carrying current water IDs/datums and all original source dependencies. No artificial border outlet or borrowed terrain height is introduced.

## SI-115: preservation and execution record

Eight numerical jobs ran serially and passed with zero active processes under the unchanged one-CPU / 256 MiB / 120 s / 8 MiB / one-attempt policy. The global lone scan completed in about 32.4 seconds with sampled private commitment about 208.7 MiB; no numerical refusal or native fault occurred. The global screen and refinement each completed in about ten seconds. Source/config snapshots and all intermediate label arrays remain.

The first documentation-writer invocation was refused by the PowerShell parser: a typographic apostrophe closed a single-quoted status string. Parsing failed before any statement ran, so no contract or maintained document was partly written. Rephrasing the status removed that quote; the corrected writer then ran. This was a documentation-script syntax error, not a numerical job failure or data mutation.

Catalogue v11 verifies all 476 prior assets unchanged and binds nine new arrays: two global support envelopes, the provisional/final lone pair, the provisional/final land pair and three region products. It now covers 485 assets (335 NPY/NPZ containers, 84 checkpoint blobs, 66 plates), totaling 242,374,856 bytes. All producer/prior bindings and both original inputs match. Independent backup and a new whole-catalogue header audit are not claimed. Contract v63 preserves earlier author decisions, solve_ready remains false, and no visual decision is pending. The persistent goal remains active.
'@
$path=Join-Path $taskRoot 'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md'
if([IO.File]::ReadAllText($path).Contains('## SI-112:')){throw 'Audit continuation already exists'}
[IO.File]::AppendAllText($path,$audit.Replace("`r`n","`n").Replace("`n","`r`n")+"`r`n",$encoding)
$run=@'


## Whole-native driver-support preparation

Contract v63 retains exact whole-native lone and nonmain-land masks/remaps and complete membership for all eight LP rough regions. Refinement removes 3,769,954 cells introduced by coarse support bounds; the three contact mountains remain in a conservative northern initial group of 2,535,413 dilated cells (2,383,913 possible source cells). Twelve independent monolithic topology and whole-native packing checks pass. Actual pass preparation, exact source eligibility, full fit-group support, expanded source fields and growth remain; the 7,797,448-cell buffered rectangle is not a driver-ready tile. Eight serial jobs pass without a policy change or native fault. Catalogue v11 binds 485 retained assets, all 476 prior assets unchanged.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/RUN_CONTROL.md'),$run.Replace("`r`n","`n").Replace("`n","`r`n")+"`r`n",$encoding)
@{contract='v63';assets=485;passed_jobs=8;independent_checks=12;driver_ready=$false}|ConvertTo-Json
