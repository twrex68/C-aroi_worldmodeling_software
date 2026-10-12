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
$jobs=@('carrand_global_holes_v1','carrand_island_recipes_v1','carrand_global_upland_groups_v1','carrand_hole_island_support_verified_v1','carrand_global_upland_groups_verified_v1','carrand_global_pass_donors_v1','carrand_global_growth_support_v4','carrand_global_pass_donors_verified_v1','carrand_full_fit_support_v1','carrand_full_fit_support_verified_v1')
foreach($name in $jobs){$r=Read-Json ($prefix+$name+'.json');if(!$r.passed -or $r.accounting.active_processes -ne 0 -or $r.reason -or $r.exit_code -ne 0){throw "Unexpected job outcome: $name"}}
$preservation=Read-Json ($prefix+'carrand_data_preservation_v14.json')
if(!$preservation.passed -or $preservation.summary.matching_existing_binding -ne 509 -or $preservation.summary.prior_assets_checked -ne 498){throw 'Preservation incomplete'}
$evidence=[ordered]@{}
foreach($row in @(
    @('holes','carrand_global_holes_v1.work/CARRAND_GLOBAL_HOLES_v1.json'),
    @('island_recipes','carrand_island_recipes_v1.work/CARRAND_ISLAND_RECIPES_v1.json'),
    @('hole_island_verification','carrand_hole_island_support_verified_v1.work/CARRAND_HOLE_ISLAND_SUPPORT_VERIFIED_v1.json'),
    @('prepass_groups','carrand_global_upland_groups_v1.work/CARRAND_GLOBAL_PREPASS_UPLAND_GROUPS_v1.json'),
    @('prepass_verification','carrand_global_upland_groups_verified_v1.work/CARRAND_GLOBAL_UPLAND_GROUPS_VERIFIED_v1.json'),
    @('postpass_groups','carrand_global_pass_donors_v1.work/CARRAND_GLOBAL_POSTPASS_UPLAND_GROUPS_v1.json'),
    @('donor_verification','carrand_global_pass_donors_verified_v1.work/CARRAND_GLOBAL_PASS_DONORS_VERIFIED_v1.json'),
    @('initial_support','carrand_global_growth_support_v4.work/CARRAND_GLOBAL_GROWTH_SUPPORT_v4.json'),
    @('fit_support','carrand_full_fit_support_v1.work/CARRAND_FULL_FIT_SUPPORT_v1.json'),
    @('fit_verification','carrand_full_fit_support_verified_v1.work/CARRAND_FULL_FIT_SUPPORT_VERIFIED_v1.json')
)){$evidence[$row[0]]=Ref ($prefix+$row[1])}
$independent=0
foreach($key in @('hole_island_verification','prepass_verification','donor_verification','fit_verification')){
    $record=Read-Json $evidence[$key].path
    if(!$record.passed -or @($record.checks.PSObject.Properties|Where-Object {!$_.Value}).Count){throw 'Independent verification incomplete'}
    $independent+=@($record.checks.PSObject.Properties).Count
}
if($independent -ne 44){throw 'Unexpected independent check total'}
$fit=Read-Json $evidence.fit_support.path
$post=Read-Json $evidence.postpass_groups.path
$holes=Read-Json $evidence.holes.path
$contract=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v64.json'
$contract.supersedes=Ref 'ChatGPT/world_model/profiles/carrand_system_contract_v64.json'
$contract.status='Exact hole masks, original island recipe choices and whole-native upland type/group ownership are verified. All 10,029 source-pass donors are certified. The northern source area touches 28 fitting groups; finite 15 km smoothing connects 51 whole source groups containing 5,069,775 cells. Forty-four independent checks plus whole-native initial-support/topology verification pass. Numeric source fields, actual driver domain and complete growth/fitting remain before the receiving carve.'
$contract.lone_contact_source_preparation|Add-Member -NotePropertyName full_source_group_support -NotePropertyValue ([ordered]@{
    evidence=$evidence;receipts=@($jobs|ForEach-Object {Ref ($prefix+$_.ToString()+'.json')})
    independent_checks=$independent;support_survey_checks=@($fit.checks.PSObject.Properties).Count
    exact_enclosed_hole_components=$holes.accepted_labels.Count;exact_enclosed_hole_cells=$holes.accepted_cells
    eligible_inventory_islands=160;plain_selection_pool=87;plain_kept_islands=36;remaining_contract_islands=124
    prepass_positive_upland_cells=7244973;postpass_positive_upland_cells=$post.postpass_upland_cells
    complete_source_group_count=$post.group_count;source_pass_donor_cells=$post.released_cells
    source_pass_donor_components=$post.released_components
    maximum_donor_distance_native_pixels=$post.maximum_donor_distance_pixels
    minimum_omitted_donor_clearance_native_pixels=$post.minimum_omitted_donor_clearance_pixels
    direct_fitting_groups=$fit.direct_groups;full_direct_group_cells=$fit.full_direct_group_cells
    source_smoothing_radius_pixels=$fit.source_smoothing_radius_pixels
    source_spread_dependency_groups=$fit.transitive_groups;complete_source_group_cells=$fit.complete_group_cells
    complete_source_group_bbox=$fit.complete_group_bbox
    source_15km_spread_identity_dependency_closed=$true
    actual_u_shape_domain_closed=$false;numeric_island_recipes_complete=$false
    actual_prepared_fitting_domain_closed=$false;all_driver_postfit_dependencies_closed=$false
    expanded_source_fields_complete=$false;driver_ready=$false;terrain_adopted=$false
    scope='Whole source identities and exact nearest source-pass donor coordinates are retained. The transitive graph covers the existing finite 15 km Gaussian spread on those source groups; actual prepared-domain exclusions, full growth groups and other driver operators remain separate. Earlier prepared_support_refinement remains an immutable prior checkpoint. No numerical source height, grown surface or hydraulic result is inferred from membership.'
})
$contract.data_retention.previous_audit=$contract.data_retention.audit
$contract.data_retention.audit=Ref ($prefix+'carrand_data_preservation_v14.json')
$contract.next_work[0]='Use full_source_group_support and CARRAND_GLOBAL_GROWTH_SUPPORT_v4. Exact holes, original island recipe choices, whole pre/post-pass group ownership and every source-pass donor are now verified. Build expanded current numeric source fields under the existing serial bounds; determine actual positive u_shape on raw stamps/margins and all prepared growth groups needed by the 51 source groups in the 15 km spread closure (5,069,775 cells, bbox [62,3054,88,7463]). Carry all original donor fields, global source normalization and exact saved cores; do not replace complete groups with cropped statistics or invent crop outlets. Other driver fitting/post-fit dependencies and current source/lake-ID carry remain to complete. Preserve and prove the 38 released-pass start/ceiling dependencies through actual preparation/growth/fits.'
$contract.next_work[-1]='Before delivery compare retained assets with catalogue v14. All 498 prior assets are unchanged; 509 current assets have matching producer/prior bindings. Retain original, failed, partial, superseded and provenance-repaired generations. Independent backup remains unverified.'
Write-New 'ChatGPT/world_model/profiles/carrand_system_contract_v65.json' $contract
$status='**Current Saral integration:** [Contract v65](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v65.json>) verifies exact hole masks, island recipe choices and all 10,029 source-pass donors. The northern source area touches 28 fitting groups; finite smoothing connects 51 whole source groups (5,069,775 cells). Forty-four independent checks plus whole-native support/topology checks pass. Numeric source fields, actual driver-domain closure and growth/carving remain. All 498 previous assets are unchanged (509 catalogued). No visual decision is pending.'
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md')){
    $path=Join-Path $taskRoot ('ChatGPT/world_model/'+$name);$text=[IO.File]::ReadAllText($path)
    if([regex]::Matches($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*').Count -ne 1){throw "Current status marker mismatch: $name"}
    $text=[regex]::Replace($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',$status)
    $text=[regex]::Replace($text,'(?m)^\*\*Data preservation:\*\*[^\r\n]*',{param($m)$m.Value.Replace('integrity catalogue v13','integrity catalogue v14').Replace('/evidence/carrand_data_preservation_v13.json','/evidence/carrand_data_preservation_v14.json')})
    if($name -eq 'HANDOFF_CARRAND_PILOT.md'){$text=[regex]::Replace($text,'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',{param($m)$m.Value.Replace('contract v64 for the exact next work','contract v65 for the exact next work')})}
    [IO.File]::WriteAllText($path,$text,$encoding)
}
$audit=@'


## SI-121: exact holes and original island recipe choices

The preceding turn completed observation of the live source-group job and recorded the remaining-proof clarification in SI-120; classify it as progress. This continuation revalidated the uncommitted products and contract v64, then independently checked and extended them. No repeated blocking condition or author decision is pending. The two unrelated documentation files remain untouched.

The verified global source-hole classifier now retains all provisional labels and the exact accepted mask/remap. All 609 component records match the original; 257 accepted components cover 11,756 cells. Independent 47-row raw-class/protection/lake checks reproduce every candidate bit, component size, bad-neighbour decision and accepted bit. Every accepted hole is also one complete component under a monolithic label check. Initial-support v4 consumes the exact mask. This removes the remaining rectangular assumption, but in this data it changes zero possible-domain cells: the earlier class filter already excluded non-hole land within those small boxes. Raw stamp/margin numeric uplift zeros remain unresolved.

All 160 eligible inventory bodies have their complete two-pixel external shores measured. Of 87 bodies allowed into the original plain-selection pool, the source seeded stratification selects 36 for the gentler legacy recipe; 124 retain contract selection (some lack enough eligible cells to build, as already recorded). An independent per-island original binary-dilation calculation reproduces every shore/lake-ring count. Integer quota apportionment reproduces all seeded choices and retained recipe flags. The hole/island verifier passes 16 checks. These selections determine source recipes, not finished island heights.

## SI-122: complete source group ownership and nearest pass donors

Pre-pass type/group arrays cover all 7,244,973 positive native upland cells, retaining exact source precedence among fjords, lone clusters, legacy islands, bound regions and contract islands. The source region order is LP-1, LP-3, LP-4, LP-5, LP-6, LP-2, LP-7, LP-8; sorting names numerically would silently change group identities and ties. Independent stacked-argmax/priority reconstruction checks every native assignment, all group sizes/bounds and both original C29 source cores outside released passes. Ten checks pass.

All 47 released source-pass components have exact nearest-positive-upland donors retained for 10,029 cells. The farthest donor is 36.2215406 native pixels away; every omitted candidate is at least 92.7784594 pixels farther than the chosen donor under the conservative crop-distance certificate. The source uses index-space Euclidean distance, preserved here. Post-pass maps contain 179 groups and 7,255,002 positive cells. No numeric source value is invented from the group ID.

Twelve independent checks verify all donor distances by a KD-tree, reproduce every original EDT donor/tie with a larger context, check every changed/unchanged native type/group cell, and match the previously saved C29 donor coordinates and assignments in both cores. Exact donor coordinates will carry all required numeric fields during expanded source construction. The known 38 pass-start/ceiling dependencies remain for the actual driver guard and final pass proof.

## SI-123: fitting dependencies extend beyond the initial growth area

The independent complete-mask reconstruction still places all three contact mountains in the same northern upper growth group: 2,535,413 dilated cells and 2,383,913 possible source cells, bbox [124,1710,84,4808], buffered rectangle [100,1734,60,4832]. Whole-native raw source equations reproduce initial-support v4 exactly. This remains an upper domain until actual raw stamp/margin uplift is constructed.

That northern area intersects 28 source fitting groups. Their complete source memberships already cover 3,379,218 cells, so fitting only the locally grown portion would use wrong statistics. The actual D47 15 km scale spread has sigma 7.336... native pixels at step 2.0445827496 km and a finite Gaussian radius of 29 cells. An exact whole-source-group adjacency scan finds that repeated spread can connect the direct groups to 51 groups, covering 5,069,775 cells in bbox [62,3054,88,7463]. Seven graph expansions add the remote groups. The full membership mask, exact neighbour graph, group records and component statistics are saved.

The support survey passes nine equation/topology/retention checks. A separate verifier uses chessboard-distance transforms instead of maximum filtering for every one of the 179 groups, independently recomputes graph components, and checks every saved selected-membership bit; six checks pass. This closes the source-identity dependency graph of that finite spread, not actual prepared driver exclusions, growth groups, other post-fit operations or final terrain. Complete numeric source context is the next task. No crop is treated as an independently draining terrain domain and no broader resource allowance is assumed.

## SI-124: preservation, execution and next work

Ten bounded jobs are terminal and passing, all under the unchanged one CPU / 256 MiB / 120 seconds / 8 MiB / one-attempt policy. There were no numerical failures, native faults, automatic retries or active processes left in this batch. The largest reported job-memory peak was about 197.5 MiB. Forty-four external independent checks pass, in addition to the support survey. The two prior read-only filename lookup errors are recorded in SI-120; no substitute data was used.

Catalogue v14 independently verifies all 498 prior assets unchanged and binds 11 new arrays. It covers 509 assets, 247,853,749 bytes: 359 NPY/NPZ containers, 84 checkpoint blobs and 66 plates. All producer/prior bindings and both original inputs match. This remains local integrity evidence, not an independently verified backup. Contract v65 retains every prior author decision, keeps solve_ready false and has no pending visual decision. Expanded numeric source fields, actual growth/fitting, the complete receiving carve, later terrain survival, hydrology and transfer pilots remain. The goal stays active.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md'),$audit,$encoding)
$run=@'


## 11 October continuation: complete source group and smoothing support

Contract v65 / audit SI-121 through SI-124 binds ten terminal passing bounded jobs. Exact holes, original island recipe choices, pre/post-pass ownership and every nearest source-pass donor are retained and independently checked. Initial upper support is unchanged after replacing hole rectangles with exact membership. Its 28 directly intersecting fitting groups connect through the driver 15 km spread to 51 whole source groups (5,069,775 cells); the exact graph and packed membership are saved. Forty-four independent checks plus the nine-check support survey pass. This is source support, not final prepared-domain or full-driver completion. Continue expanded numeric fields and whole growth/fitting dependencies under unchanged limits. Catalogue v14 preserves all 498 previous assets and binds 509 total. No numerical job is live and no visual decision is pending.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/RUN_CONTROL.md'),$run,$encoding)
@{contract='v65';jobs=$jobs.Count;independent_checks=$independent;assets=$preservation.assets.Count}|ConvertTo-Json
