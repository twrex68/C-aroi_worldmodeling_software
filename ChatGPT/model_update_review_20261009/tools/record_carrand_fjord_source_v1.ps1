$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
$encoding=[Text.UTF8Encoding]::new($false)
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json}
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;sha256=(Get-FileHash -LiteralPath $f -Algorithm SHA256).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Write-New($p,$v){$f=Join-Path $taskRoot $p;if(Test-Path -LiteralPath $f){throw 'Fresh record required'};[IO.File]::WriteAllText($f,($v|ConvertTo-Json -Depth 100),$encoding)}
$prefix='ChatGPT/world_model/evidence/'
$jobs=@('carrand_fjord_source_support_v1','carrand_fjord_source_support_verified_v1','carrand_runtime_probe_v3','carrand_fjord_lone_targets_v1','carrand_fjord_lone_targets_verified_v1')
$controls=[ordered]@{
    support='carrand_fjord_source_support_v1.work/CARRAND_FJORD_SOURCE_SUPPORT_v1.json'
    support_verification='carrand_fjord_source_support_verified_v1.work/CARRAND_FJORD_SOURCE_SUPPORT_VERIFIED_v1.json'
    lone_targets='carrand_fjord_lone_targets_v1.work/CARRAND_FJORD_LONE_TARGETS_v1.json'
    lone_targets_verification='carrand_fjord_lone_targets_verified_v1.work/CARRAND_FJORD_LONE_TARGETS_VERIFIED_v1.json'
}
$errors=[ordered]@{};$ties=0;$maxDistance=0;$cells=0
foreach($i in 1..12){
    $v=if($i -le 9){1}else{2};$qv=if($i -le 8){1}else{2}
    $b='carrand_fjord_numeric_'+$i+'_v'+$v;$q='carrand_fjord_numeric_verified_'+$i+'_v'+$qv
    $jobs+=@($b,$q)
    $controls['part_'+$i]=$b+'.work/CARRAND_FJORD_NUMERIC_v1.json'
    $controls['part_'+$i+'_verification']=$q+'.work/CARRAND_FJORD_NUMERIC_VERIFIED_v1.json'
    $build=Read-Json ($prefix+$controls['part_'+$i]);$check=Read-Json ($prefix+$controls['part_'+$i+'_verification'])
    $cells+=$build.cells;$ties+=$build.water_context.ambiguous_water_points;$maxDistance=[Math]::Max($maxDistance,$build.water_context.maximum_native_distance_pixels)
    foreach($p in $check.maximum_absolute_errors.PSObject.Properties){$errors[$p.Name]=[Math]::Max($errors[$p.Name],$p.Value)}
}
$peak=0
foreach($name in $jobs){$r=Read-Json ($prefix+$name+'.json');if(!$r.passed -or $r.accounting.active_processes -ne 0){throw 'Incomplete job'};$peak=[Math]::Max($peak,$r.accounting.reported_peak_job_memory_bytes)}
$evidence=[ordered]@{};$checks=0
foreach($key in $controls.Keys){$p=$prefix+$controls[$key];$r=Read-Json $p;if(!$r.passed -or @($r.checks.PSObject.Properties|Where-Object {!$_.Value}).Count){throw 'Control failed'};$evidence[$key]=Ref $p;if($key -match 'verification'){$checks+=@($r.checks.PSObject.Properties).Count}}
if($checks -ne 124 -or $cells -ne 4167292 -or $jobs.Count -ne 29){throw 'Unexpected totals'}
foreach($value in $errors.Values){if($value -ne 0){throw 'Numeric mismatch'}}
$preservation=Read-Json ($prefix+'carrand_data_preservation_v19.json')
if(!$preservation.passed -or $preservation.summary.prior_assets_checked -ne 566 -or $preservation.summary.matching_existing_binding -ne 584){throw 'Preservation incomplete'}
$lone=Read-Json $evidence.lone_targets.path;$support=Read-Json $evidence.support.path
$probe=Read-Json ($prefix+'carrand_runtime_probe_v3.json')
if(!$probe.passed -or @($probe.result.checks.PSObject.Properties).Count -ne 6){throw 'Runtime probe incomplete'}
Write-New ($prefix+'carrand_fjord_lone_verifier_invocation_v1.json') ([ordered]@{
    schema='carrand-invocation-correction-v1';written_utc=[DateTime]::UtcNow.ToString('o')
    command="python.exe -X faulthandler -B ChatGPT/model_update_review_20261009/tools/verify_carrand_fjord_lone_targets_v1.py"
    observed_error='argparse: the following arguments are required: --report';reported_tool_exit_code=1
    worker_started=$false;work_created=$false;numerical_payload_created=$false;native_fault=$false
    correction='Supplied the required fresh --report path to the unchanged verifier. Its first bounded worker passed with zero active processes.'
    completed_receipt=Ref ($prefix+'carrand_fjord_lone_targets_verified_v1.json')
})
$contract=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v69.json'
$contract.supersedes=Ref 'ChatGPT/world_model/profiles/carrand_system_contract_v69.json'
$contract.status='Complete initial fjord fields cover all 4,167,292 eligible source cells. All 252 whole-mountain summit targets are retained; none needs raising under the fjord rule. All 124 independent terrain checks pass. A third native startup incident is preserved; an explicit bounded diagnostic and versioned launcher continuation passed. Remaining upland/source assembly, driver preparation, whole-group fitting, growth/carving and hydrology are unfinished; approved geography is unchanged.'
$contract.lone_contact_source_preparation|Add-Member -NotePropertyName complete_fjord_source_fields -NotePropertyValue ([ordered]@{
    evidence=$evidence;receipts=@($jobs|ForEach-Object {Ref ($prefix+$_+'.json')})
    whole_region_cells=$support.counts.region;initial_eligible_cells=$cells;eligible_classes=$support.eligible_classes
    complete_support_masks=$true;complete_initial_fjord_numeric_fields=$true;complete_lone_summit_rule=$true
    whole_lone_components=252;region_contact_lone_components=$lone.contact_components.Count;region_contact_lone_cells=$lone.region_contact_cells
    raised_lone_components=$lone.raised_over_one_metre_components;changed_lone_components=$lone.changed_components;maximum_lone_peak_increment_m=$lone.maximum_peak_increment_m
    support_checks=8;field_checks=108;lone_target_checks=8;independent_check_total=$checks;runtime_probe_checks=6
    field_maximum_absolute_errors=$errors;original_EDT_water_ties_resolved=$ties;maximum_native_water_distance_pixels=$maxDistance
    constants=$build.constants;aliases=$build.aliases
    normalization_standing='Original whole-region axis, native global noise coefficients and normalization, complete 15 km density maximum and physical 150 km district taper. Fjord unit noise clips at 2.5, unlike raw stamp fabric at 2.0. All values independently checked; every measured field difference is zero.'
    maximum_successful_reported_peak_memory_mib=$peak/1MB
    runtime_incident=Ref ($prefix+'carrand_fjord_native_fault_v1.json');runtime_probe=Ref ($prefix+'carrand_runtime_probe_v3.json')
    runtime_faults_this_milestone=1;native_faults_total_unresolved=3
    retained_unstarted_profiles=@('carrand_fjord_numeric_verified_9_v1','carrand_fjord_numeric_10_v1','carrand_fjord_numeric_11_v1','carrand_fjord_numeric_12_v1')|ForEach-Object {Ref ('ChatGPT/world_model/profiles/'+$_+'.json')}
    startup_mitigation='After stopping and preserving the parent python313.dll 0xc0000005 at AST discovery, a new bounded diagnostic passed six checks. A new v2 launcher uses hash-validated dependency lists frozen from passing jobs and invokes unchanged numerical workers. The original failed-launch profile remains. Python and job limits are unchanged; root cause and host stability remain unproved.'
    dependency_manifests=@('build','verify')|ForEach-Object {Ref ('ChatGPT/world_model/profiles/carrand_fjord_'+$_+'_dependencies_v1.json')}
    invocation_correction=Ref ($prefix+'carrand_fjord_lone_verifier_invocation_v1.json')
    remaining_upland_numeric_fields_complete=$false;full_source_assembler_complete=$false;driver_ready=$false;terrain_adopted=$false;hydrology_computed=$false
    scope='Initial fjord source stage and whole-lone summit rule only. Later source overrides retain their original ordering. Expanded lone-upland/region/island fields, passes, blending, stamp-base rise, current datum/fixed-water carry, D47 numeric preparation and 51-group fitting/growth remain.'
})
$contract.data_retention.previous_audit=$contract.data_retention.audit
$contract.data_retention.audit=Ref ($prefix+'carrand_data_preservation_v19.json')
$contract.next_work[0]='Use complete_fjord_source_fields with complete raw range, lone/hill and margin/gap fields. Build expanded lone-upland, regional and island numerical fields in original source order, preserving full-component statistics and global normalization. Then apply source-pass donor inheritance, final family blend, stamp-base rise and current datum carry, including serialization of the four approved northern water controls. Complete D47 numerical preparation and all 51 fitting groups before growth, avoiding crop-created outlets. Reconcile surviving raw/pass ceiling cases through the actual max(ceiling,z_start+1) guard.'
$contract.next_work[-1]='Before delivery compare retained assets with catalogue v19: all 566 previous assets unchanged, 18 new arrays, 584 assets total. Preserve the third native parent-startup fault, exact original profile, bounded diagnostic and explicit v2 continuation. Use pinned source manifests to avoid repeated unbounded startup AST discovery. Three native incidents remain undiagnosed; stop/preserve on any further fault. Runtime, source equations and serial limits are unchanged. Independent backup remains unverified.'
Write-New 'ChatGPT/world_model/profiles/carrand_system_contract_v70.json' $contract
$status='**Current Saral integration:** [Contract v70](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v70.json>) completes initial fjord source fields for all 4,167,292 eligible cells and the whole-mountain summit rule for all 252 components; 124 independent checks pass. Remaining upland/source assembly, numerical driver preparation, whole-group fitting and actual growth/carving remain. All 566 previous assets are unchanged (584 catalogued). No visual decision is pending.'
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md')){
    $p=Join-Path $taskRoot ('ChatGPT/world_model/'+$name);$text=[IO.File]::ReadAllText($p)
    if([regex]::Matches($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*').Count -ne 1){throw 'Status marker mismatch'}
    $text=[regex]::Replace($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',$status)
    $text=[regex]::Replace($text,'(?m)^\*\*Data preservation:\*\*[^\r\n]*',{param($m)$m.Value.Replace('integrity catalogue v18','integrity catalogue v19').Replace('/evidence/carrand_data_preservation_v18.json','/evidence/carrand_data_preservation_v19.json')})
    if($name -eq 'HANDOFF_CARRAND_PILOT.md'){$text=[regex]::Replace($text,'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*','**Runtime follow-up:** Three native access violations remain undiagnosed. The newest occurred in parent AST dependency discovery before a worker started. Its exact events/profile are preserved. A six-check bounded diagnostic and an explicit v2 launcher using frozen, hash-verified dependency lists passed; all 29 bounded jobs in this milestone are terminal and passing. Keep early fault logging and stop/preserve on another native fault. Audit SI-143 through SI-147 and contract v70 record the incident, continuation and full source evidence.')}
    [IO.File]::WriteAllText($p,$text,$encoding)
}
$audit=@'


## SI-143: complete fjord source support

The whole 7,572 by 8,192 source grid is scanned into exact packed water, outside-district land, region and initial eligible-fjord masks. It retains 35,480,240 water cells, 21,984,307 outside-district land cells, 4,565,277 region cells and 4,167,292 eligible source cells (4,019,433 class 12; 147,859 class 6). The initial eligible bbox is [62,1724,88,7463]. The complete 242,746-cell water boundary is retained for global nearest-water queries. Later island/regional precedence is deliberately not folded into this earlier stage.

Eight independent checks reproduce all packed bits from the original class/protection/region inputs and reconstruct the eight-neighbour water boundary with a different streaming seam. The previously verified whole-region axis and original global density/noise references retain exact input hashes; no window-local axis or normalization is introduced.

## SI-144: complete numerical fjord fields

Twelve serial batches cover all 4,167,292 eligible cells, with the last 317,292 cells and the preceding eleven 350,000 each. Original C29 equations produce source shape, erodibility, starting height, group, mean and peak. Explicit constants preserve family 8, type 1, initiation area 10 km2, diffusion multiplier 1 and no source protection; ceiling aliases the saved peak. Consumers must reconstruct these constants and alias. The fjord unit-noise clip is 2.5; the raw stamp fabric helper's 2.0 clip is not reusable here.

The producer uses the whole native water boundary and resolves 170,678 nearest-water ties with the original EDT rule. The largest native water distance is 298 pixels. Complete finite contexts reproduce the original physical 150 km district taper, row-dependent water distance, 15 km Gaussian density with its global maximum, and source-axis profiles. The independent verifier uses original full-water EDT in every proof tile, raw class-5/6 density with full Gaussian support, rectangular axis evaluation, direct map_coordinates noise and separate equations. All 108 checks pass. Every measured difference in all six numerical fields is zero; all prior contact witnesses match exactly. This verifies source fields, not evolved terrain or final fjord carving.

## SI-145: whole-mountain fjord summit rule

All 252 raw lone components / 862,505 cells are retained. Of these, 110 components have 357,952 cells within the fjord district. Original C29 takes the maximum of each original whole-component summit and the local tapered fjord peak, then assigns the result across the whole component, including cells outside the district. The new target table retains both inputs and all component IDs. No component requires raising: every existing reference summit already meets this rule. Later stamp-base rise and current datum carry remain separate.

Eight independent checks recompute original peaks from the reference array, full component contact membership, rectangular axis and physical taper, local maxima and resulting targets. All pass exactly. Before this verifier's first worker launch, an invocation omitted the required --report argument and stopped at parser validation; no work folder or array was created. Supplying its fresh report path allowed the unchanged verifier's first bounded worker to pass. The invocation correction is separately recorded. Total independent terrain checks in this milestone: 124; runtime diagnostics add six separately.

## SI-146: native parent startup fault and explicit continuation

After numerical batches 1-9 and independent checks 1-8, the part-9 verifier parent crashed in python313.dll, exception 0xc0000005, offset 0x2d7d7. Faulthandler located the failure at verify_carrand_fjord_numeric_v1.py line 93 in AST dependency discovery, before run(), work-folder creation or worker launch. Windows report f6a876d0-5979-4fdf-a814-1ac380542330 and exact event records, source/profile hashes and previous passing receipts are preserved in carrand_fjord_native_fault_v1.json. The sequence stopped; process inspection found no remaining Carrand Python process. A sandbox-denied process inspection was repeated through an authorized read-only scoped call. No source array was lost or overwritten.

A fresh bounded diagnostic separately passed imports/JIT, the earlier 357-cell actual-profile oracle and one fault-logged parse/walk over 45 frozen source files / 71,662 AST nodes. Six checks pass. This does not establish the crash cause or certify host stability. The explicit new launcher uses dependency lists frozen from passing build 9 and verifier 8; it validates every source hash before invoking the unchanged numerical workers. Versioned verification 9 and build/verification 10-12 passed. The original failed-launch profile and unstarted original build profiles 10-12 remain. No installed runtime, numerical equation, resource bound or retry policy changed. Three native incidents remain undiagnosed; retain fault logging and stop/preserve on recurrence.

## SI-147: preservation and next source stage

All 29 bounded jobs, including the runtime diagnostic, are terminal and passing; maximum reported private commitment was 202.03515625 MiB. The unchanged limits remain one CPU, 256 MiB, 120 seconds, 8 MiB work output and one attempt. The native incident was a parent startup failure with no bounded-worker receipt, not a thirtieth completed job.

Catalogue v19 verifies all 566 previous assets unchanged and binds 18 new arrays: five support arrays, twelve numerical batches and one complete summit table. It retains 584 assets / 433,025,140 bytes: 434 NPY/NPZ containers, 84 checkpoint blobs and 66 plates. Both original input hashes remain unchanged. The source and configuration snapshots remain immutable. This verifies local integrity, not an independent backup.

Contract v70 preserves all prior approvals and fields. Continue expanded lone-upland, regional and island numerical passes, then exact source-pass donor inheritance, family blending, stamp-base rise and current datum carry. Serialize the four approved northern fixed-water cells into the actual source assembler. Then complete D47 numerical preparation, all 51 whole fitting groups, actual growth, receiving carving, final joins and hydrological prerequisites. Keep the earlier raw/pass ceiling findings through the actual driver guard. No visual decision is pending; terrain adoption and solve_ready remain false, and the goal is active.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md'),$audit,$encoding)
$run=@'


## 12 October continuation: complete fjord source and bounded runtime recovery

Contract v70 / audit SI-143 through SI-147 supersedes the interim runtime stop as the current checkpoint. All 4,167,292 initial fjord source cells and all 252 whole-mountain summit targets are retained; 124 independent terrain checks pass with zero numerical differences. No summit requires raising under the fjord rule. The parent AST-discovery native fault remains undiagnosed and preserved. A six-check bounded diagnostic and an explicit v2 launcher with frozen source manifests passed; unchanged numerical workers completed the remaining batches. All 29 bounded jobs are terminal and passing under unchanged limits. Catalogue v19 verifies 566 prior assets unchanged and 18 new arrays (584 total). Continue remaining upland/region/island numerical fields and source assembly, fixed-water carry, actual driver preparation, whole-group fitting and growth/carving. No job is live and no visual decision is pending.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/RUN_CONTROL.md'),$run,$encoding)
@{contract='v70';successful_jobs=$jobs.Count;independent_checks=$checks;runtime_checks=6;assets=$preservation.assets.Count;peak_mib=$peak/1MB}|ConvertTo-Json
