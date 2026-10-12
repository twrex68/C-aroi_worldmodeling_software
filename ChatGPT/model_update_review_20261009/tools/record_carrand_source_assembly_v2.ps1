$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$encoding=[Text.UTF8Encoding]::new($false)
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json}
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Write-New($p,$v){$f=Join-Path $taskRoot $p;if(Test-Path -LiteralPath $f){throw 'Fresh record required'};[IO.File]::WriteAllText($f,($v|ConvertTo-Json -Depth 100),$encoding)}
$prefix='ChatGPT/world_model/evidence/'
$jobs=@('carrand_background_family_v2','carrand_background_family_verified_v1','carrand_source_prefix_v1','carrand_assembled_prefix_verified_v1','carrand_finished_source_v1','carrand_finished_source_verified_v1')
$controls=[ordered]@{
    background='carrand_background_family_v2.work/CARRAND_BACKGROUND_FAMILY_v1.json'
    background_verification='carrand_background_family_verified_v1.work/CARRAND_BACKGROUND_FAMILY_VERIFIED_v1.json'
    prefix='carrand_source_prefix_v1.work/CARRAND_SOURCE_PREFIX_v1.json'
    prefix_verification='carrand_assembled_prefix_verified_v1.work/CARRAND_SOURCE_PREFIX_VERIFIED_v1.json'
    finished='carrand_finished_source_v1.work/CARRAND_FINISHED_SOURCE_v1.json'
    finished_verification='carrand_finished_source_verified_v1.work/CARRAND_FINISHED_SOURCE_VERIFIED_v1.json'
}
$evidence=[ordered]@{};$checks=0;$peak=0L
foreach($key in $controls.Keys){$p=$prefix+$controls[$key];$r=Read-Json $p;if(!$r.passed -or @($r.checks.PSObject.Properties|Where-Object {!$_.Value}).Count){throw 'Control failed'};$evidence[$key]=Ref $p;if($key -match 'verification'){$checks+=@($r.checks.PSObject.Properties).Count}}
foreach($name in $jobs){$r=Read-Json ($prefix+$name+'.json');if(!$r.passed -or $r.accounting.active_processes -ne 0){throw 'Job failed'};$peak=[Math]::Max([long]$peak,[long]$r.accounting.reported_peak_job_memory_bytes)}
$failure=Read-Json ($prefix+'carrand_background_family_v1.json');if($failure.passed -or $failure.accounting.active_processes -ne 0 -or $failure.exit_code -ne 1){throw 'Failure standing mismatch'}
$bg=Read-Json $evidence.background.path;$src=Read-Json $evidence.prefix.path;$pv=Read-Json $evidence.prefix_verification.path;$fin=Read-Json $evidence.finished.path;$fv=Read-Json $evidence.finished_verification.path
if($checks -ne 266 -or $src.cells -ne 148585 -or $pv.pass_cells -ne 10029 -or $pv.pass_components -ne 47 -or $pv.pass_start_above_copied_ceiling_cells -ne 856 -or $fv.cells -ne 44800 -or $fin.windows.Count -ne 7){throw 'Source totals mismatch'}
if(@($pv.differences.PSObject.Properties).Count -ne 0 -or @($fin.windows|Where-Object {@($_.differences.PSObject.Properties).Count}).Count){throw 'Source numerical difference'}
$pres=Read-Json ($prefix+'carrand_data_preservation_v23.json');if(!$pres.passed -or $pres.summary.prior_assets_checked -ne 607 -or $pres.summary.matching_existing_binding -ne 618){throw 'Preservation incomplete'}
$contract=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v73.json';$contract.supersedes=Ref 'ChatGPT/world_model/profiles/carrand_system_contract_v73.json'
$contract.status='Source assembly is available through original pass inheritance, final family blend and stamp-base rise. All 47 passes / 10,029 cells are retained; independent reconstruction passes on 148,585 prefix queries and 44,800 finished-core cells. All 266 independent checks pass exactly. Current individual water/datum carry, complete driver-domain serialization, D47 preparation, whole-group fitting/growth/carving and hydrology remain. Approved geography is unchanged.'
$contract.lone_contact_source_preparation|Add-Member -NotePropertyName assembled_source_reader -NotePropertyValue ([ordered]@{
    evidence=$evidence;receipts=@($jobs|ForEach-Object {Ref ($prefix+$_+'.json')})
    binding=(Ref 'ChatGPT/world_model/profiles/carrand_source_prefix_reader_v1.json')
    prefix_reader=(Ref 'ChatGPT/model_update_review_20261009/tools/carrand_source_prefix_reader_v1.py')
    finished_reader=(Ref 'ChatGPT/model_update_review_20261009/tools/carrand_final_source_reader_v1.py')
    failed_background_receipt=(Ref ($prefix+'carrand_background_family_v1.json'))
    name_collision_and_restoration=(Ref ($prefix+'carrand_assembly_name_collision_v1.json'))
    whole_native_background_cells=62029824;whole_native_background_witness_cells=698576
    original_assignment_layers=50;assembled_prefix_queries=$src.cells;released_pass_components=47;released_pass_cells=10029
    pass_start_above_copied_ceiling_cells=856;finished_saved_core_cells=44800;finished_saved_cores=7
    legacy_prior_mean_retained=$true;regional_control_extent_retained=$true;native_edge_outlet_semantics_retained=$true
    family_blend_km=12.;stamp_base_radius_km=10.;stamp_base_smooth_km=5.;planetary_cap_m=8424.
    independent_check_total=$checks;all_measured_numerical_differences_zero=$true
    maximum_successful_reported_peak_memory_mib=$peak/1MB;runtime_faults_this_milestone=0;failed_bounded_jobs=1;native_or_fatal_incidents_total_unresolved=4
    reusable_reader_through_base_rise=$true;current_datum_carry_complete=$false;full_driver_domain_serialized=$false
    driver_ready=$false;terrain_adopted=$false;hydrology_computed=$false
    scope='Native point/rectangle source access, with original source order and certified finite support. All source-pass arrays saved, seven finished cores saved. This is not a full terrain raster or proof of full-driver growth or cross-plate transfer.'
})
$contract.data_retention.previous_audit=$contract.data_retention.audit;$contract.data_retention.audit=Ref ($prefix+'carrand_data_preservation_v23.json')
$contract.next_work[0]='Use the assembled source reader through final blend/base rise. Apply current separate-lake and flowing-body datum carry including the four northern physical fixed-water cells; serialize complete needed driver and fitting-group support in bounded parts. Then run actual D47 numerical preparation, all 51 fitting groups and growth/carving with source fields preserved. Retain D47 max(ceiling,z_start+1): 856 of all 10,029 source passes start above their copied source ceiling before that guard.'
$contract.next_work[-1]='Catalogue v23: all 607 prior assets unchanged, 11 new arrays, 618 total. Six successful jobs, one retained JSON-reporting failure and one pre-worker name-collision refusal; no new native fault. Four earlier runtime incidents remain undiagnosed. Continue v3 worker-only imports, frozen manifests, unchanged limits, unique names and stop/preserve on another fault. Independent backup remains unverified.'
Write-New 'ChatGPT/world_model/profiles/carrand_system_contract_v74.json' $contract
$status='**Current Saral integration:** [Contract v74](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v74.json>) binds the assembled source reader through pass inheritance, final blending and mountain-base rise. All 47 passes / 10,029 cells are saved; 266 independent checks pass exactly across 148,585 prefix queries and seven finished cores. Current water/datum carry, complete driver/fitting support and actual growth/carving remain. All 607 prior assets are unchanged (618 catalogued). No visual decision is pending.'
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md')){
    $p=Join-Path $taskRoot ('ChatGPT/world_model/'+$name);$t=[IO.File]::ReadAllText($p)
    if([regex]::Matches($t,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*').Count -ne 1){throw 'Status marker mismatch'}
    $t=[regex]::Replace($t,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',$status)
    $t=[regex]::Replace($t,'(?m)^\*\*Data preservation:\*\*[^\r\n]*',{param($m)$m.Value.Replace('integrity catalogue v22','integrity catalogue v23').Replace('/evidence/carrand_data_preservation_v22.json','/evidence/carrand_data_preservation_v23.json')})
    if($name -eq 'HANDOFF_CARRAND_PILOT.md'){$t=[regex]::Replace($t,'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*','**Runtime follow-up:** Four earlier native/fatal incidents remain undiagnosed. Source assembly used six successful bounded jobs, one retained ordinary JSON-reporting failure and one pre-worker name-collision refusal; no new native fault. Contract v74 / SI-160 through SI-164 is current. Continue v3 launcher and frozen imports; no numerical job is live.')}
    [IO.File]::WriteAllText($p,$t,$encoding)
}
$audit=@'


## SI-160: complete background family lookup

The original native family warp is streamed over all 62,029,824 LP cells with the original padded Y-then-X random order, Gaussian context and previously verified whole-native normalization. Only the compact byte family lookup is retained; glacial blocks stay unwarped. All 698,576 saved margin witnesses match both displacement axes exactly. Whole-native moments agree within 2e-15. Eight independent checks reconstruct block lookup from earlier warp arrays, compare five full saved windows, scan every output byte with a different strip height and confirm that the corrected run's payload is byte-identical to the retained first attempt. This supplies fixed background context as well as active source areas.

## SI-161: source assembly and all exact pass donors

The reusable prefix reader applies 50 saved assignments in original C29 order, including complete mountain-target tables. It retains upl_mean through the legacy island pass, reconstructs the full merged regional m/id control outside source-eligible cells and preserves original native-edge outlet semantics. Fifty-family-layer samples, global distributed/boundary queries, five complete 128-by-128 windows and two contact samples total 148,585 unique native points. All 17 comparable earlier fields agree exactly in each window/contact sample.

All 47 released passes / 10,029 cells and their exact prepass donors are included and saved separately. Thirty-four independent checks resolve each field backwards from its last source assignment, independently scan native inputs and sample pass starts through map_coordinates instead of the producer's affine strips. All fields agree exactly. Across the complete set, 856 pass starts exceed their copied source ceiling; the earlier 38 count covered only contact domains. This is inherited source behavior, not a reason to clamp source starts. Preserve actual D47 max(ceiling,z_start+1) after its overrides; driver preparation remains unrun.

## SI-162: reusable final blend and mountain-base reader

The final reader resolves bounded native rectangles through 12 km family blending and the original 10 km-near / 5 km-smooth stamp-base rise. A 34-cell context follows a triangle-inequality bound on every needed nearest donor, with explicit measured clearance against omitted sources. Only real native edges reflect; query edges never become outlets. The rise is added to start and ceiling together, with the sole 8,424 m planetary cap and lone_target updated from the resulting ceiling.

Seven saved 80-by-80 cores (44,800 cells) reproduce every comparable field from the earlier certified source cores exactly. Another 224 checks reconstruct each result with a 47-cell context, separable float64 filters and independently written rise/cap equations. Every saved field matches exactly and no crop-created outlet appears. The pre-blend reader is deliberately reused as already verified input access, not presented as an independent source generator. These are source-reader/core proofs; current datum carry and full driver/fitting-domain serialization remain.

## SI-163: retained implementation issues and fixes

The first background job completed all numerical checks and wrote its payload, then failed JSON serialization of a NumPy boolean/count. Explicit v2 casts reporting scalars to native Python types; numerical bytes are identical. The failed receipt and payload are retained. Sandbox execution initially denied starting Python before any worker existed; the scoped authorized bounded launch succeeded. No resource limit changed.

A drafted independent verifier inadvertently reused the old verify_carrand_source_prefix_v1.py name, and its launch was refused because the 11 October receipt already existed. No new worker or evidence overwrite occurred. The new draft was preserved as verify_carrand_assembled_prefix_v1.py; the old used script was restored byte-for-byte from its immutable source-store copy (sha256 2668cc67b2962bfcc83d4638de01f07e989e7d842720bea3093aefa3456254af) before the fresh verification launch. The attempted profile text and correction are retained in carrand_assembly_name_collision_v1.json. The unused colliding profile now explicitly records the refusal and binds the distinct source. Subsequent tools/profiles were checked for existing names before creation. The first summary recorder also stopped before any contract/document write because an empty property collection returned null rather than numeric zero; v2 counts an explicit array and leaves numerical checks unchanged. Two inspection-only PowerShell commands encountered a null-property index and a nonexistent guessed script filename; corrected reads recovered the intended metadata without numerical changes.

## SI-164: assembly preservation and next boundary

Six successful serial bounded jobs and one retained ordinary reporting failure ran under the unchanged one-CPU / 256 MiB / 120-second / 8 MiB / one-attempt policy; the name collision was refused before job creation. No new native/fatal incident occurred. All 266 independent checks pass with zero measured field differences. Catalogue v23 verifies all 607 previous assets unchanged plus 11 new arrays: 618 assets / 518,193,235 bytes, comprising 468 NPY/NPZ containers, 84 checkpoint blobs and 66 plates. Both original inputs and source/configuration snapshots remain intact. Integrity verification is not an independent backup.

Contract v74 preserves all prior geography and evidence. Next carry the current separate lakes/flowing waters and four northern physical fixed-water cells through this assembled source, serialize complete needed driver/fitting support, and run actual D47 preparation, 51 whole fitting groups, growth/carving and later-stage joins. Catchments, forcing, system water ledgers, hydraulics and transfer proof on another plate remain downstream. No visual decision is pending; terrain_adopted and solve_ready remain false and the goal stays active.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md'),$audit,$encoding)
$run=@'


## 12 October continuation: assembled source through base rise

Contract v74 / SI-160 through SI-164 binds the reusable native source readers, complete background family raster, all 47 exact source-pass connections and seven finished source cores. Six jobs pass; 266 independent checks are exact. One ordinary JSON-reporting failure and a pre-worker name-collision refusal are preserved, with the old verifier restored byte-for-byte. Catalogue v23 retains all 607 prior assets and 11 new arrays (618 total). Continue current individual datum/four fixed-water carry and complete driver/fitting support, then actual D47 preparation, 51 whole groups and growth/carving. The complete pass set has 856 starts above copied ceilings before the later D47 guard. No numerical job is live; no decision is pending.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/RUN_CONTROL.md'),$run,$encoding)
@{contract='v74';jobs=$jobs.Count;checks=$checks;assets=$pres.assets.Count;peak_mib=$peak/1MB}|ConvertTo-Json
