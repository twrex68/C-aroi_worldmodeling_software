$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
$encoding=[Text.UTF8Encoding]::new($false)
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json}
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;sha256=(Get-FileHash -LiteralPath $f -Algorithm SHA256).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Write-New($p,$v){$f=Join-Path $taskRoot $p;if(Test-Path -LiteralPath $f){throw 'Fresh record required'};[IO.File]::WriteAllText($f,($v|ConvertTo-Json -Depth 100),$encoding)}
$prefix='ChatGPT/world_model/evidence/'
$jobs=@('carrand_regional_source_support_v2','carrand_regional_source_support_verified_v1','carrand_runtime_probe_v4','carrand_regional_lone_targets_v1','carrand_regional_lone_targets_verified_v1')
$controls=[ordered]@{support='carrand_regional_source_support_v2.work/CARRAND_REGIONAL_SOURCE_SUPPORT_v1.json';support_verification='carrand_regional_source_support_verified_v1.work/CARRAND_REGIONAL_SOURCE_SUPPORT_VERIFIED_v1.json';lone_targets='carrand_regional_lone_targets_v1.work/CARRAND_REGIONAL_LONE_TARGETS_v1.json';lone_verification='carrand_regional_lone_targets_verified_v1.work/CARRAND_REGIONAL_LONE_TARGETS_VERIFIED_v1.json'}
$errors=[ordered]@{};$cells=0;$overlap=0;$ties=0;$distance=0.0;$clearance=[double]::PositiveInfinity;$rectangle=0L
foreach($i in 1..10){
    $v=if($i -le 5){1}else{2};$b='carrand_regional_numeric_'+$i+'_v1';$q='carrand_regional_numeric_verified_'+$i+'_v'+$v;$jobs+=@($b,$q)
    $controls['part_'+$i]=$b+'.work/CARRAND_REGIONAL_NUMERIC_v1.json';$controls['part_'+$i+'_verification']=$q+'.work/CARRAND_REGIONAL_NUMERIC_VERIFIED_v1.json'
    $build=Read-Json ($prefix+$controls['part_'+$i]);$check=Read-Json ($prefix+$controls['part_'+$i+'_verification'])
    $cells+=$build.cells;$overlap+=$build.overlapping_lone_upland_cells;$ties+=$build.nearest_lone_context.ambiguous_cells
    $distance=[Math]::Max([double]$distance,[double]$check.maximum_nearest_lone_distance_pixels);$clearance=[Math]::Min([double]$clearance,[double]$check.minimum_context_clearance_pixels)
    $rectangle=[Math]::Max([long]$rectangle,[long]$check.maximum_original_EDT_rectangle_cells)
    foreach($p in $check.maximum_absolute_errors.PSObject.Properties){$errors[$p.Name]=[Math]::Max([double]$errors[$p.Name],[double]$p.Value)}
}
$peak=0L
foreach($name in $jobs){$r=Read-Json ($prefix+$name+'.json');if(!$r.passed -or $r.accounting.active_processes -ne 0){throw 'Incomplete job'};$peak=[Math]::Max([long]$peak,[long]$r.accounting.reported_peak_job_memory_bytes)}
$evidence=[ordered]@{};$checks=0
foreach($key in $controls.Keys){$p=$prefix+$controls[$key];$r=Read-Json $p;if(!$r.passed -or @($r.checks.PSObject.Properties|Where-Object {!$_.Value}).Count){throw 'Control failed'};$evidence[$key]=Ref $p;if($key -match 'verification'){$checks+=@($r.checks.PSObject.Properties).Count}}
if($checks -ne 179 -or $cells -ne 1903615 -or $jobs.Count -ne 25){throw 'Unexpected totals'}
foreach($key in $errors.Keys){$limit=if($key -eq 'u_shape'){1e-6}else{0.0};if($errors[$key] -gt $limit){throw 'Numeric mismatch'}}
if($errors.u_shape -ne 7.450580596923828e-9){throw 'Unexpected measured rounding difference'}
$support=Read-Json $evidence.support.path;$targets=Read-Json $evidence.lone_targets.path
$preservation=Read-Json ($prefix+'carrand_data_preservation_v21.json')
if(!$preservation.passed -or $preservation.summary.prior_assets_checked -ne 588 -or $preservation.summary.matching_existing_binding -ne 601){throw 'Preservation incomplete'}
$failed=Read-Json ($prefix+'carrand_regional_source_support_v1.json');if($failed.passed){throw 'Failure standing changed'}
$contract=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v71.json'
$contract.supersedes=Ref 'ChatGPT/world_model/profiles/carrand_system_contract_v71.json'
$contract.status='Complete regional numerical fields cover all 1,903,615 eligible cells; whole regional lone-mountain targets are retained. All 179 independent terrain checks pass within their original tolerances. Island numerical fields, source assembly, actual driver preparation/growth/fitting, carving and hydrology remain. All approved geography and prior arrays are unchanged. The fourth runtime incident remains undiagnosed; explicit worker-only imports and cache-isolation recovery are preserved.'
$contract.lone_contact_source_preparation|Add-Member -NotePropertyName complete_regional_source_fields -NotePropertyValue ([ordered]@{
    evidence=$evidence;receipts=@($jobs|ForEach-Object {Ref ($prefix+$_+'.json')});initial_eligible_cells=$cells;regions=$support.regions;group_cells=$support.group_cells
    complete_regional_numeric_fields=$true;complete_regional_lone_targets=$true;independent_check_total=$checks;field_maximum_absolute_errors=$errors
    overlapping_lone_upland_cells=$overlap;ambiguous_nearest_lone_cells=$ties;maximum_nearest_lone_distance_pixels=$distance;minimum_independent_context_clearance_pixels=$clearance;maximum_independent_EDT_rectangle_cells=$rectangle
    constants=$build.constants;aliases=$build.aliases;source_constants=$build.source_constants
    lone_components=$targets.components;contact_lone_components=$targets.contact_components;raised_lone_components=$targets.raised_components;raised_lone_cells=$targets.raised_cells;maximum_lone_target_increment_m=$targets.maximum_increment_m
    failed_packing_attempt=(Ref ($prefix+'carrand_regional_source_support_v1.json'));runtime_incident=(Ref ($prefix+'carrand_regional_runtime_fault_v1.json'));runtime_probe=(Ref ($prefix+'carrand_runtime_probe_v4.json'));runtime_probe_checks=7
    revised_launcher=(Ref 'ChatGPT/model_update_review_20261009/tools/launch_carrand_source_worker_v3.py');runtime_recovery='Numerical imports only inside the existing owned bounded worker; new empty pycache prefix, writes disabled. Pinned installed runtime and numerical formulas unchanged. Diagnostic and explicit v2 verifier profiles passed; cause and general stability remain unproven.'
    maximum_successful_reported_peak_memory_mib=$peak/1MB;runtime_faults_this_milestone=1;native_or_fatal_incidents_total_unresolved=4
    island_numeric_fields_complete=$false;full_source_assembler_complete=$false;driver_ready=$false;terrain_adopted=$false;hydrology_computed=$false
    scope='Full original regional membership and source fields, including original convex lone-upland overlap, whole summit support and complete regional lone-prominence assignment. Remaining source and terrain operations are not claimed complete.'
})
$contract.data_retention.previous_audit=$contract.data_retention.audit;$contract.data_retention.audit=Ref ($prefix+'carrand_data_preservation_v21.json')
$contract.next_work[0]='Complete original legacy-island and island-plateau numerical fields with regional precedence. Then apply exact source-pass donor inheritance, final family blending, stamp-base rise and current datum carry, including four approved northern fixed-water controls. Complete D47 numerical preparation and all 51 fitting groups before actual growth/carving. Retain the actual ceiling guard and avoid crop-created outlets.'
$contract.next_work[-1]='Use catalogue v21: all 588 prior assets unchanged, 13 new arrays, 601 total. Four native/fatal incidents remain undiagnosed (three access violations, one interpreter abort). Use v3 worker-only imports and fresh bytecode-cache prefix without writes, pinned manifests and unchanged serial limits; stop/preserve on another fault. Independent backup remains unverified.'
Write-New 'ChatGPT/world_model/profiles/carrand_system_contract_v72.json' $contract
$status='**Current Saral integration:** [Contract v72](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v72.json>) completes 1,903,615 regional numerical source cells and whole regional mountain targets; 179 independent checks pass within their original tolerances. Island fields, source assembly, numerical driver preparation, whole-group fitting and actual growth/carving remain. All 588 previous assets are unchanged (601 catalogued). No visual decision is pending.'
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md')){
    $p=Join-Path $taskRoot ('ChatGPT/world_model/'+$name);$text=[IO.File]::ReadAllText($p)
    if([regex]::Matches($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*').Count -ne 1){throw 'Status marker mismatch'}
    $text=[regex]::Replace($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',$status)
    $text=[regex]::Replace($text,'(?m)^\*\*Data preservation:\*\*[^\r\n]*',{param($m)$m.Value.Replace('integrity catalogue v20','integrity catalogue v21').Replace('/evidence/carrand_data_preservation_v20.json','/evidence/carrand_data_preservation_v21.json')})
    if($name -eq 'HANDOFF_CARRAND_PILOT.md'){$text=[regex]::Replace($text,'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*','**Runtime follow-up:** Four native/fatal incidents remain undiagnosed: three access violations and one interpreter abort during SciPy import. Contract v72 / SI-154 retains the exact fault, seven-check diagnostic and v3 launcher recovery. Heavy imports now occur only inside the bounded worker with a fresh cache prefix and writes disabled; installed runtime and limits are unchanged. All 25 successful jobs are terminal. Stop and preserve on another fault; no general runtime stability claim is made.')}
    [IO.File]::WriteAllText($p,$text,$encoding)
}
$audit=@'


## SI-151: regional support packing correction

The first support export refused a two-cell-aligned region bbox because it assumed eight-cell alignment for packed bits. No arrays were written. The failed v1 receipt, source and configuration remain retained. Export v2 pads the left/right bits before packing without moving any cell or altering the region. An independent full-width strip merge reconstructs the original maximum-membership winner and source eligibility, verifying all 1,903,615 cells and complete smoothing-support bits. Five support checks pass.

## SI-152: complete regional numerical source fields

All eight regions are retained in original source order, with groups 40001 through 40008. Ten numerical parts contain the complete region membership, original summit envelope, nearest-lone donor/family, prior lone-upland overlap, source shape/erodibility/start and group/mean/peak. The actual C29 target equations and original convex overlap blend run with whole reference component peaks and globally normalized noise. Constant initiation area is 12 km2, diffusion multiplier 1, upland type 2; ceiling aliases peak. Later island fields preserve regional precedence.

Independent verification recomputes original whole-component peaks, maximum-winning regional parameters, complete envelope contexts on differently sized tiles, original full-class nearest-lone EDT for every donor including ties, native-coordinate noise and separately written equations. All 160 checks pass. The largest source-shape difference is 7.450580596923828e-9 in part 7, below the original 1e-6 tolerance; all other measured fields match exactly. Prior contact witnesses remain exact. Producer tie contexts enclose each query and all equally nearest sites; the independent full-radius EDT verifies the original tie choice rather than accepting an arbitrary tree winner.

## SI-153: complete regional mountain-prominence rule

The actual original C29 loop evaluates every complete lone component against its full three-cell regional ring and the blended regional peak targets. All 252 mountain targets remain retained. Eighty-one touch regions; only component 148 needs a raise: its 30 cells receive 1,753.6484375 m instead of 314.1735534667969 m. The regional ring p90 is 1,653.6484375 m; the source's existing 100 m prominence floor exceeds this component's 1.677459716796875 m reference relief. This is the standing R100-5 source rule, not a new terrain decision or final summit height after base rise/growth.

Fourteen independent checks reconstruct bounds from actual component membership, the ring with a seven-cell maximum filter, the edge with explicit four-neighbour comparisons and the original reference-height formula. Every saved target and diagnostic matches exactly. Noncontact ring diagnostics are deliberately NaN; all target heights are finite. Final island peak overrides, base rise and datum carry still remain.

## SI-154: fourth runtime incident and explicit recovery

The sixth independent verifier aborted in its parent during SciPy import before bounded run()/worker creation. Python reported _PyEval_EvalFrameDefault: Executing a cache; Windows recorded ucrtbase.dll exception 0xc0000409, report 710991f1-5f1a-4e3f-b64c-50dc4ae4b36a. Exact Windows events and trace excerpts, original profile and already completed source batch are preserved. There was no job receipt/work folder for the aborted parent, and the serial sequence stopped. This is the fourth native/fatal incident, not a fourth access violation. Cause remains unresolved.

A fresh bounded diagnostic passed seven checks, including the fault-site documentation parser, existing JIT/physical-profile checks and cache isolation. The new v3 launcher imports numerical libraries only inside the owned bounded worker. Each worker reads source through a new empty pycache prefix with bytecode writes disabled; existing caches and installed runtime are untouched. Frozen source manifests and early worker logs remain. The unchanged numerical verifier completed parts 6-10 under explicit v2 profiles; both mountain jobs also used v3. This is an execution mitigation with observed successful runs, not proof of cache corruption, a hardware diagnosis or a runtime repair.

## SI-155: regional preservation and continuation

The first summary recorder stopped before writing any contract or documentation because it incorrectly assumed every field difference was zero. The retained v1 script records that assumption; v2 retains the actual part-7 source-shape error and the verifier's already-established tolerance. No numerical array, verifier or tolerance changed. Early commentary claiming zero differences was premature and is corrected by this record.

All 25 successful serial bounded jobs are terminal under the unchanged one-CPU/256 MiB/120-second/8 MiB/one-attempt policy. The ordinary failed packing attempt and parent runtime abort remain recorded separately. All 179 independent terrain checks and seven runtime checks pass. Catalogue v21 verifies all 588 prior assets unchanged and 13 new arrays: 601 assets / 500,897,843 bytes, comprising 451 NPY/NPZ containers, 84 checkpoint blobs and 66 plates. Original input hashes and immutable source/config snapshots remain preserved; independent backup remains unverified.

Contract v72 keeps every prior terrain ruling and evidence field intact. Next finish original island numerical passes, source-pass inheritance, final family blend, stamp-base rise and current datum/four fixed-water controls. Actual D47 preparation, 51 whole fitting groups, growth/carving, final joins and hydrology remain. No visual decision is pending; terrain adoption and solve_ready remain false. The goal remains active.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md'),$audit,$encoding)
$run=@'


## 12 October continuation: complete regional source and isolated runtime recovery

Contract v72 / SI-151 through SI-155 supersedes the interim stop as the current checkpoint. All 1,903,615 regional cells and 252 whole mountain targets are retained; 179 independent terrain checks pass within their original tolerances. One 30-cell component receives the existing regional prominence floor. The parent SciPy-import abort is preserved and undiagnosed. A seven-check bounded diagnostic and explicit v3 worker-only import/cache-isolation launcher passed, followed by all remaining numerical checks. Twenty-five successful jobs are terminal under unchanged limits; the normal packing refusal and parent abort remain separate. Catalogue v21 verifies all 588 prior assets unchanged and 13 new arrays (601 total). Continue island numerical fields, source assembly/four physical fixed-water controls, D47 preparation, whole-group fits and actual growth/carving. No visual decision is pending and no numerical job is live.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/RUN_CONTROL.md'),$run,$encoding)
@{contract='v72';successful_jobs=$jobs.Count;independent_checks=$checks;assets=$preservation.assets.Count;peak_mib=$peak/1MB;overlap=$overlap;ties=$ties;distance=$distance;clearance=$clearance}|ConvertTo-Json
