$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$encoding=[Text.UTF8Encoding]::new($false)
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json}
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Write-New($p,$v){$stream=[IO.File]::Open((Join-Path $taskRoot $p),[IO.FileMode]::CreateNew);$writer=[IO.StreamWriter]::new($stream,$encoding);try{$writer.Write(($v|ConvertTo-Json -Depth 100))}finally{$writer.Dispose()}}
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/'
$controls=[ordered]@{
    extent='carrand_carry_extent_v1.work/CARRAND_CARRY_EXTENT_v1.json'
    blend='carrand_registered_blend_v1.work/CARRAND_REGISTERED_BLEND_v1.json'
    blend_verification='carrand_registered_blend_verified_v2.work/CARRAND_REGISTERED_BLEND_VERIFIED_v2.json'
    water='carrand_northern_water_controls_v1.work/CARRAND_NORTHERN_WATER_CONTROLS_v1.json'
    fixed_fields='carrand_northern_fixed_fields_v1.work/CARRAND_NORTHERN_FIXED_FIELDS_v1.json'
    plan='carrand_northern_source_plan_v1.work/CARRAND_NORTHERN_SOURCE_PLAN_v1.json'
    reader_verification='carrand_cached_pass_reader_verified_v1.work/CARRAND_CACHED_PASS_READER_VERIFIED_v1.json'
    manifest_verification='carrand_northern_source_manifest_v1.work/CARRAND_NORTHERN_SOURCE_MANIFEST_v1.json'
}
$evidence=[ordered]@{};$checks=0
foreach($key in $controls.Keys){$r=Read-Json ($e+$controls[$key]);if(!$r.passed -or @($r.checks.PSObject.Properties|Where-Object {!$_.Value}).Count){throw 'Evidence failed'};$evidence[$key]=Ref ($e+$controls[$key]);if($key -match 'verification'){$checks+=@($r.checks.PSObject.Properties).Count}}
$blend=Read-Json $evidence.blend.path;$manifest=Read-Json $evidence.manifest_verification.path;$pres=Read-Json ($e+'carrand_data_preservation_v25.json')
if($manifest.complete_movable_source_cells -ne 2383909 -or $manifest.separate_fixed_water_cells -ne 4 -or $manifest.tiles.Count -ne 96 -or $blend.counts.raised -ne 3424585 -or $blend.counts.original_mask_outside_old_crop -ne 7431){throw 'Measured totals changed'}
if(!$pres.passed -or $pres.summary.prior_assets_checked -ne 719 -or $pres.summary.matching_existing_binding -ne $pres.assets.Count){throw 'Preservation incomplete'}
$names=@('carrand_carry_extent_v1','carrand_registered_blend_v1','carrand_registered_blend_verified_v2','carrand_northern_water_controls_v1','carrand_northern_fixed_fields_v1','carrand_northern_source_plan_v1','carrand_cached_pass_reader_verified_v1')
$names+=@(1..20|ForEach-Object {'carrand_northern_source_part_'+$_+'_v2'});$names+='carrand_northern_source_manifest_v1'
$receipts=@();$peak=0L
foreach($name in $names){$r=Read-Json ($e+$name+'.json');if(!$r.passed -or $r.accounting.active_processes -ne 0){throw 'Job not passing'};$receipts+=Ref ($e+$name+'.json');$peak=[Math]::Max([long]$peak,[long]$r.accounting.reported_peak_job_memory_bytes)}
$failures=@('carrand_registered_blend_verified_v1','carrand_northern_source_part_1_v1')
foreach($name in $failures){$r=Read-Json ($e+$name+'.json');if($r.passed -or $r.exit_code -ne 1 -or $r.accounting.active_processes -ne 0){throw 'Failed attempt not preserved'}}
$contract=Read-Json ($p+'carrand_system_contract_v74.json');$contract.supersedes=Ref ($p+'carrand_system_contract_v74.json')
$contract.status='The complete northern movable-source group is serialized: 2,383,909 cells in 96 native tiles, plus all four physical fixed-water intersections. The full registered raise mask and 32-cell transition restore 7,431 omitted mask cells; all 6,689,018 support cells independently match exact distances. Cached verified pass starts remove a memory-cap failure without numerical changes. Full driver background/boundary fields, 51 whole fitting groups, growth/carving and hydrology remain. Approved geography is unchanged.'
$contract.lone_contact_source_preparation|Add-Member -NotePropertyName registered_current_source -NotePropertyValue ([ordered]@{
    evidence=$evidence;partial_source_preservation=(Ref ($e+'carrand_partial_source_preservation_v1.json'));receipts=$receipts;failed_receipts=@($failures|ForEach-Object {Ref ($e+$_+'.json')})
    regional_binding=(Ref ($p+'carrand_registered_datum_v1.json'));regional_reader=(Ref ($t+'carrand_registered_datum_v1.py'))
    source_binding=(Ref ($p+'carrand_source_prefix_reader_v2.json'));prefix_reader=(Ref ($t+'carrand_source_prefix_reader_v2.py'));finished_reader=(Ref ($t+'carrand_final_source_reader_v2.py'))
    full_registered_raise_cells=3424585;original_mask_cells_restored=7431;complete_transition_cells=274879;complete_support_checked_cells=6689018
    current_control_interpolation_unchanged=$true;prior_contact_datums_bit_exact=$true
    complete_movable_source_cells=2383909;separate_fixed_water_cells=4;tiles=96;parts=20
    all_native_source_cells_covered_once=$true;all_relative_field_hashes_preserved=$true
    owned_plain_cells=$manifest.owned_plain_cells;datum_shifted_feature_cells=$manifest.datum_shifted_feature_cells;finite_shore_floor_cells=$manifest.finite_shore_floor_cells
    fixed_water_float64_physical_values_retained=$true;fixed_water_driver_exclusion_checked=$true;flowing_water_not_given_flat_lake_id=$true
    cached_pass_cells=10029;cached_reader_exact_prefix_queries=148585;cached_reader_exact_finished_cells=44800
    independent_check_total=$checks;successful_bounded_jobs=$names.Count;ordinary_failed_bounded_jobs=2;new_native_faults=0;earlier_native_or_fatal_incidents_unresolved=4
    maximum_successful_peak_memory_mib=$peak/1MB;unchanged_policy=$true
    complete_northern_movable_source_serialized=$true;full_driver_background_serialized=$false;full_driver_prepared=$false
    all_system_datum_carry_complete=$false;whole_fits_complete=$false;terrain_grown=$false;terrain_adopted=$false;hydrology_computed=$false
    scope='Full movable northern source, not the entire physical terrain domain. Separate lakes, water surfaces/beds and author-approved geography unchanged. Current Saral bank/valley priorities and fine island source integration outside this northern group remain separate work.'
})
$contract.data_retention.previous_audit=$contract.data_retention.audit;$contract.data_retention.audit=Ref ($e+'carrand_data_preservation_v25.json')
$contract.next_work[0]='Reuse the complete northern movable-source manifest (96 tiles / 2,383,909 cells) and four fixed-water source fields. Serialize the actual driver background/boundary fields and remaining whole fitting support using v2 cached-pass readers and the full registered datum support. Do not regenerate the pass-noise lattice. Then actual D47 preparation, 51 complete fitting groups and growth/carving; preserve max(ceiling,z_start+1). Complete Saral/other-system control priorities without treating this northern source manifest as finished terrain.'
$contract.next_work[-1]='Catalogue v25 verifies all 618 previous assets unchanged and retains 101 new arrays (719 total). Twenty-eight successful bounded jobs and two ordinary failures are preserved; no new native fault. Earlier four runtime incidents remain undiagnosed. Continue unchanged serial limits, v3 worker-only imports, immutable sources and stop/preserve on a new native fault. Independent backup remains unverified.'
Write-New ($p+'carrand_system_contract_v75.json') $contract
$status='**Current Saral integration:** [Contract v75](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v75.json>) binds all 2,383,909 movable source cells of the northern group and four separate fixed-water source cells. The full registered raise transition is restored and independently checked at all 6,689,018 cells. Verified saved pass starts avoid a memory-limit failure without changing source values. Full driver background/fitting support, growth/carving and hydrology remain. All 618 prior assets are unchanged (719 catalogued). No visual decision is pending.'
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md')){
    $path=Join-Path $taskRoot ('ChatGPT/world_model/'+$name);$text=[IO.File]::ReadAllText($path)
    if([regex]::Matches($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*').Count -ne 1){throw 'Status marker mismatch'}
    $text=[regex]::Replace($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',$status)
    $text=[regex]::Replace($text,'(?m)^\*\*Data preservation:\*\*[^\r\n]*',{param($m)$m.Value.Replace('integrity catalogue v23','integrity catalogue v25').Replace('/evidence/carrand_data_preservation_v23.json','/evidence/carrand_data_preservation_v25.json')})
    if($name -eq 'HANDOFF_CARRAND_PILOT.md'){$text=[regex]::Replace($text,'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*','**Runtime follow-up:** Contract v75 / SI-165 through SI-169 is current. Twenty-eight bounded jobs succeeded; one verifier API failure and one caught memory-allocation failure are retained. Reusing verified pass starts fixes the source allocation problem; no new native fault occurred. Four earlier native/fatal incidents remain undiagnosed. Continue v3 launcher, v2 cached-pass source readers and frozen imports; no numerical job is live.')}
    [IO.File]::WriteAllText($path,$text,$encoding)
}
$audit=@'


## SI-165: complete registered raise support

The earlier regional crop [1120,3424,2100,4860] truncated the original registered mask [1150,3424,2088,4885], omitting 856 left-edge and 6,575 right-edge raised cells. The crop also could not supply the whole existing 32-cell exterior taper. The original inventory registration, mask and current calibrated controls remain authoritative; no new geography is inferred.

The registered datum reader queries the entire original mask with a complete finite halo, returning zero beyond its support. It retains the earlier nearest-edge bilinear coarse interpolation and exact native control residuals. Both contact domains' target, baseline and blend arrays remain bit-exact. The saved support spans [1118,3456,2056,4917]: 3,424,585 original raised cells, 274,879 transition cells and 2,989,554 zero cells. All 6,689,018 cells independently match direct KD-tree distances to the original mask perimeter exactly. This is datum support; land/water eligibility remains separate.

## SI-166: actual fixed-water source preparation

All four current wet intersections of the complete northern source domain are serialized at row 1545, columns 4564 through 4567. Their original float64 surfaces (407.254181 through 406.648504 m), beds (397.572389 through 396.966712 m) and reader depths (9.681792 m) remain separate. Source/reference starts use their normal float32 precision. Production lake ID is zero; flowing body code 2014 is retained.

The actual saral_driver_controls adapter removes all four from ownership, makes uplift zero, retains their routing base levels and physical outlet/trunk semantics, and restores fixed heights exactly. The source's relative terrain fields remain unchanged. These sparse physical controls join the complete movable source; this preparation does not stand in for full D47 preparation or terrain growth. The water export's legacy check label depths_exact uses an explicitly coded 1e-12 m arithmetic tolerance for surface-minus-bed; direct reader depth values themselves are preserved exactly.

## SI-167: bounded source allocation repaired with saved passes

The first complete-source pilot hit the existing memory cap while allocating the 120 MiB finest pass-noise coefficient lattice. NumPy raised an ordinary allocation exception, the job exited cleanly after saving its first source tile. This is not a new native/fatal incident. The requested resource limits remain unchanged. The partial tile is byte-identical to the corresponding completed v2 tile; both are retained. Catalogue v24 initially recorded this extra file without a producer binding. Its explicit counterpart binding and a complete v25 re-audit close that catalogue gap.

All 10,029 exact pass starts were already retained and independently reconstructed in v74. Prefix reader v2 consumes those saved values, with the same global pass indices and donors, instead of regenerating the noise lattice. Final source reader v2 changes only that input reader. Every field of all 148,585 prefix witnesses and all seven finished cores (44,800 cells) matches v1 exactly. The revised first export passed at 155.84375 MiB. Its 19 follow-on parts ran serially, stopping on any failure, without automatic retry.

The first complete-blend verifier separately failed because it called a NumPy private header helper unavailable in this runtime. Version 2 uses the public v1 header reader and passed; both versions and receipts are retained. Inspection-only missing-file lookups changed no evidence. No dependency install, cache repair, limit increase or original input edit occurred.

## SI-168: complete northern movable-source arrays

The current physical reader was evaluated at every one of the group's 2,383,909 movable source cells. None intersects current water, break islands, Saral bank/valley priority or a finite reader floor. Registered scaffold/northern shore floors are still applied separately during carry. The four removed water cells remain in their separate fixed source pack.

Twenty bounded exports retain all movable source fields in 96 registered native tiles, including datum-adjusted absolute targets, references, unchanged relative process/ownership fields, explicit native indices and shore minima. The whole-group verifier reloads every tile, proves exact membership with no omissions/duplicates, checks every relative-field byte hash against its pre-carry source, and verifies saved heights/floors and the four fixed controls. No tile boundary is made into an outlet and no local terrain evolution is represented as whole-group growth.

## SI-169: preservation and continuation boundary

Contract v75 records this complete movable-source milestone. Twenty-eight serial jobs pass under unchanged one-CPU / 256 MiB / 120-second / 8 MiB limits; the two ordinary failed jobs are retained, and no new native fault occurred. Catalogue v25 verifies all 618 previous assets unchanged and retains 101 new arrays, for 719 total assets. Source/configuration snapshots, original inputs and failed attempts remain intact; independent backup remains unverified.

Next reuse these source arrays and cached-pass readers for complete driver background/boundary fields and the remaining whole fitting support. Actual D47 preparation, all 51 whole fitting groups, growth/carving and later joins remain. Complete the other system areas' source priorities, catchments, forcing, water ledgers, hydraulics and transfer proof. No visual decision is pending; terrain_adopted and solve_ready remain false. The user's continuous-work direction remains in force.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md'),$audit,$encoding)
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/RUN_CONTROL.md'),"`n`n## 12 October continuation: complete northern movable source`n`nContract v75 / SI-165 through SI-169 binds all 2,383,909 movable source cells in 96 tiles, four fixed-water source cells and the restored full registered raise transition. Twenty-eight jobs pass; two ordinary failures are retained. Reuse source readers v2 with saved exact pass starts to avoid the 120 MiB noise-lattice allocation. Catalogue v25 preserves all 618 prior assets plus 101 new arrays. Full driver background/boundary fields, whole fits, growth/carving and hydrology remain; no visual decision is pending and no job is live.`n",$encoding)
@{contract='v75';successful_jobs=$names.Count;independent_checks=$checks;assets=$pres.assets.Count;maximum_peak_mib=$peak/1MB;movable_cells=$manifest.complete_movable_source_cells}|ConvertTo-Json
