$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
$encoding=[Text.UTF8Encoding]::new($false)
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json}
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;sha256=(Get-FileHash -LiteralPath $f -Algorithm SHA256).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Write-New($p,$v){$f=Join-Path $taskRoot $p;if(Test-Path -LiteralPath $f){throw 'Fresh record required'};[IO.File]::WriteAllText($f,($v|ConvertTo-Json -Depth 100),$encoding)}
$prefix='ChatGPT/world_model/evidence/'
$jobs=@('carrand_initial_source_domain_v2','carrand_initial_source_domain_verified_v2','carrand_northern_fixed_support_v1','carrand_northern_growth_membership_v1','carrand_northern_growth_membership_verified_v1')
$failed=@('carrand_initial_source_domain_v1','carrand_initial_source_domain_verified_v1')
$controls=[ordered]@{
    initial_source='carrand_initial_source_domain_v2.work/CARRAND_INITIAL_SOURCE_DOMAIN_v2.json'
    initial_verification='carrand_initial_source_domain_verified_v2.work/CARRAND_INITIAL_SOURCE_DOMAIN_VERIFIED_v2.json'
    fixed_support='carrand_northern_fixed_support_v1.work/CARRAND_NORTHERN_FIXED_SUPPORT_v1.json'
    northern_membership='carrand_northern_growth_membership_v1.work/CARRAND_NORTHERN_GROWTH_MEMBERSHIP_v1.json'
    northern_verification='carrand_northern_growth_membership_verified_v1.work/CARRAND_NORTHERN_GROWTH_MEMBERSHIP_VERIFIED_v1.json'
}
$peak=0
foreach($name in $jobs){$r=Read-Json ($prefix+$name+'.json');if(!$r.passed -or $r.accounting.active_processes -ne 0){throw 'Incomplete job'};$peak=[Math]::Max($peak,$r.accounting.reported_peak_job_memory_bytes)}
foreach($name in $failed){$r=Read-Json ($prefix+$name+'.json');if($r.passed -or $r.accounting.active_processes -ne 0){throw 'Failure receipt mismatch'}}
$evidence=[ordered]@{};$checks=0
foreach($key in $controls.Keys){$p=$prefix+$controls[$key];$r=Read-Json $p;if(!$r.passed -or @($r.checks.PSObject.Properties|Where-Object {!$_.Value}).Count){throw 'Control failed'};$evidence[$key]=Ref $p;if($key -match 'verification'){$checks+=@($r.checks.PSObject.Properties).Count}}
if($checks -ne 24){throw 'Unexpected independent check count'}
$preservation=Read-Json ($prefix+'carrand_data_preservation_v17.json')
if(!$preservation.passed -or $preservation.summary.prior_assets_checked -ne 552 -or $preservation.summary.matching_existing_binding -ne 557){throw 'Preservation incomplete'}
$initial=Read-Json $evidence.initial_source.path;$north=Read-Json $evidence.northern_membership.path
$contract=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v67.json'
$contract.supersedes=Ref 'ChatGPT/world_model/profiles/carrand_system_contract_v67.json'
$contract.status='Initial source-domain membership is reconciled over the complete LP grid. The northern growth group for target mountains 100/103/108 is closed after four approved water exclusions: 2,383,909 growth cells. All 24 independent membership/control checks pass. Complete numeric source/pre-growth fields and whole fitting dependencies remain before actual growth and carving. Approved geography and prior arrays are preserved.'
$contract.lone_contact_source_preparation|Add-Member -NotePropertyName initial_source_and_northern_growth_membership -NotePropertyValue ([ordered]@{
    evidence=$evidence;receipts=@($jobs|ForEach-Object {Ref ($prefix+$_+'.json')});retained_failures=@($failed|ForEach-Object {Ref ($prefix+$_+'.json')})
    initial_source_domain_cells=$initial.initial_source_domain_cells;initial_source_groups=$initial.initial_source_groups
    initial_zero_margin_cells=14820;later_positive_upland_overrides=240;excluded_zero_margins=14580
    hole_class_counts=$initial.hole_classes;repaired_failed_class11_hole_omission_cells=8281
    source_membership_basis='Verified range/margin/hole values, finite raw stamp height inputs and bounded positive stamp formulas, exact later upland/pass membership. Full expanded numeric source values and their finiteness still require construction.'
    northern_context_bbox=$north.native_bbox;northern_dilated_bbox=$north.target_dilated_bbox
    northern_initial_source_cells=2383913;northern_growth_cells=$north.target_growth_cells
    northern_dilated_cells=$north.target_dilated_cells;northern_source_context_cells=3017783
    northern_context_after_fixed_exclusions=$north.context_growth_cells
    northern_growth_membership_closed=$true;whole_native_prepared_membership_complete=$false
    fixed_water_controls=$north.fixed_controls;fixed_water_controls_must_enter_source_assembler=$true
    target_lones=$north.target_lones;source_group_stays_connected=$true;held_pass_preparation_cannot_reach_target=$true
    original_driver_group_radius_native_cells=4;source_buffer_native_cells=24
    initial_domain_independent_checks=13;northern_membership_independent_checks=11;independent_check_total=24
    maximum_successful_reported_peak_memory_mib=$peak/1MB;runtime_faults_this_milestone=0
    numeric_source_preparation_complete=$false;source_assembler_applied_fixed_water_exclusions=$false
    driver_ready=$false;terrain_adopted=$false;hydrology_computed=$false
    scope='Membership closure, not execution of full source/pre-growth/fit fields. Four current northern channel water cells were land in the inherited source; their exact approved physical levels/beds are retained and excluded in this membership artifact. The eventual source assembler must serialize the current fixed mask and target water levels so the real driver honors them. The larger 51-group source fitting support still applies.'
})
$contract.data_retention.previous_audit=$contract.data_retention.audit
$contract.data_retention.audit=Ref ($prefix+'carrand_data_preservation_v17.json')
$contract.next_work[0]='Use initial_source_and_northern_growth_membership: the northern target group has 2,383,909 movable cells after four approved current-water exclusions; source membership and current fixed intersections are verified. Complete expanded numeric raw lone/hill, fjord/lone-upland/region/island fields using whole-source labels/statistics, then exact source-pass donor inheritance, family blend, stamp-base rise and current datum carry. Serialize the four retained northern water controls into the source assembler fixed-mask interface. Complete D47 pre-growth numeric fields and the 51-group fitting dependencies before growth; retain exact boundary references and avoid crop-created outlets. The 38 source-pass start/ceiling dependencies remain.'
$contract.next_work[-1]='Before delivery compare all retained assets with catalogue v17. All 552 prior assets are unchanged and five new arrays are bound (557 total), including the failed v1 membership mask. Preserve both normal Python failures and their explicitly corrected successors. No new native fault occurred; earlier native incidents remain undiagnosed. Continue unchanged serial limits and preserve all source/configuration snapshots. Independent backup remains unverified.'
Write-New 'ChatGPT/world_model/profiles/carrand_system_contract_v68.json' $contract
$status='**Current Saral integration:** [Contract v68](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v68.json>) closes northern growth membership after four approved water exclusions: 2,383,909 movable cells, with 24 independent checks passing. Full numeric source/pre-growth fields, whole fitting dependencies and actual growth/carving remain. All 552 previous assets are unchanged (557 catalogued). No visual decision is pending.'
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md')){
    $p=Join-Path $taskRoot ('ChatGPT/world_model/'+$name);$text=[IO.File]::ReadAllText($p)
    if([regex]::Matches($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*').Count -ne 1){throw 'Status marker mismatch'}
    $text=[regex]::Replace($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',$status)
    $text=[regex]::Replace($text,'(?m)^\*\*Data preservation:\*\*[^\r\n]*',{param($m)$m.Value.Replace('integrity catalogue v16','integrity catalogue v17').Replace('/evidence/carrand_data_preservation_v16.json','/evidence/carrand_data_preservation_v17.json')})
    if($name -eq 'HANDOFF_CARRAND_PILOT.md'){$text=[regex]::Replace($text,'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*','**Runtime follow-up:** The two earlier native access violations remain undiagnosed. This membership milestone had no native fault; one predicate assertion and one refused allocation were diagnosed, preserved and corrected in fresh versions. Five jobs pass under unchanged limits. Keep early fault logging and stop/preserve evidence on another native fault. See audit SI-134 through SI-137 and contract v68.')}
    [IO.File]::WriteAllText($p,$text,$encoding)
}
$audit=@'


## SI-134: exact initial source membership and retained predicate failure

The previous goal turn made concrete progress: commit d6f26e9 retained verified complete margins/gaps and catalogue v16. This continuation reconciles the 14,820 measured zero-u ordinary margins with exact later uplands. Of those cells, 240 receive later positive upland assignments and 14,580 remain outside the initial source domain. The complete initial domain contains 10,996,319 cells in 490 groups after the original four-cell grouping dilation. This combines verified numeric range/margin/hole fields, original positive raw lone/hill formulas with finite height inputs, and exact later upland/pass membership. It does not replace construction/finiteness validation of the remaining numeric source fields.

The first builder failed its full-mask reconciliation assertion. Diagnosis: accepted enclosed holes include 8,381 class-11 margin cells as well as 3,375 class-12 plain cells. The draft correctly omitted holes from ordinary-margin data, but then restored only class-12 holes. Source C29 restores uplift in both classes; class 11 is already a driver domain class, whereas only class 12 needs lem_extra. Explicit builder v2 restores the missing class-11 case. Every changed bit is checked against that exact omission: 8,281 cells are repaired; the other 100 class-11 hole cells were already covered by later uplands. The failed v1 mask and receipt are retained, with no source-data mutation.

Independent verification compares every native bit with a separately expressed reconciliation of the prior complete domain and the saved zero-cell ledger. The builder separately compares every bit inside both existing complete contact-source cores. The three target mountains still share the same initial group: 2,383,913 source cells, 2,535,413 dilated cells, bbox [124,1710,84,4808], with the complete 24-cell source buffer [100,1734,60,4832]. Thirteen independent checks pass, including closed target topology reconstructed with the original driver distance threshold.

## SI-135: verifier allocation correction without widening limits

Independent verifier v1 reached the original distance transform over the 1,634 by 4,772 context, then its float64 two-coordinate workspace requested 119 MiB beyond remaining private commitment. The normal allocation-error receipt is retained. The OS-reported peak includes the refused request; it is not evidence of a completed above-limit computation. No native access violation occurred.

Verifier v2 evaluates the same distance threshold in 80-row strips with four cells of complete source support, then labels the whole context in one call. A source beyond the four-cell context cannot satisfy the driver's <=4-pixel distance threshold. This avoids the full coordinate workspace while preserving the group equation. All 13 checks pass at about 106 MiB reported peak. This is an explicit implementation correction with a new profile/report, not an automatic retry. All jobs retain one CPU / 256 MiB / 120 seconds / 8 MiB / one attempt. Read-only path lookups and a PowerShell display-pipeline syntax error were corrected without altering inputs.

## SI-136: four approved northern-water cells excluded from growth

Inspection of D47 confirms that the serialized current-water/inner-bank mask augments protection before domain construction and is reapplied immediately before grouping. A full current-reader scan covered all 3,017,783 initial source cells inside the northern group's complete context, not just the previously built contact cores. It found four current-water intersections, no island intersections, and no native bank controls in that context. The four are at native row 1545, columns 4564 through 4567. They belong to the approved northern channel (feature 5); they were land in the inherited source. Their water levels are 407.2541812461, 407.0420170920, 406.8398799096 and 406.6485040118 m; all four have depth 9.68179210918 m in the retained physical representation. Exact float64 levels, submerged beds and indices are preserved.

Excluding those four cells leaves the target mountains connected with unchanged bbox: 2,383,909 growth cells and 2,535,406 dilated cells. The retained packed arrays include the exact target group, its movable domain and the complete context after exclusions. The earlier whole-native pass proof still excludes every possible held-saddle effect from this target and its grouping/buffer reach. No invented crop outlet is introduced.

A separate verifier reads the four levels/beds directly from the approved northern arrays and original open-water patch, then reconstructs every saved group bit with integer-disk interval dilation and monolithic labeling, independently of the producer's EDT. All 11 checks pass. The result closes target membership only. The eventual source assembler must still serialize these four water targets and the current fixed mask for the real driver; no claim is made that the full source assembler, numeric preparation, growth or carving has run.

## SI-137: preservation and continuation after membership closure

Five bounded jobs passed and two normal Python failures are retained; all seven are terminal with zero active processes. No new native fault, installation, deletion, resource expansion or automatic retry occurred. The independent check total is 24. Approved lakes, grades, banks, courses, Falls and islands are unchanged.

Catalogue v17 verifies all 552 prior assets unchanged and binds five new arrays, including the failed membership mask, the corrected mask and zero-margin ledger, the fixed-intersection table and the current northern group. It covers 557 assets / 321,242,910 bytes: 407 NPY/NPZ containers, 84 checkpoint blobs and 66 plates. Both original input hashes match. This is local integrity/preservation evidence; no independent backup is certified.

Contract v68 retains the larger 51-group source fitting dependencies and all earlier source findings. Continue complete numeric raw lone/hill and expanded fjord/lone-upland/region/island fields, source-pass donors, final source blending/base/datum carry and the four required fixed-water controls. Then complete actual D47 preparation, growth and whole-group fitting, receiving carving and downstream terrain/hydraulic gates. No visual decision is pending, solve_ready remains false, and the goal remains active.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md'),$audit,$encoding)
$run=@'


## 12 October continuation: initial source and northern growth membership

Contract v68 / audit SI-134 through SI-137: complete initial source membership resolves all zero-margin cases (240 overridden; 14,580 excluded). Current approved water removes four additional northern cells. The target group is closed at 2,383,909 movable cells; 24 independent checks pass. Five jobs passed; the diagnosed class-11-hole omission and refused monolithic-EDT allocation are retained with explicit corrected versions. Catalogue v17 verifies 552 prior assets unchanged and five new arrays (557 total). Continue full numeric source/pre-growth construction and 51-group fitting dependencies; serialize the four physical water controls into the actual source assembler before growth. No job is live and no visual decision is pending.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/RUN_CONTROL.md'),$run,$encoding)
@{contract='v68';successful_jobs=$jobs.Count;retained_failures=$failed.Count;independent_checks=$checks;assets=$preservation.assets.Count;peak_mib=$peak/1MB}|ConvertTo-Json
