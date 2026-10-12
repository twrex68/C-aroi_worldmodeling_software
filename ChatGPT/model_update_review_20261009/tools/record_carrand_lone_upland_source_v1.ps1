$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
$encoding=[Text.UTF8Encoding]::new($false)
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json}
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;sha256=(Get-FileHash -LiteralPath $f -Algorithm SHA256).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Write-New($p,$v){$f=Join-Path $taskRoot $p;if(Test-Path -LiteralPath $f){throw 'Fresh record required'};[IO.File]::WriteAllText($f,($v|ConvertTo-Json -Depth 100),$encoding)}
$prefix='ChatGPT/world_model/evidence/'
$jobs=@('carrand_lone_upland_support_v1');$controls=[ordered]@{support='carrand_lone_upland_support_v1.work/CARRAND_LONE_UPLAND_SUPPORT_v1.json'}
$errors=[ordered]@{};$cells=0;$maxDistance=0.0;$maxMembership=0.0;$clearance=[double]::PositiveInfinity
foreach($i in 1..3){
    $b='carrand_lone_upland_numeric_'+$i+'_v1';$q='carrand_lone_upland_numeric_verified_'+$i+'_v1';$jobs+=@($b,$q)
    $controls['part_'+$i]=$b+'.work/CARRAND_LONE_UPLAND_NUMERIC_v1.json';$controls['part_'+$i+'_verification']=$q+'.work/CARRAND_LONE_UPLAND_NUMERIC_VERIFIED_v1.json'
    $build=Read-Json ($prefix+$controls['part_'+$i]);$check=Read-Json ($prefix+$controls['part_'+$i+'_verification'])
    $cells+=$build.cells;$maxDistance=[Math]::Max([double]$maxDistance,[double]$build.complete_geometry.maximum_distance_pixels)
    $maxMembership=[Math]::Max([double]$maxMembership,[double]$check.membership_max);$clearance=[Math]::Min([double]$clearance,[double]$check.minimum_complete_lone_clearance_pixels)
    foreach($p in $check.maximum_absolute_errors.PSObject.Properties){$errors[$p.Name]=[Math]::Max([double]$errors[$p.Name],[double]$p.Value)}
}
$peak=0L
foreach($name in $jobs){$r=Read-Json ($prefix+$name+'.json');if(!$r.passed -or $r.accounting.active_processes -ne 0){throw 'Incomplete job'};$peak=[Math]::Max([long]$peak,[long]$r.accounting.reported_peak_job_memory_bytes)}
$evidence=[ordered]@{};$checks=0
foreach($key in $controls.Keys){$p=$prefix+$controls[$key];$r=Read-Json $p;if(!$r.passed -or @($r.checks.PSObject.Properties|Where-Object {!$_.Value}).Count){throw 'Control failed'};$evidence[$key]=Ref $p;if($key -match 'verification'){$checks+=@($r.checks.PSObject.Properties).Count}}
if($checks -ne 45 -or $cells -ne 671854 -or $jobs.Count -ne 7){throw 'Unexpected totals'}
foreach($value in $errors.Values){if($value -ne 0){throw 'Numeric mismatch'}}
$support=Read-Json $evidence.support.path
if($maxMembership -ne $support.eligible_membership_global_max){throw 'Original global normalization maximum not recovered'}
$preservation=Read-Json ($prefix+'carrand_data_preservation_v20.json')
if(!$preservation.passed -or $preservation.summary.prior_assets_checked -ne 584 -or $preservation.summary.matching_existing_binding -ne 588){throw 'Preservation incomplete'}
$contract=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v70.json'
$contract.supersedes=Ref 'ChatGPT/world_model/profiles/carrand_system_contract_v70.json'
$fjordMax=0.0
foreach($i in 1..12){$r=Read-Json $contract.lone_contact_source_preparation.complete_fjord_source_fields.evidence.('part_'+$i).path;$fjordMax=[Math]::Max([double]$fjordMax,[double]$r.water_context.maximum_native_distance_pixels)}
if($contract.lone_contact_source_preparation.complete_fjord_source_fields.maximum_native_water_distance_pixels -ne 298 -or $fjordMax -ne 298.37727795527593){throw 'Metadata correction evidence mismatch'}
$contract.lone_contact_source_preparation.complete_fjord_source_fields.maximum_native_water_distance_pixels=$fjordMax
$contract.status='Complete original lone-upland numerical fields now cover all 671,854 eligible cells after the fjord stage. All 45 independent checks pass with zero measured differences and the original global normalization recovered. Regional/island numerical fields, final source assembly, actual driver preparation/growth/fitting, carving and hydrology remain. Prior arrays and all approved geography are unchanged; one rounded fjord-distance summary is corrected from original full-precision evidence.'
$contract.lone_contact_source_preparation|Add-Member -NotePropertyName complete_lone_upland_source_fields -NotePropertyValue ([ordered]@{
    evidence=$evidence;receipts=@($jobs|ForEach-Object {Ref ($prefix+$_+'.json')})
    initial_eligible_cells=$cells;eligible_classes=$support.eligible_classes;eligible_component_counts=$support.eligible_component_counts
    full_accepted_cluster_cells=$support.accepted_cluster_cells;source_sigma_km=45.0;source_px_km=$support.source_px_km
    complete_initial_lone_upland_numeric_fields=$true;full_raw_grid_eligibility_verified=$true;global_cluster_ids_preserved=$true
    field_and_support_independent_checks=$checks;independent_check_total=$checks;field_maximum_absolute_errors=$errors
    global_eligible_membership_max=$maxMembership;maximum_nearest_lone_distance_pixels=$maxDistance;minimum_independent_context_clearance_pixels=$clearance
    constants=$build.constants;aliases=$build.aliases;lc_k=$build.lc_k
    original_summit_envelope_standing='Uses the original whole-component reference maxima, as C29 topmap does; the fjord summit assignment does not mutate lone_top9. No cropped or newly raised summit normalization is substituted.'
    maximum_successful_reported_peak_memory_mib=$peak/1MB;runtime_faults_this_milestone=0;native_faults_total_unresolved=3
    fjord_summary_correction=[ordered]@{field='complete_fjord_source_fields.maximum_native_water_distance_pixels';old_rounded_value=298;correct_value=$fjordMax;cause='PowerShell Math.Max overload selected integer arithmetic from an integer-zero accumulator. Original per-batch geometry and numerical verification retained full precision.';fix='Explicit double accumulators and operand casts in summary and delivery verification. Historical v70 remains intact; only the current diagnostic field is corrected.';numerical_arrays_changed=$false}
    regional_island_numeric_fields_complete=$false;full_source_assembler_complete=$false;driver_ready=$false;terrain_adopted=$false;hydrology_computed=$false
    scope='Complete original lone-upland source assignment before later island/regional overrides. Retains every eligible cell, global cluster, original reference summit envelope, exact nearest-lone family, global membership/noise normalization and previous contact witnesses. Remaining source and terrain operations are not claimed complete.'
})
$contract.data_retention.previous_audit=$contract.data_retention.audit;$contract.data_retention.audit=Ref ($prefix+'carrand_data_preservation_v20.json')
$contract.next_work[0]='Complete regional and island numerical source fields in original C29 order using the retained whole-source membership and all current raw/fjord/lone-upland prefixes. Then apply source-pass donor inheritance, final family blending, stamp-base rise and current datum carry, including the four approved northern fixed-water controls. Complete D47 numerical preparation and all 51 fitting groups before actual growth/carving. Retain the actual ceiling guard and avoid crop-created outlets.'
$contract.next_work[-1]='Use catalogue v20 for preservation: all 584 prior assets unchanged, four new arrays, 588 total. Three native incidents remain undiagnosed; this milestone had no native fault or worker failure. Keep pinned source manifests, early fault logging and unchanged serial limits. Use explicit floating-point types for diagnostic reductions. Independent backup remains unverified.'
Write-New 'ChatGPT/world_model/profiles/carrand_system_contract_v71.json' $contract
$status='**Current Saral integration:** [Contract v71](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v71.json>) completes numerical lone-upland fields for all 671,854 eligible cells; 45 independent checks pass with zero differences. Regional/island fields, final source assembly, numerical driver preparation, whole-group fitting and actual growth/carving remain. All 584 previous assets are unchanged (588 catalogued). No visual decision is pending.'
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md')){
    $p=Join-Path $taskRoot ('ChatGPT/world_model/'+$name);$text=[IO.File]::ReadAllText($p)
    if([regex]::Matches($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*').Count -ne 1){throw 'Status marker mismatch'}
    $text=[regex]::Replace($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',$status)
    $text=[regex]::Replace($text,'(?m)^\*\*Data preservation:\*\*[^\r\n]*',{param($m)$m.Value.Replace('integrity catalogue v19','integrity catalogue v20').Replace('/evidence/carrand_data_preservation_v19.json','/evidence/carrand_data_preservation_v20.json')})
    if($name -eq 'HANDOFF_CARRAND_PILOT.md'){$text=[regex]::Replace($text,'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*','**Runtime follow-up:** Three native access violations remain undiagnosed; the explicit bounded recovery is retained in v70 / SI-146. This lone-upland milestone had no native fault or worker failure. All seven bounded jobs pass. Keep pinned source manifests, early fault logging and stop/preserve on another native fault. Contract v71 and SI-148 through SI-150 document the new numerical fields and a full-precision diagnostic-summary correction.')}
    [IO.File]::WriteAllText($p,$text,$encoding)
}
$audit=@'


## SI-148: complete lone-upland numerical source fields

The original 66 accepted global clusters contain 1,923,671 cells. Applying the actual source eligibility after fjord assignment leaves 671,854 lone-upland cells: 58,999 class 6 and 612,855 class 12. One sparse support array retains every native cell and original global candidate ID. Three numerical parts (250,000, 250,000 and 171,854 cells) retain all ten varying fields, including source shape/erodibility/start, group/mean/peak, family, membership, original summit envelope and nearest-lone donor. Constant initiation area is 12 km2, diffusion multiplier 1, upland type 2; ceiling aliases peak. Source lc_k is 3.

The actual C29 equations run with the retained 45 km membership smoothing, original 80 km range bridges, 60 km maximum-filter summit support and 20 km envelope smoothing. The topmap uses original whole-component reference peaks: the earlier fjord target assignment does not mutate lone_top9. Source ordering is preserved. The complete eligible global membership maximum is independently recovered exactly: 0.9481112957000732. The farthest nearest-lone query is 57.55866572463264 native pixels, with every context proven complete. Prior contact fields replay exactly.

Independent verification scans the original whole class/lake/protection/district grids, reconstructs every eligible cell and original group, derives whole-component peaks from the original reference array, and evaluates geometry on differently sized 96-cell tiles using packed original class planes. Every nearest-lone donor/family, membership value and summit envelope matches exactly. Separately written equations and direct-coordinate native noise reproduce every numerical field with zero measured error. All 45 checks pass across the three parts; the minimum independent omitted-context clearance is 87.43810853718503 pixels. Seven serial bounded jobs pass without any worker failure or new native incident.

## SI-149: diagnostic precision correction

An inspection of the numerical geometry exposed a reporting-only bug in the v70 PowerShell summary and its matching delivery reduction. An integer-zero accumulator made Math.Max select integer arithmetic, rounding the reported maximum fjord water distance to 298 pixels. The original immutable batch records hold the true maximum, 298.37727795527593 pixels. The numerical producer, proof contexts and independent verifier used those original floating-point values and are unchanged.

Contract v71 corrects only that current diagnostic field; v70 and the original summary code/receipt remain historical evidence. New reductions explicitly cast both arguments to double, and the delivery independently checks the fractional result. A draft console-only lone summary was caught for the same reason before being saved; its correct global maximum and distance are reported in SI-148. A console-only job-list inspection also caught an inline string/array precedence error; it created no files or jobs, and separate scalar strings corrected it. No numerical output, approved geography, solver parameter or source equation changed.

## SI-150: lone-upland checkpoint and continuation

All seven bounded jobs are terminal, passing and retain the one-CPU/256 MiB/120-second/8 MiB/one-attempt policy. Maximum reported private commitment is 208.578125 MiB. No runtime installation or resource limit changed. The three earlier native faults remain unresolved, with their preserved recovery evidence and stop-on-fault policy.

Catalogue v20 confirms all 584 previous assets unchanged and four new arrays (one support and three numerical parts): 588 assets / 451,485,617 bytes, comprising 438 NPY/NPZ containers, 84 checkpoint blobs and 66 plates. Both original input hashes and immutable source/configuration snapshots remain intact. This is local integrity verification, not a verified independent backup.

Contract v71 retains all prior rulings and evidence except the explicit one-field diagnostic correction above. Next complete original regional and island numerical passes, exact source-pass inheritance, final family blend, stamp-base rise and current datum/fixed-water carry. Actual D47 numerical preparation, 51-group fitting, terrain growth/carving, final joins and hydrology remain. No visual decision is pending; terrain adoption and solve_ready remain false, and the goal remains active.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md'),$audit,$encoding)
$run=@'


## 12 October continuation: complete lone-upland source fields

Contract v71 / SI-148 through SI-150 binds all 671,854 eligible lone-upland cells and all original numerical fields. Seven bounded jobs and 45 independent checks pass; all measured differences are zero and the global normalization maximum is recovered. No new native fault occurred. Catalogue v20 verifies all 584 previous assets unchanged and four new arrays (588 total). The v70 rounded maximum-distance diagnostic is corrected from original fractional evidence; no numerical array changed. Continue regional/island numerical source, final source assembly/current fixed-water carry, D47 preparation, whole fitting groups and actual terrain growth/carving. No job is live and no visual decision is pending.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/RUN_CONTROL.md'),$run,$encoding)
@{contract='v71';successful_jobs=$jobs.Count;independent_checks=$checks;assets=$preservation.assets.Count;peak_mib=$peak/1MB;fjord_corrected_distance=$fjordMax}|ConvertTo-Json
