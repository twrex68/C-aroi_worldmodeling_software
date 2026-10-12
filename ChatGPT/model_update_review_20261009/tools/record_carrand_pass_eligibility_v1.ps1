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
$jobs=@('carrand_global_pass_release_v1','carrand_held_pass_support_v1','carrand_global_pass_support_verified_v1','carrand_global_upland_eligibility_v1','carrand_global_upland_eligibility_verified_v1','carrand_global_growth_support_v3','carrand_global_growth_support_verified_v2','carrand_global_upland_eligibility_v2')
foreach($name in $jobs){$r=Read-Json ($prefix+$name+'.json');if(!$r.passed -or $r.accounting.active_processes -ne 0 -or $r.reason -or $r.exit_code -ne 0){throw "Unexpected job outcome: $name"}}
$preservation=Read-Json ($prefix+'carrand_data_preservation_v13.json')
if(!$preservation.passed -or $preservation.summary.matching_existing_binding -ne 498 -or $preservation.summary.prior_assets_checked -ne 495){throw 'Preservation incomplete'}
$evidence=[ordered]@{}
foreach($row in @(
    @('source_pass_release','carrand_global_pass_release_v1.work/CARRAND_GLOBAL_PASS_RELEASE_v1.json'),
    @('held_driver_passes','carrand_held_pass_support_v1.work/CARRAND_HELD_PASS_SUPPORT_v1.json'),
    @('pass_verification','carrand_global_pass_support_verified_v1.work/CARRAND_GLOBAL_PASS_SUPPORT_VERIFIED_v1.json'),
    @('current_upland_eligibility','carrand_global_upland_eligibility_v2.work/CARRAND_GLOBAL_UPLAND_ELIGIBILITY_v1.json'),
    @('upland_verification','carrand_global_upland_eligibility_verified_v1.work/CARRAND_GLOBAL_UPLAND_ELIGIBILITY_VERIFIED_v1.json'),
    @('transform_bound_replay','carrand_global_upland_eligibility_v2.work/CARRAND_GLOBAL_UPLAND_ELIGIBILITY_REPLAY_v2.json'),
    @('refined_initial_support','carrand_global_growth_support_v3.work/CARRAND_GLOBAL_GROWTH_SUPPORT_v3.json'),
    @('topology_verification','carrand_global_growth_support_verified_v2.work/CARRAND_GLOBAL_GROWTH_SUPPORT_VERIFIED_v1.json')
)){$evidence[$row[0]]=Ref ($prefix+$row[1])}
foreach($key in @('pass_verification','upland_verification','transform_bound_replay','topology_verification')){if(!(Read-Json $evidence[$key].path).passed){throw 'Verification incomplete'}}
$contract=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v63.json'
$contract.supersedes=Ref 'ChatGPT/world_model/profiles/carrand_system_contract_v63.json'
$contract.status='Whole-native source-pass release and positive upland eligibility are resolved. All 51 source-pass components are certified (47 released); the 22 held driver-pass complexes cannot affect the northern contact group. Exact positive upland membership has 7,244,973 cells. Thirty-eight independent checks and a transform-bound byte-exact replay pass. Actual numeric source fields, zero-uplift stamp/margin decisions and complete fitting support remain before growth and carving.'
$contract.lone_contact_source_preparation|Add-Member -NotePropertyName prepared_support_refinement -NotePropertyValue ([ordered]@{
    evidence=$evidence;receipts=@($jobs|ForEach-Object {Ref ($prefix+$_.ToString()+'.json')})
    independent_checks=38;transform_bound_replay_checks=13
    complete_source_pass_components=51;released_source_pass_components=47;unreleased_source_pass_components=4
    source_released_cells=10029;uncertain_source_pass_decisions=0
    held_driver_pass_components=22;held_driver_pass_cells=10430
    minimum_held_effect_clearance_native_pixels=306;held_pass_effect_excluded_for_northern_group=$true
    positive_prepass_upland_membership_proven=$true;positive_prepass_upland_cells=7244973
    eligible_inventory_islands=160;contract_positive_memberships=101
    island_cells_added_to_guaranteed_support=857280;island_false_possible_cells_removed=132376
    full_initial_domain_upper_cells=11010899;initial_domain_upper_cells_removed_since_v2=123994
    initial_upper_groups=490;contact_group_cells=2535413;contact_possible_source_cells=2383913
    contact_group_bbox=@(124,1710,84,4808);buffered_source_rectangle=@(100,1734,60,4832)
    actual_u_shape_domain_closed=$false;numeric_island_recipes_complete=$false;whole_fitting_groups_closed=$false
    expanded_source_fields_complete=$false;driver_ready=$false;terrain_adopted=$false
    scope='Current support evidence supersedes unresolved pass/island-membership notes in the preceding global_driver_support snapshot. Positive membership is distinct from numeric uplift and final group fitting. Held saddle/pocket effects are excluded for this northern group only; other groups still need their actual pass preparation. The first island run omitted a direct transform input binding; the current v2 replay explicitly binds it and every saved NPY member is byte-exact with the independently checked first result.'
})
$contract.data_retention.previous_audit=$contract.data_retention.audit
$contract.data_retention.audit=Ref ($prefix+'carrand_data_preservation_v13.json')
$contract.next_work[0]='Use prepared_support_refinement and CARRAND_GLOBAL_GROWTH_SUPPORT_v3 for expanded current source construction. Source pass release and positive island/upland membership are resolved; held driver saddles and absorbed pockets cannot affect the northern contact group. Close actual positive u_shape on raw stamps/margins and exact enclosed-hole support, determine complete upland fitting groups separately, and build the expanded numeric fields under the existing serial bounds. Preserve exact saved cores and global membership. The upper group is not a final driver tile: do not invent crop outlets. Carry the 38 released-pass source start/ceiling dependencies through real preparation/growth/fits, and migrate downstream lake-ID consumers.'
$contract.next_work[-1]='Before delivery compare retained assets with catalogue v13. All 495 prior-catalogue assets are unchanged (including all 485 present at turn start); 498 current assets have matching producer/prior bindings. Preserve original, failed, partial, superseded and provenance-repaired generations. Independent backup remains unverified.'
Write-New 'ChatGPT/world_model/profiles/carrand_system_contract_v64.json' $contract
$status='**Current Saral integration:** [Contract v64](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v64.json>) resolves whole-native source-pass release and positive island/upland membership. All 51 source passes are classified; the 22 held driver-pass complexes cannot affect the northern contact group. Thirty-eight independent checks and a transform-bound byte-exact replay pass. Expanded numeric source fields, actual uplift support and complete fitting groups remain before growth/carving. All 485 assets present at turn start are unchanged (498 now catalogued). No visual decision is pending.'
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md')){
    $path=Join-Path $taskRoot ('ChatGPT/world_model/'+$name);$text=[IO.File]::ReadAllText($path)
    if([regex]::Matches($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*').Count -ne 1){throw "Current status marker mismatch: $name"}
    $text=[regex]::Replace($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',$status)
    $text=[regex]::Replace($text,'(?m)^\*\*Data preservation:\*\*[^\r\n]*',{param($m)$m.Value.Replace('integrity catalogue v11','integrity catalogue v13').Replace('/evidence/carrand_data_preservation_v11.json','/evidence/carrand_data_preservation_v13.json')})
    if($name -eq 'HANDOFF_CARRAND_PILOT.md'){$text=[regex]::Replace($text,'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',{param($m)$m.Value.Replace('contract v63 for the exact next work','contract v64 for the exact next work')})}
    [IO.File]::WriteAllText($path,$text,$encoding)
}
$audit=@'


## SI-116: complete source-pass decisions and northern driver exclusion

The preceding goal turn answered the author question about transfer readiness but changed no model state: classify it as no progress. This continuation revalidated contract v63 and the clean tracked worktree, then took the next available source-support action. No blocking condition recurred. The two unrelated untracked documentation files remain untouched.

The C29 source releases whole class-7 pass components if any part lies within six pixels of a raised upland. Guaranteed fjord/lone/region membership forms a lower bound; allowing every eligible-class nonmain island cell forms an upper bound. All 51 whole-native class-7 components have the same decision under both: 47 released (10,029 cells), four unreleased, zero ambiguous. Raw provisional labels, remaps, classifications and both packed bounds are retained. No pass is decided from a clipped fragment.

Applying D47's held candidate equation after that release yields 22 complexes, 10,430 cells. The entire possible edit extent of every complex, including its 36-pixel padding for absorbed pockets and approach/rim/spur effects, lies outside the northern contact envelope. The closest padded bounding box is at least 306 native Chebyshev pixels away. It therefore cannot affect the target or connect through its four-pixel grouping dilation/24-pixel buffer. This excludes held-pass preparation for this northern group; it does not prove final saddle elevations elsewhere or the 38 source start/ceiling dependencies already recorded.

Fifteen independent checks pass: the unmodified C29 component-selection equations reproduce every bound decision in complete local component windows; every native held-candidate bit and component count match; both saved current C29 cores match source release and lie inside the upland bounds; complete inventory/legacy main-body identities agree; all possible held-pass effects are outside the grouping/buffer reach.

## SI-117: positive island membership resolved without substituting heights

Whole legacy land components (where class-3 channels connect land) are now retained with provisional labels and their final remap. Every original component geometry matches the earlier complete source context. Inventory bodies match directly, and every inventory body belongs to one legacy component. The exact source island thresholds, fjord/region precedence, authored special-geology exclusions and three-cell gate determine positive upland membership. The kept-plain recipe changes height/texture, but its eligible cases have the same positive mask; the possible exception where a gazetteer exclusion intervenes is explicitly checked and absent.

Of 160 eligible inventory bodies, 101 supply contract positive memberships. Nine small legacy components add support; two eligible-size legacy bodies remain excluded by the authored special-geology matcher. The complete pre-pass positive upland mask contains 7,244,973 cells: 857,280 island cells added to the guaranteed lower bound, 132,376 cells removed from the possible upper bound. This is a membership product, not execution of numeric island heights, selected texture draws or final upland fitting groups.

Eleven independent checks replay the original C29 island cell predicates over every native row with a different strip length, recompute component-wide eligibility counts and thresholds, verify every legacy land bit, and compare both actual saved C29 cores exactly. The later refinement removes 123,994 cells from the initial growth upper bound globally, leaving 11,010,899 possible source cells and 490 dilated groups. The northern target remains 2,535,413 dilated cells / 2,383,913 possible source cells, bbox [124,1710,84,4808], buffered rectangle [100,1734,60,4832]. Twelve independent monolithic topology/retention checks reproduce that result. Keeping the same target extent is evidence that the eligibility refinement does not truncate its required support.

Remaining domain uncertainty is numeric positive uplift on raw stamps/margins and rectangular enclosed-hole overcoverage. Complete fitting groups and expanded current source fields remain next. There was no growth, terrain carving, terrain adoption or hydraulic solve in this milestone.

## SI-118: provenance gap found and corrected by a retained replay

Before recording the milestone, inspection found that the island worker's geometry adapter loads LP candidate_transform.json dynamically. V1 bound the helper source but omitted that JSON as a direct input. Its numerical/predicate checks passed, but its direct dependency record was incomplete. V2 explicitly binds the historic transform hash c1a587a3...ecf7d before and after use and runs the same equations once. Every uncompressed NPY member across all three outputs and every classification record matches v1 exactly; 13 replay checks pass. V1 and the corrected v2 remain retained. Existing downstream support uses byte-identical membership; no terrain result was changed to hide the omission.

Two read-only inspection errors are also retained in this audit: a guessed profile name carrand_contact_source_prefix_v1.json did not exist, and PowerShell's ordinary JSON conversion rejected case-distinct keys in the authored gazetteer. Reading that same file with -AsHashtable resolved the latter. Neither error mutated inputs or launched a numerical job. The default sandbox process-launch failure persisted; scoped approved commands worked, with no automatic-approval rejection.

## SI-119: execution, preservation and continuation

Eight numerical jobs completed serially under the unchanged one CPU / 256 MiB / 120 seconds / 8 MiB / one-attempt policy, with zero active processes and no numerical failures or native faults. The initial island job took about 10.9 seconds and sampled 146.8 MiB private commitment. The corrected replay took about 11.6 seconds. No resource limit or pinned runtime changed.

Catalogue v12 preserved all 485 starting assets and added ten support arrays. After the provenance repair, v13 preserved all 495 v12 assets and added three replay arrays: 498 assets, 245,099,743 bytes, comprising 348 NPY/NPZ containers, 84 checkpoint blobs and 66 plates. All producer/prior bindings and both original inputs match. These are integrity checks, not an independent backup. Contract v64 binds current evidence, preserves author decisions and keeps solve_ready false with no pending visual decision. The goal remains active; proceed to numeric source/domain and whole fitting support, then growth and the complete receiving carve.
'@
$path=Join-Path $taskRoot 'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md'
if([IO.File]::ReadAllText($path).Contains('## SI-116:')){throw 'Audit continuation already exists'}
[IO.File]::AppendAllText($path,$audit.Replace("`r`n","`n").Replace("`n","`r`n")+"`r`n",$encoding)
$run=@'


## 11 October continuation: full-native pass and island membership

Current contract v64 / audit SI-116 through SI-119 records eight serial bounded jobs. Source-pass decisions and positive island/upland membership are resolved. Held driver-pass effects are excluded from the northern contact group, including absorbed pockets. The refined upper mask remains a support envelope, not a final driver tile. Continue numeric source fields, raw stamp/margin positivity, exact hole support and complete fitting groups. The island v1 provenance gap was repaired by a transform-bound v2 replay, with every NPY member unchanged; both runs remain retained. Preservation catalogue v13 binds 498 assets and supersedes v12/v11 for future delivery checks. All prior arrays remain unchanged. No visual decision is pending and no growth job is live.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/RUN_CONTROL.md'),$run.Replace("`r`n","`n").Replace("`n","`r`n")+"`r`n",$encoding)
@{passed=$true;contract='v64';jobs=$jobs.Count;independent_checks=38;replay_checks=13;assets=498}|ConvertTo-Json
