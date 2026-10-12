$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
$encoding=[Text.UTF8Encoding]::new($false)
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json}
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;sha256=(Get-FileHash -LiteralPath $f -Algorithm SHA256).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Write-New($p,$v){$f=Join-Path $taskRoot $p;if(Test-Path -LiteralPath $f){throw 'Fresh record required'};[IO.File]::WriteAllText($f,($v|ConvertTo-Json -Depth 100),$encoding)}
$prefix='ChatGPT/world_model/evidence/'
$jobs=@('carrand_margin_support_v1','carrand_margin_donors_v1','carrand_margin_donors_verified_v1','carrand_margin_fields_1_v1','carrand_margin_fields_2_v1','carrand_margin_fields_verified_v1','carrand_hole_fields_v1','carrand_hole_fields_verified_v1')
$controls=[ordered]@{
    support='carrand_margin_support_v1.work/CARRAND_MARGIN_SUPPORT_v1.json'
    donors='carrand_margin_donors_v1.work/CARRAND_MARGIN_DONORS_v1.json'
    donor_verification='carrand_margin_donors_verified_v1.work/CARRAND_MARGIN_DONORS_VERIFIED_v1.json'
    margin_1='carrand_margin_fields_1_v1.work/CARRAND_MARGIN_FIELDS_v1.json'
    margin_2='carrand_margin_fields_2_v1.work/CARRAND_MARGIN_FIELDS_v1.json'
    margin_verification='carrand_margin_fields_verified_v1.work/CARRAND_MARGIN_FIELDS_VERIFIED_v1.json'
    holes='carrand_hole_fields_v1.work/CARRAND_HOLE_FIELDS_v1.json'
    hole_verification='carrand_hole_fields_verified_v1.work/CARRAND_HOLE_FIELDS_VERIFIED_v1.json'
}
foreach($kind in @('seed','margin','start','warp_y','warp_x')){
    $jobs+='carrand_margin_texture_'+$kind+'_v1'
    $jobs+='carrand_margin_texture_verified_'+$kind+'_v1'
    $controls['texture_'+$kind]='carrand_margin_texture_'+$kind+'_v1.work/CARRAND_MARGIN_TEXTURE_v1.json'
    $controls['texture_verification_'+$kind]='carrand_margin_texture_verified_'+$kind+'_v1.work/CARRAND_MARGIN_TEXTURE_VERIFIED_v1.json'
}
$peak=0
foreach($name in $jobs){
    $r=Read-Json ($prefix+$name+'.json')
    if(!$r.passed -or $r.accounting.active_processes -ne 0 -or $r.exit_code -ne 0){throw 'Incomplete job'}
    $peak=[Math]::Max($peak,$r.accounting.reported_peak_job_memory_bytes)
}
$evidence=[ordered]@{};$checks=0
foreach($key in $controls.Keys){
    $p=$prefix+$controls[$key];$r=Read-Json $p
    if(!$r.passed -or @($r.checks.PSObject.Properties|Where-Object {!$_.Value}).Count){throw 'Failed source control'}
    $evidence[$key]=Ref $p
    if($key -match 'verification'){$checks+=@($r.checks.PSObject.Properties).Count}
}
if($checks -ne 44 -or $jobs.Count -ne 18){throw 'Unexpected verification/execution count'}
$preservation=Read-Json ($prefix+'carrand_data_preservation_v16.json')
if(!$preservation.passed -or $preservation.summary.prior_assets_checked -ne 542 -or $preservation.summary.matching_existing_binding -ne 552){throw 'Preservation incomplete'}
$carrySource='ChatGPT/model_update_review_20261009/tools/carrand_source_support_v2.py'
$sealSource='ChatGPT/model_update_review_20261009/tools/carrand_receiving_seals_v3.py'
$contract=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v66.json'
$contract.supersedes=Ref 'ChatGPT/world_model/profiles/carrand_system_contract_v66.json'
$contract.status='Complete C29 ordinary-margin and enclosed-hole source prefixes are retained: 698,576 margin/hole cells, original whole-sheet donor/noise fields, 11,756 filled holes and the exact adjacent range uplift patch. All 44 independent checks pass. Later upland/source-pass precedence, final blending/base rise and current carry still need complete numeric fields; actual prepared driver, growth and carving remain. No approved geography changed.'
$contract.lone_contact_source_preparation|Add-Member -NotePropertyName complete_margin_hole_source_prefix -NotePropertyValue ([ordered]@{
    evidence=$evidence;receipts=@($jobs|ForEach-Object {Ref ($prefix+$_+'.json')})
    margin_and_hole_cells=698576;ordinary_margin_cells=686820;enclosed_hole_cells=11756
    range_boundary_cells=49905;ambiguous_nearest_cells=935
    original_edt_verified_cells=693262;exhaustive_remote_verified_cells=5314
    original_edt_minimum_omitted_clearance_km=5.528975970203923
    maximum_original_nearest_range_distance_km=4146.870623219924
    hinterland_cells=123892;ordinary_zero_u_cells_before_later_overrides=14820
    range_funnel_zone_cells=162694;range_u_values_changed=102875;maximum_range_u_shape_raise=0.7858924865722656
    hole_producer_halo_cells=64;hole_verifier_halo_cells=80
    donor_checks=10;texture_checks=12;margin_checks=11;hole_checks=11;independent_check_total=44
    source_noise_verification_absolute_tolerance=0.000002;warp_values_exact=$true
    prior_saral_margin_fields_exact=$true;all_hole_and_range_patch_values_exact=$true
    all_hole_u_positive=$true;range_funnel_only_raises=$true
    ordinary_margin_source_complete=$true;enclosed_hole_source_smoothing_complete=$true
    maximum_successful_reported_peak_memory_mib=$peak/1MB
    runtime_faults_this_milestone=0;failed_jobs_this_milestone=0
    source_tail_inspection=[ordered]@{
        datum_carry=(Ref $carrySource);receiving_seals=(Ref $sealSource)
        finding='rebase_stage_c moves absolute height targets and adds carry markers; it leaves u_shape, protect and lem_extra unchanged. attach_source adds receiving-only release/provenance fields and leaves native protection unchanged. This is code inspection, not an expanded numeric carry proof.'
    }
    expanded_source_fields_complete=$false;actual_prepared_domain_closed=$false;driver_ready=$false;terrain_adopted=$false
    scope='Original source prefix before later upland/source-pass overrides and final blending/base/datum carry. Remote nearest-range distances are inherited source assignments, not physical connections. Range patch deltas are dimensionless u_shape, not metres. Existing complete range/source-support evidence remains applicable; no crop-local normalization or replacement outlets.'
})
$contract.data_retention.previous_audit=$contract.data_retention.audit
$contract.data_retention.audit=Ref ($prefix+'carrand_data_preservation_v16.json')
$contract.next_work[0]='Use complete_margin_hole_source_prefix with complete_range_source_prefix and full_source_group_support. Reconcile the 14,820 zero-u ordinary-margin cells with exact positive uplands/source-pass overrides to close initial source positivity; datum carry and receiving-seal attachment do not change u/protect/lem_extra by inspected source. Then complete expanded lone/hill/fjord/region/island numeric fields, source-pass donor inheritance, family blend, stamp-base rise and current water/datum carry. Close actual prepared growth/fitting groups before D47. Retain whole groups/global statistics and the 38 source-pass start/ceiling dependencies; do not introduce crop outlets.'
$contract.next_work[-1]='Before delivery compare retained assets with catalogue v16. All 542 prior assets are unchanged; 552 assets match producer/prior bindings, including ten new margin/hole arrays. Preserve all failed/superseded evidence and immutable source/configuration snapshots. No runtime fault or job failure occurred in this milestone; earlier native faults remain undiagnosed. Independent backup remains unverified. Continue unchanged serial resource limits.'
Write-New 'ChatGPT/world_model/profiles/carrand_system_contract_v67.json' $contract
$status='**Current Saral integration:** [Contract v67](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v67.json>) retains complete ordinary-margin and enclosed-gap source fields for 698,576 cells, plus the adjacent range smoothing. All 44 independent checks pass, including exact Saral replay. Reconcile 14,820 zero-u margin cells with later overrides, then finish expanded source, actual growth and carving. All 542 previous assets are unchanged (552 catalogued). No visual decision is pending.'
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md')){
    $p=Join-Path $taskRoot ('ChatGPT/world_model/'+$name);$text=[IO.File]::ReadAllText($p)
    if([regex]::Matches($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*').Count -ne 1){throw 'Status marker mismatch'}
    $text=[regex]::Replace($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',$status)
    $text=[regex]::Replace($text,'(?m)^\*\*Data preservation:\*\*[^\r\n]*',{param($m)$m.Value.Replace('integrity catalogue v15','integrity catalogue v16').Replace('/evidence/carrand_data_preservation_v15.json','/evidence/carrand_data_preservation_v16.json')})
    if($name -eq 'HANDOFF_CARRAND_PILOT.md'){
        $text=[regex]::Replace($text,'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*','**Runtime follow-up:** The two earlier native access violations remain undiagnosed and their evidence is retained. Fresh bounded probe v2 and the explicit range continuation passed. All 18 margin/gap jobs passed without a native fault or allocation failure under unchanged limits. Keep early fault logging and stop/preserve evidence on another native fault. See audit SI-125 onward and contracts v66-v67.')
    }
    [IO.File]::WriteAllText($p,$text,$encoding)
}
$audit=@'


## SI-130: complete margin support and exact nearest-range donors

The source margin predicate is now evaluated over the entire native LP grid, using the original protection bits, class and lake masks plus the exact accepted holes. It contains 686,820 ordinary-margin cells and 11,756 enclosed-hole cells: 698,576 total. The global range boundary contains 49,905 cells. Sparse native indices preserve the original membership; computational 128-cell tiles do not redefine source regions.

Nearest-range donors preserve the original whole-sheet metric and tie order. The 935 ambiguous nearest cases use the original EDT on rectangles whose omitted boundary is strictly farther away. Independent verification compares 693,262 cells with original raw-range EDT crops (minimum omitted-distance clearance 5.52898 km), then exhaustively compares the remaining 5,314 remote cells against every range boundary cell. Every ambiguous case is inside the EDT proof; all remote minima are unique. Every copied donor field is checked against the complete range prefix. Ten independent checks pass.

The maximum original donor distance is 4,146.870623 km, occurring in remote enclosed-gap source assignments. It is retained as inherited source behavior, not interpreted as a physical mountain connection. Later upland precedence remains authoritative. No local nearest replacement or new outlet is introduced.

## SI-131: complete margin textures and numeric fields

Five sparse arrays retain the original seed noise, margin modulation, start noise and both family-warp axes for all 698,576 source cells. They use the original whole-sheet random stream, coefficients and global normalization. Independent direct-coordinate interpolation checks every noise sample within 2e-6 absolute tolerance; independent original rectangular warp sampling checks every warp value and its global moments exactly. Twelve independent texture checks pass. A read-only reference to the absent margin-noise v1 control was corrected to the retained v2 control; no source or prior data changed.

Two bounded numeric partitions then evaluate the original C29 margin arithmetic with certified global donors, whole-range centroids, the frozen terrain district gate and the verified textures. An independently expressed all-cell calculation passes 11 checks. Every saved field matches exactly, as do all prior Saral ordinary-margin fields. There are 123,892 hinterland cells and 14,820 ordinary-margin cells with zero initial uplift. The latter must be reconciled with later positive-upland/source-pass precedence before closing the initial erosion domain; they are not automatically missing terrain.

## SI-132: enclosed-gap fill and nearby range smoothing

The actual C29 enclosed-hole arithmetic is evaluated with 64 cells of source context: the 40-cell smoothing radius plus the 24-cell hole-distance influence. Only four nearest-donor array expressions are redirected to their certified global values, allowing distant donors without allocating their full rectangles. All 11,756 accepted holes receive finite positive uplift. The adjacent range influence contains 162,694 cells; 102,875 uplift-shape values change, and all changes are raises. The maximum increase is 0.7858924866 in dimensionless u_shape, not metres. Only the original write masks are retained in the sparse patch.

Independent verification rebuilds every range-zone membership bit directly from raw classes and packed holes in 47-row strips. It re-expresses the arithmetic with separable Gaussian filters and a larger 80-cell context. Every saved range value and all five changed hole fields match exactly; 11 checks pass. Starts and family assignments retain their previous prefix values. Later upland/source-pass overrides, final blending, stamp-base rise and approved datum carry remain separate work.

## SI-133: preserved checkpoint and next source-domain proof

All 18 bounded jobs passed, with zero active processes and no native fault or allocation refusal in this milestone. They retain the unchanged one CPU / 256 MiB / 120 seconds / 8 MiB / one-attempt policy. The independent checks total 44. Earlier runtime incidents and failed evidence remain untouched; their root cause is still unknown. Read-only helper-path lookups that found no file were resolved through the actual import/file inventory; no missing helper was synthesized.

Catalogue v16 verifies all 542 previous assets unchanged and binds ten new arrays: margin membership, donors, five textures, two numeric margin partitions and the hole/range patch. It covers 552 assets / 320,562,153 bytes, including 402 NPY/NPZ containers, 84 checkpoint blobs and 66 plates. Both original input hashes match. This is local preservation and integrity verification, not independent backup.

Source-tail inspection confirms that family blending changes acc/dm/k/starts and stamp-base rise changes absolute heights, but neither changes u_shape. The current datum-carry adapter likewise leaves u_shape, protect and lem_extra unchanged; the receiving-seal adapter adds its separate receiving-only mask and provenance without releasing native erosion protection. These are inspected code properties, not a completed expanded carry execution. They permit the next proof to combine actual margin positivity with the exact upland/pass membership instead of retaining every margin as possibly positive.

Contract v67 preserves all previously approved geography and source findings. Next close initial source positivity, complete the remaining expanded numeric source passes and actual driver preparation/growth/fitting, then integrate the receiving carve and verify downstream terrain and hydraulics. No review plate or author decision is needed at this source milestone. solve_ready remains false and the continuous-work goal remains active.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md'),$audit,$encoding)
$run=@'


## 12 October continuation: complete margin and enclosed-gap source

Contract v67 / audit SI-130 through SI-133 retains 698,576 margin/gap source cells, complete original donors/textures and the exact enclosed-gap/range smoothing patch. All 44 independent checks pass; all 18 serial bounded jobs are terminal and passed without a new runtime incident. Catalogue v16 verifies 542 prior assets unchanged and ten new arrays (552 total). No visual decision is pending. Continue initial source-positivity closure using the measured 14,820 raw margin zeros and exact later upland/pass precedence, then remaining complete numeric source and actual driver/growth/carving. Current datum carry leaves source u/protect/lem_extra unchanged by code inspection; expanded numerical carry still remains.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/RUN_CONTROL.md'),$run,$encoding)
@{contract='v67';successful_jobs=$jobs.Count;independent_checks=$checks;assets=$preservation.assets.Count;peak_mib=$peak/1MB}|ConvertTo-Json
