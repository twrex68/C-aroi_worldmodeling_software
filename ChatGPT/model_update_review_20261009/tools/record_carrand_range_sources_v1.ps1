$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
$encoding=[Text.UTF8Encoding]::new($false)
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json}
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;sha256=(Get-FileHash -LiteralPath $f -Algorithm SHA256).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Write-New($p,$v){$f=Join-Path $taskRoot $p;if(Test-Path -LiteralPath $f){throw 'Fresh record required'};[IO.File]::WriteAllText($f,($v|ConvertTo-Json -Depth 100),$encoding)}
$prefix='ChatGPT/world_model/evidence/'
$jobs=@('carrand_range_sources_v1','carrand_range_geometry_verified_v1','carrand_range_bases_v1','carrand_range_bases_verified_v1','carrand_runtime_probe_v2','carrand_range_prefix_verified_1_v2','carrand_range_prefix_verified_2_v2')
$jobs+=1..6|ForEach-Object {'carrand_range_geometry_'+$_+'_v1'}
$jobs+=1..6|ForEach-Object {'carrand_range_prefix_'+$_+'_v'+$(if($_ -eq 5){2}else{1})}
foreach($name in $jobs){$r=Read-Json ($prefix+$name+'.json');if(!$r.passed -or $r.accounting.active_processes -ne 0){throw 'Incomplete job'}}
$checks=0
foreach($name in @('carrand_range_geometry_verified_v1','carrand_range_bases_verified_v1','carrand_range_prefix_verified_1_v2','carrand_range_prefix_verified_2_v2')){
    $r=Read-Json ($prefix+$name+'.json');$checks+=@($r.result.checks.PSObject.Properties).Count
}
if($checks -ne 157){throw 'Unexpected check total'}
$preservation=Read-Json ($prefix+'carrand_data_preservation_v15.json')
if(!$preservation.passed -or $preservation.summary.prior_assets_checked -ne 509 -or $preservation.summary.matching_existing_binding -ne 542){throw 'Preservation incomplete'}
$evidence=[ordered]@{
    registry=(Ref ($prefix+'carrand_range_sources_v1.work/CARRAND_RANGE_SOURCES_v1.json'))
    geometry_verification=(Ref ($prefix+'carrand_range_geometry_verified_v1.work/CARRAND_RANGE_GEOMETRY_VERIFIED_v1.json'))
    bases=(Ref ($prefix+'carrand_range_bases_v1.work/CARRAND_RANGE_BASES_v1.json'))
    base_verification=(Ref ($prefix+'carrand_range_bases_verified_v1.work/CARRAND_RANGE_BASES_VERIFIED_v1.json'))
    prefix_verification_1=(Ref ($prefix+'carrand_range_prefix_verified_1_v2.work/CARRAND_RANGE_PREFIX_VERIFIED_v2.json'))
    prefix_verification_2=(Ref ($prefix+'carrand_range_prefix_verified_2_v2.work/CARRAND_RANGE_PREFIX_VERIFIED_v2.json'))
}
foreach($i in 1..6){
    $evidence['geometry_'+$i]=Ref ($prefix+'carrand_range_geometry_'+$i+'_v1.work/CARRAND_RANGE_GEOMETRY_v1.json')
    $v=if($i -eq 5){2}else{1}
    $evidence['prefix_'+$i]=Ref ($prefix+'carrand_range_prefix_'+$i+'_v'+$v+'.work/CARRAND_RANGE_SOURCE_PREFIX_v1.json')
}
$contract=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v65.json'
$contract.supersedes=Ref 'ChatGPT/world_model/profiles/carrand_system_contract_v65.json'
$contract.status='Complete numeric range source prefixes now cover all 11 LP ranges (2,075,984 cells), with original whole-range geometry, directional erodibility, global texture, protected terms, 21 complete component bases and latitude-tapered ceilings. All 157 independent checks pass. This is C29 before enclosed-hole smoothing and base/datum carry, not final source or terrain. Ordinary margins, remaining expanded source and actual driver/growth/carving remain.'
$contract.lone_contact_source_preparation|Add-Member -NotePropertyName complete_range_source_prefix -NotePropertyValue ([ordered]@{
    evidence=$evidence;receipts=@($jobs|ForEach-Object {Ref ($prefix+$_+'.json')})
    ranges=11;range_cells=2075984;whole_class4_components=21
    geometry_checks=56;base_checks=33;numeric_prefix_checks=68;independent_check_total=157
    every_raw_range_u_positive=$true;whole_component_bases_proven=$true;range_prefix_before_holes_complete=$true
    raw_geometry_uses_global_projection_and_normalization=$true;original_full_range_directional_noise=$true
    global_seed_and_fabric_moments_preserved=$true
    failed_verifier=(Ref ($prefix+'carrand_range_prefix_verified_1_v1.json'))
    startup_incident=(Ref ($prefix+'carrand_range_prefix_native_fault_v1.json'))
    runtime_probe=(Ref ($prefix+'carrand_runtime_probe_v2.json'))
    startup_fault_root_cause_established=$false
    maximum_successful_reported_peak_memory_mib=251.9921875
    ordinary_margin_fields_complete=$false;enclosed_hole_source_smoothing_complete=$false
    range_base_rise_and_current_datum_carry_complete=$false
    expanded_source_fields_complete=$false;actual_prepared_domain_closed=$false;driver_ready=$false;terrain_adopted=$false
    scope='Original C29 source prefix on all owned range cells only. Numerical verifier v1 allocation refusal is retained; v2 separates independent component proof and releases noise coefficients before loading saved fields. Startup native fault is separate and unresolved; a fresh probe passed before explicit continuation. No limits changed, automatic retry, installation or deletion.'
})
$contract.data_retention.previous_audit=$contract.data_retention.audit
$contract.data_retention.audit=Ref ($prefix+'carrand_data_preservation_v15.json')
$contract.next_work[0]='Use complete_range_source_prefix and full_source_group_support. All 11 range prefixes and 21 component bases are verified and retained; raw range uplift is positive everywhere. Finish expanded ordinary margins and original enclosed-hole smoothing/funnel fill, complete lone/hill/fjord/region/island numeric source fields, source-pass donor inheritance, base rise and current water/datum carry. Close the actual prepared growth/fitting groups before running D47. Do not use pre-hole range fields as final source, cropped statistics or new crop outlets. The 38 source-pass start/ceiling dependencies remain for actual driver preparation/growth/fits.'
$contract.next_work[-1]='Before delivery compare retained assets with catalogue v15. All 509 prior assets are unchanged; 542 assets have matching producer/prior bindings. Preserve the runtime incident, allocation refusal, all arrays and source/configuration snapshots. Runtime root cause and independent backup remain unverified. Successful source verification peaked near 252 MiB; do not increase scope per job or widen limits.'
Write-New 'ChatGPT/world_model/profiles/carrand_system_contract_v66.json' $contract
$status='**Current Saral integration:** [Contract v66](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v66.json>) retains complete range source prefixes for 11 ranges / 2,075,984 cells and 21 mountain components. All 157 independent checks pass. Margins, hole smoothing, expanded current source and actual growth/carving remain. All 509 previous assets are unchanged (542 catalogued). No visual decision is pending.'
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md')){
    $p=Join-Path $taskRoot ('ChatGPT/world_model/'+$name);$text=[IO.File]::ReadAllText($p)
    if([regex]::Matches($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*').Count -ne 1){throw 'Status marker mismatch'}
    $text=[regex]::Replace($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',$status)
    $text=[regex]::Replace($text,'(?m)^\*\*Data preservation:\*\*[^\r\n]*',{param($m)$m.Value.Replace('integrity catalogue v14','integrity catalogue v15').Replace('/evidence/carrand_data_preservation_v14.json','/evidence/carrand_data_preservation_v15.json')})
    if($name -eq 'HANDOFF_CARRAND_PILOT.md'){
        $text=[regex]::Replace($text,'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*','**Runtime follow-up:** A second native access violation occurred before a range job created its work folder. Its event record is preserved; root cause remains unknown. Fresh bounded probe v2 passed before an explicitly versioned continuation. Subsequent source and independent checks passed under unchanged limits. Keep early fault logging and stop/preserve evidence on another native fault. See audit SI-125 onward and contract v66.')
    }
    [IO.File]::WriteAllText($p,$text,$encoding)
}
$audit=@'


## SI-126: complete range geometry and component bases

The original C29 range branches are now evaluated across all 11 LP ownership ranges, covering 2,075,984 class-4 cells. Whole-range reductions use the original nine-cell grey closing, whose two operations require eight source cells of support. Full native projection, complete dome/edge normalization and accepted enclosed-hole membership are preserved. Each edge-distance crop has a strict omitted-support distance certificate. All raw range uplift values are positive; there are no owner-zero or under-20-cell ranges in this input. This resolves raw range zeros only, not ordinary-margin or final prepared-domain uncertainty.

Independent geometry verification checks all cells with separately composed maximum/minimum filters, wider crops, KD-tree boundary distances and separately expressed family equations: 56 checks pass exactly. Range ownership differs from connected class-4 stamps: 21 whole components supply starting bases for the 11 ranges. Their global labels, minima and sparse range-cell assignments are retained. A separate monolithic-component verifier passes 33 checks, including every saved base assignment. No range-ID minimum substitutes for a connected stamp's base.

## SI-127: numeric range source prefixes and independent replay

Six serial source partitions retain original directional erodibility over each complete range rectangle, globally normalized seed/fabric noise, family/carving fields, protected terms, component-based starts, the low-land floor and latitude-tapered source ceilings. Original AST arithmetic is retained where practical; global noise moments and all earlier seed/fabric windows are replayed. Prefix arrays are sparse by native index and include every range cell. All six controls describe C29 immediately before ordinary margins and enclosed-hole smoothing. They are not final source fields: hole/funnel smoothing, stamp-base rise and current datum carry remain.

Two independent numeric verifier partitions pass 68 checks (including their two gates on the separate base proof). Every saved field is checked; starts, uplift, ceilings and directional erodibility match exactly. Directional noise coordinates are independently evaluated in row strips with the original full-rectangle normalization. Together with geometry and base verification, 157 reported checks pass. No growth, final terrain carve or hydraulic result is inferred from this source prefix.

## SI-128: retained runtime fault and verifier memory correction

Default file reads worked on resume, but the pinned Python executable was denied by the default sandbox before launch. Scoped approved launches retained the unchanged bounded runner. After range prefix parts 1-4 passed, the parent invocation for part 5 exited with -1073741819 before creating its .work folder; part 6 was not started. Windows events 1000/1001 identify python313.dll 3.13.9150.1013, exception 0xc0000005, offset 0x306ca, report 6f2af059-4c44-45c8-8330-063d65fcefcc. No Python process remained. The event record is preserved as carrand_range_prefix_native_fault_v1.json. The cause is unresolved; the differently located prior fault is not a diagnosed explanation. An incidental event query also returned queued older blue-screen reports, which were not attributed to this run.

One fresh bounded runtime diagnostic v2 passed four import/JIT/profile checks. Explicit continuation uses range prefix producer v2 with earlier faulthandler activation and a new part-5 profile/report. Numerical equations are unchanged. Part 5 v2 and previously unstarted part 6 v1 passed. This is a diagnosed-and-versioned continuation, not an automatic retry or a claimed runtime repair. No interpreter, package, OS/security setting or job limit changed.

Independent prefix verifier 1 v1 then refused a 120 MiB noise-coefficient allocation while component membership and saved fields were still resident. Its normal Python allocation-error receipt is retained; source outputs were unchanged. The fix separates complete-component verification into its own job, then samples noise before loading all saved fields. Both fresh verifier v2 partitions pass under the same 256 MiB cap. The failed job's OS-reported peak includes the refused allocation and is not evidence of a successful run above the cap. The largest successful reported peak is about 251.99 MiB; future jobs must keep or reduce scope, not extrapolate larger memory allowances. A read-only guessed geometry-helper path was absent; the actual helper under modeling/scripts was used and bound in the job snapshots.

## SI-129: preservation and current continuation

Nineteen bounded jobs passed, one verifier allocation refusal is retained, and one pre-run native crash has its separate incident record. Every started bounded job is terminal with zero active processes. All use the unchanged one CPU / 256 MiB / 120 seconds / 8 MiB / one-attempt policy. The successful arrays and immutable source/configuration records remain. No automatic retry, installation, deletion or remote publication occurred.

Catalogue v15 verifies all 509 prior assets unchanged and binds 33 new arrays: 11 range-geometry, 11 component-base and 11 source-prefix containers. It covers 542 assets / 292,347,700 bytes, including 392 NPY/NPZ containers, 84 checkpoint blobs and 66 plates. Both original input hashes match. This is local preservation/integrity evidence, not an independent backup.

Contract v66 preserves all approved geography and earlier source-support findings. Continue ordinary margins, enclosed-hole smoothing and the remaining complete numeric source passes, then actual prepared-domain/growth/fitting closure and the full receiving carve. The larger 51-group fitting support still applies. No new visual decision is pending, solve_ready remains false, and the continuous-work goal remains active.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md'),$audit,$encoding)
$run=@'


## 12 October continuation: complete range source prefixes

Contract v66 / audit SI-125 through SI-129 retains all 11 range prefixes (2,075,984 cells) and 21 whole component bases. Geometry/base/numeric verification passes 157 checks. Nineteen bounded jobs passed; the pre-run native fault and the normal allocation-refused verifier remain recorded. A fresh runtime probe and explicitly versioned continuation passed, as did the memory-corrected verification. No job is live, no visual decision is pending, and catalogue v15 verifies all 509 prior assets unchanged (542 total). Continue source margins/holes and remaining numeric passes under unchanged limits before actual D47 growth and final carving. The range arrays are before hole smoothing/base rise/current datum carry; they are not runnable final source.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/RUN_CONTROL.md'),$run,$encoding)
@{contract='v66';successful_jobs=$jobs.Count;independent_checks=$checks;assets=$preservation.assets.Count}|ConvertTo-Json
