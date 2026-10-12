$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
$encoding=[Text.UTF8Encoding]::new($false)
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json}
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;sha256=(Get-FileHash -LiteralPath $f -Algorithm SHA256).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Write-New($p,$v){$f=Join-Path $taskRoot $p;if(Test-Path -LiteralPath $f){throw 'Fresh record required'};[IO.File]::WriteAllText($f,($v|ConvertTo-Json -Depth 100),$encoding)}
$prefix='ChatGPT/world_model/evidence/'
$jobs=@('carrand_raw_stamps_v1','carrand_raw_stamps_verified_v1','carrand_raw_stamp_families_v1','carrand_raw_stamp_families_verified_v1','carrand_raw_stamp_texture_seed_v1','carrand_raw_stamp_texture_fabric_v1','carrand_raw_stamp_texture_verified_seed_v1','carrand_raw_stamp_texture_verified_fabric_v1','carrand_raw_stamp_prefix_1_v2','carrand_raw_stamp_prefix_2_v2','carrand_raw_stamp_prefix_3_v2','carrand_raw_stamp_prefix_4_v2','carrand_raw_stamp_prefix_verified_v1')
$failed=@('carrand_raw_stamp_prefix_1_v1')
$controls=[ordered]@{
    components='carrand_raw_stamps_v1.work/CARRAND_RAW_STAMPS_v1.json'
    components_verification='carrand_raw_stamps_verified_v1.work/CARRAND_RAW_STAMPS_VERIFIED_v1.json'
    families='carrand_raw_stamp_families_v1.work/CARRAND_RAW_STAMP_FAMILIES_v1.json'
    families_verification='carrand_raw_stamp_families_verified_v1.work/CARRAND_RAW_STAMP_FAMILIES_VERIFIED_v1.json'
    seed='carrand_raw_stamp_texture_seed_v1.work/CARRAND_RAW_STAMP_TEXTURE_v1.json'
    fabric='carrand_raw_stamp_texture_fabric_v1.work/CARRAND_RAW_STAMP_TEXTURE_v1.json'
    seed_verification='carrand_raw_stamp_texture_verified_seed_v1.work/CARRAND_RAW_STAMP_TEXTURE_VERIFIED_v1.json'
    fabric_verification='carrand_raw_stamp_texture_verified_fabric_v1.work/CARRAND_RAW_STAMP_TEXTURE_VERIFIED_v1.json'
    part_1='carrand_raw_stamp_prefix_1_v2.work/CARRAND_RAW_STAMP_PREFIX_v1.json'
    part_2='carrand_raw_stamp_prefix_2_v2.work/CARRAND_RAW_STAMP_PREFIX_v1.json'
    part_3='carrand_raw_stamp_prefix_3_v2.work/CARRAND_RAW_STAMP_PREFIX_v1.json'
    part_4='carrand_raw_stamp_prefix_4_v2.work/CARRAND_RAW_STAMP_PREFIX_v1.json'
    fields_verification='carrand_raw_stamp_prefix_verified_v1.work/CARRAND_RAW_STAMP_PREFIX_VERIFIED_v1.json'
}
$peak=0
foreach($name in $jobs){$r=Read-Json ($prefix+$name+'.json');if(!$r.passed -or $r.accounting.active_processes -ne 0){throw 'Incomplete job'};$peak=[Math]::Max($peak,$r.accounting.reported_peak_job_memory_bytes)}
foreach($name in $failed){$r=Read-Json ($prefix+$name+'.json');if($r.passed -or $r.accounting.active_processes -ne 0 -or $r.result.error -notlike '*NoneType*'){throw 'Failure receipt mismatch'}}
$evidence=[ordered]@{};$checks=0
foreach($key in $controls.Keys){$p=$prefix+$controls[$key];$r=Read-Json $p;if(!$r.passed -or @($r.checks.PSObject.Properties|Where-Object {!$_.Value}).Count){throw 'Control failed'};$evidence[$key]=Ref $p;if($key -match 'verification'){$checks+=@($r.checks.PSObject.Properties).Count}}
if($checks -ne 59){throw 'Unexpected independent check count'}
$preservation=Read-Json ($prefix+'carrand_data_preservation_v18.json')
if(!$preservation.passed -or $preservation.summary.prior_assets_checked -ne 557 -or $preservation.summary.matching_existing_binding -ne 566){throw 'Preservation incomplete'}
$raw=Read-Json $evidence.components.path;$family=Read-Json $evidence.families.path;$fields=Read-Json $evidence.fields_verification.path
$contract=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v68.json'
$contract.supersedes=Ref 'ChatGPT/world_model/profiles/carrand_system_contract_v68.json'
$contract.status='Complete raw lone/hill source prefixes now cover all 1,349,448 class-5/6 cells, with exact whole-component extrema, original range families, global textures, protected fields and starts/ceilings. All 59 independent checks pass. Expanded regional/upland overrides, final source assembly, numeric driver preparation, whole-group fitting and actual growth/carving remain. Approved geography and prior arrays are unchanged.'
$contract.lone_contact_source_preparation|Add-Member -NotePropertyName complete_raw_lone_hill_prefix -NotePropertyValue ([ordered]@{
    evidence=$evidence;receipts=@($jobs|ForEach-Object {Ref ($prefix+$_+'.json')});retained_failures=@($failed|ForEach-Object {Ref ($prefix+$_+'.json')})
    retained_invalid_profiles=@(1..4|ForEach-Object {Ref ('ChatGPT/world_model/profiles/carrand_raw_stamp_prefix_'+$_+'_v1.json')})
    raw_lone_components=252;raw_lone_cells=862505;raw_hill_components=2223;raw_hill_cells=486943
    all_raw_cells=1349448;protected_lone_cells=50;protected_hill_cells=2080
    near_range_family_cells=$family.near_range_cells;fallback_family_cells=$family.fallback_cells;original_EDT_ties_resolved=$family.ambiguous_cells
    complete_source_component_records=$true;complete_raw_numeric_prefix=$true;global_seed_and_fabric_preserved=$true
    component_checks=14;family_checks=8;texture_checks=6;field_checks=31;independent_check_total=59
    raw_field_maximum_absolute_errors=$fields.maximum_absolute_errors;raw_field_ranges=$fields.field_min_max
    raw_source_diagnostics=$fields.diagnostics
    ceiling_diagnostic_standing='290 unprotected raw cells begin above their raw ceilings, including two negative raw ceilings. These are original global source-stage values, not identified final Carrand defects. Recheck after upland/source overrides; retain the actual D47 max(ceiling,z_start+1) numeric guard, without lowering starts or altering geography.'
    maximum_successful_reported_peak_memory_mib=$peak/1MB;runtime_faults_this_milestone=0
    configuration_repair='An inline PowerShell slice expression used insufficient parentheses around multiplication before an array comma, producing four null profiles. The first worker stopped before any numerical output; no other v1 batch was launched. All null files and the failed receipt remain. configure_carrand_raw_stamp_prefix_v2.ps1 uses separate scalar bounds, terminating errors and explicit profile checks. Four fresh v2 batches passed without a source-equation change.'
    expanded_upland_numeric_fields_complete=$false;full_source_assembler_complete=$false;driver_ready=$false;terrain_adopted=$false;hydrology_computed=$false
    scope='Complete LP raw class-5/6 source stage only. This removes missing global component/family/raw-field dependencies without cropping statistics or changing approved geography. Regional/fjord/lone/island overrides, source passes, final blend/base rise and current datum carry, fixed-water serialization, actual growth and 51-group fitting remain.'
})
$contract.data_retention.previous_audit=$contract.data_retention.audit
$contract.data_retention.audit=Ref ($prefix+'carrand_data_preservation_v18.json')
$contract.next_work[0]='Use complete_raw_lone_hill_prefix together with the verified complete range and margin/hole fields: all raw source stamps are now numerical. Build expanded fjord/lone-upland/region/island fields using the retained whole-source labels/statistics; apply exact source-pass donor inheritance, family blend, stamp-base rise and current datum carry. Serialize the four approved northern water controls into the actual source assembler. Complete D47 numeric preparation and all 51 fitting groups before growth, retaining boundary references and avoiding crop-created outlets. Reconcile the 290 raw stamp start/ceiling cases after later overrides, alongside the earlier 38 source-pass dependencies; retain max(ceiling,z_start+1).'
$contract.next_work[-1]='Before delivery compare all retained assets with catalogue v18. All 557 prior assets are unchanged and nine new arrays are bound (566 total). Preserve the failed null-profile attempt and all four invalid draft profiles beside the corrected v2 configurations and passed batches. No new native fault occurred; earlier native incidents remain undiagnosed. Keep unchanged serial limits and all source/config snapshots. Independent backup remains unverified.'
Write-New 'ChatGPT/world_model/profiles/carrand_system_contract_v69.json' $contract
$status='**Current Saral integration:** [Contract v69](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v69.json>) completes raw mountain/hill fields for all 1,349,448 class-5/6 cells; 59 independent checks pass. Expanded upland/source assembly, numeric driver preparation, whole-group fitting and actual growth/carving remain. All 557 previous assets are unchanged (566 catalogued). No visual decision is pending.'
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md')){
    $p=Join-Path $taskRoot ('ChatGPT/world_model/'+$name);$text=[IO.File]::ReadAllText($p)
    if([regex]::Matches($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*').Count -ne 1){throw 'Status marker mismatch'}
    $text=[regex]::Replace($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',$status)
    $text=[regex]::Replace($text,'(?m)^\*\*Data preservation:\*\*[^\r\n]*',{param($m)$m.Value.Replace('integrity catalogue v17','integrity catalogue v18').Replace('/evidence/carrand_data_preservation_v17.json','/evidence/carrand_data_preservation_v18.json')})
    if($name -eq 'HANDOFF_CARRAND_PILOT.md'){$text=[regex]::Replace($text,'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*','**Runtime follow-up:** The two earlier native access violations remain undiagnosed. This raw-source milestone had no native fault. Thirteen bounded jobs passed; one null-profile worker failure is retained beside the corrected v2 profiles. Keep early fault logging and stop/preserve evidence on another native fault. Audit SI-138 through SI-142 and contract v69 record the full source and configuration findings.')}
    [IO.File]::WriteAllText($p,$text,$encoding)
}
$audit=@'


## SI-138: complete raw mountain and hill components

The earlier source-context registry contains whole-source totals but filtered feature records (158 of 252 lone stamps, 1,023 of 2,223 hill stamps). Those filtered records must not become a global numerical source table. A new streamed export retains every class-5/6 cell and all 2,475 complete component records, without changing the original eight-neighbour labeling order or statistics. Totals are 862,505 lone cells and 486,943 hill cells. Protection retains 50 and 2,080 cells respectively. Every previously saved regional record matches exactly.

Independent verification separately streams original class/lake/protection inputs and compares every saved cell and flag. Every full component is then labeled monolithically within its original bounding box plus a one-cell halo containing all same-class neighbours. This proves connectedness and excludes a truncated or split neighbour. Original z13/reference arrays independently reproduce every extrema, bbox, first-cell ordering and coordinate sum. All 14 component checks pass. Maximum proof rectangles are 42,924 cells for lones and 13,000 for hills.

## SI-139: original range-family inheritance over all raw stamps

All 1,349,448 raw cells now have their original family and structural coherence. A complete global range-boundary search identifies nearest donors; 139 near ties are resolved by the original EDT rule. 448,140 cells inherit a range family within 400 km; 901,308 use the original unwarped frozen-district fallback. The terrain district loader agrees with its frozen source. Both previous contact-family windows match exactly at all raw stamp cells.

The independent verifier reconstructs the actual raw class-4 family raster from original class and range-owner streams, then runs original EDTs with a complete 400 km halo. Every donor, distance, family and fallback matches, including all ties. This uses whole range cells independently of the producer's boundary/KD-tree search. Membership, component labels, protection and coherence also match. Eight checks pass.

## SI-140: complete raw numerical fields and ceiling diagnostics

Original seed and fabric values are sampled over the entire raw stamp membership using the existing native coordinates, seed keys and verified global moments. Every prior texture witness is replayed. Separate direct-coordinate interpolation independently checks all 1,349,448 samples in each field; six checks pass at the pre-existing 2e-6 comparison tolerance (fabric maximum difference 5.960464477539063e-08). No crop normalization or reseeding is introduced.

Four bounded batches evaluate the actual C29 stamp, fabric, protection and start equations, with original whole-component extrema, family parameters and ceilings. The original extrema reductions are float32, confirmed at runtime. The independent field verifier recomputes complete-component extrema directly from original height/reference arrays and reconstructs the formulas separately. Every saved uplift-shape, erodibility multiplier, initiation-area threshold, diffusion multiplier, starting height and ceiling matches bit-for-bit; all metadata matches. All 31 field checks pass. Across this milestone, 59 independent checks pass.

The global raw diagnostic finds 290 unprotected starting heights above raw ceilings, including two unprotected negative raw ceilings. These reproduce the inherited source exactly. They are not a claim that 290 final Carrand cells are defective, because regional/upland overrides and datum carry have not yet run over this expanded support. Retain these raw arrays; trace surviving cases after later source operations and preserve the actual D47 guard max(ceiling,z_start+1). Do not lower starting elevations to their raw ceilings. The earlier 38 source-pass dependencies remain separate.

## SI-141: retained configuration failure and explicit repair

An inline PowerShell profile constructor wrote four null draft profiles after an array-comma/multiplication precedence error (System.Object[] has no op_Multiply). The first v1 worker failed with NoneType not subscriptable while reading the null configuration, before any numerical payload was produced. The serial sequence stopped; v1 parts 2-4 were never launched. All four null profiles, the source/config snapshot and the first failed receipt are retained.

The explicit new constructor configure_carrand_raw_stamp_prefix_v2.ps1 uses separate scalar start/stop calculations, terminating PowerShell errors, and profile shape/input-count checks. Four new v2 profiles ran successfully with the same numerical source and unchanged limits. No automatic retry, source equation alteration or array overwrite occurred. A read-only attempt to inspect the installed SciPy source was denied by the sandbox; the bounded producer instead established the actual reduction dtype through the installed API. This caused no input change or incomplete verification.

## SI-142: preservation and continuation after complete raw stamps

Thirteen numerical jobs passed and one configuration failure is preserved. All fourteen have zero active processes; maximum successful reported private commitment is about 221.03 MiB under the unchanged 256 MiB bound. Each job retained the one-CPU, 120-second, 8 MiB-output, single-attempt policy. There was no native fault in this milestone. The two older native faults remain undiagnosed.

Catalogue v18 verifies all 557 previous assets unchanged and binds nine new arrays: two complete component/member tables, one family table, two global texture fields and four raw numerical batches. It covers 566 assets / 354,814,810 bytes (416 NPY/NPZ containers, 84 checkpoint blobs and 66 plates), with both original input hashes unchanged. This proves local integrity, not an independent backup.

Contract v69 keeps all earlier approvals and evidence. Complete raw class-4, class-5/6 and margin/hole source fields are now retained. Continue expanded fjord/lone-upland/region/island numerical fields, exact pass-donor inheritance, final family blending/base rise/current datum carry, and serialization of the four approved northern water controls. Then complete D47 numerical preparation and all 51 whole fitting groups, actual growth, receiving carving, final joins and hydraulic prerequisites. No visual decision is pending; terrain adoption and solve_ready remain false; the goal is active.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md'),$audit,$encoding)
$run=@'


## 12 October continuation: complete raw lone/hill source fields

Contract v69 / audit SI-138 through SI-142: every raw class-5/6 cell now has complete whole-component statistics and numerical prefix fields (1,349,448 cells; 252 lone and 2,223 hill components). Fifty-nine independent checks pass. Thirteen bounded jobs succeeded; one null-profile failure is preserved with its four draft profiles and corrected v2 configurations. Catalogue v18 verifies all 557 previous assets unchanged and nine new arrays (566 total). Record 290 inherited raw start/ceiling cases for reconciliation after later overrides, retaining the actual D47 ceiling guard. Next: expanded upland/source assembly and current fixed-water controls, numerical driver preparation and whole-group fitting, then growth/carving. No job is live and no visual decision is pending.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/RUN_CONTROL.md'),$run,$encoding)
@{contract='v69';successful_jobs=$jobs.Count;retained_failures=$failed.Count;independent_checks=$checks;assets=$preservation.assets.Count;peak_mib=$peak/1MB}|ConvertTo-Json
