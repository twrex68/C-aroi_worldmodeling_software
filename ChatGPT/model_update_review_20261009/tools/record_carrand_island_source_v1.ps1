$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$encoding=[Text.UTF8Encoding]::new($false)
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json}
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Write-New($p,$v){$f=Join-Path $taskRoot $p;if(Test-Path -LiteralPath $f){throw 'Fresh record required'};[IO.File]::WriteAllText($f,($v|ConvertTo-Json -Depth 100),$encoding)}
$prefix='ChatGPT/world_model/evidence/'
$jobs=@('carrand_island_numeric_support_v1','carrand_island_numeric_support_verified_v1','carrand_legacy_island_numeric_v1','carrand_legacy_island_numeric_verified_v1')
$controls=[ordered]@{support='carrand_island_numeric_support_v1.work/CARRAND_ISLAND_NUMERIC_SUPPORT_v1.json';support_verification='carrand_island_numeric_support_verified_v1.work/CARRAND_ISLAND_NUMERIC_SUPPORT_VERIFIED_v1.json';legacy='carrand_legacy_island_numeric_v1.work/CARRAND_LEGACY_ISLAND_NUMERIC_v1.json';legacy_verification='carrand_legacy_island_numeric_verified_v1.work/CARRAND_LEGACY_ISLAND_NUMERIC_VERIFIED_v1.json'}
$cells=0;$built=0;$skipped=0;$errors=[ordered]@{};$bodies=@()
foreach($i in 1..4){
    $b='carrand_contract_island_numeric_'+$i+'_v1';$q='carrand_contract_island_numeric_verified_'+$i+'_v1';$jobs+=@($b,$q)
    $controls['part_'+$i]=$b+'.work/CARRAND_CONTRACT_ISLAND_NUMERIC_v1.json';$controls['part_'+$i+'_verification']=$q+'.work/CARRAND_CONTRACT_ISLAND_NUMERIC_VERIFIED_v1.json'
    $r=Read-Json ($prefix+$controls['part_'+$i+'_verification']);$cells+=$r.cells;$built+=$r.built;$skipped+=$r.skipped.Count;$bodies+=$r.bodies
    foreach($p in $r.maximum_absolute_errors.PSObject.Properties){$errors[$p.Name]=[Math]::Max([double]$errors[$p.Name],[double]$p.Value)}
}
$evidence=[ordered]@{};$checks=0;$peak=0L
foreach($key in $controls.Keys){$p=$prefix+$controls[$key];$r=Read-Json $p;if(!$r.passed -or @($r.checks.PSObject.Properties|Where-Object {!$_.Value}).Count){throw 'Control failed'};$evidence[$key]=Ref $p;if($key -match 'verification'){$checks+=@($r.checks.PSObject.Properties).Count}}
foreach($name in $jobs){$r=Read-Json ($prefix+$name+'.json');if(!$r.passed -or $r.accounting.active_processes -ne 0){throw 'Job failed'};$peak=[Math]::Max([long]$peak,[long]$r.accounting.reported_peak_job_memory_bytes)}
if($jobs.Count -ne 12 -or $checks -ne 80 -or $cells -ne 663130 -or $built -ne 65 -or $skipped -ne 59 -or @($bodies|Sort-Object -Unique).Count -ne 124){throw 'Source totals mismatch'}
foreach($v in $errors.Values){if($v -ne 0){throw 'Unexpected plateau numerical difference'}}
$legacy=Read-Json $evidence.legacy.path;$support=Read-Json $evidence.support.path;$lv=Read-Json $evidence.legacy_verification.path
if($legacy.cells -ne 194270 -or $legacy.islands.Count -ne 45 -or $support.cells -ne 1583813){throw 'Legacy/support count mismatch'}
foreach($p in $lv.maximum_absolute_errors.PSObject.Properties){if($p.Value -ne 0){throw 'Unexpected legacy difference'}}
$preservation=Read-Json ($prefix+'carrand_data_preservation_v22.json');if(!$preservation.passed -or $preservation.summary.prior_assets_checked -ne 601 -or $preservation.summary.matching_existing_binding -ne 607){throw 'Preservation incomplete'}
$contract=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v72.json';$contract.supersedes=Ref 'ChatGPT/world_model/profiles/carrand_system_contract_v72.json'
$contract.status='Complete original island numerical passes are retained: 45 legacy islands / 194,270 cells and 65 plateau-contract islands / 663,130 cells; 59 selected contract bodies correctly keep their existing source ownership. All 80 independent checks pass with zero measured differences. Whole source assembly/pass inheritance/final blending/base rise/current carry, D47 preparation, growth/fitting/carving and hydrology remain. Approved geography and all prior arrays are unchanged.'
$contract.lone_contact_source_preparation|Add-Member -NotePropertyName complete_island_source_fields -NotePropertyValue ([ordered]@{
    evidence=$evidence;receipts=@($jobs|ForEach-Object {Ref ($prefix+$_+'.json')});complete_selected_body_support_cells=$support.cells
    legacy_components=45;legacy_numeric_cells=$legacy.cells;contract_selected_bodies=124;contract_built_bodies=$built;contract_skipped_bodies=$skipped;contract_numeric_cells=$cells
    complete_legacy_and_contract_numeric_passes=$true;independent_check_total=$checks;legacy_maximum_absolute_errors=$lv.maximum_absolute_errors;contract_maximum_absolute_errors=$errors
    original_plain_recipe_selection_retained=$true;regional_and_fjord_precedence_retained=$true;all_seed_keys_and_full_body_normalization_retained=$true;support_taper_km=8.0
    legacy_constants=$legacy.constants;legacy_aliases=$legacy.aliases;legacy_unchanged_source_fields=$legacy.unchanged_source_fields
    maximum_successful_reported_peak_memory_mib=$peak/1MB;runtime_faults_this_milestone=0;failed_bounded_jobs=0;native_or_fatal_incidents_total_unresolved=4
    full_source_assembler_complete=$false;driver_ready=$false;terrain_adopted=$false;hydrology_computed=$false
    scope='All original selected island source assignments, before source-pass inheritance, final family blend, stamp-base rise/current datum carry and actual driver preparation. Legacy assignment intentionally leaves prior upl_mean and protection untouched. New source fields are not final terrain.'
})
$contract.data_retention.previous_audit=$contract.data_retention.audit;$contract.data_retention.audit=Ref ($prefix+'carrand_data_preservation_v22.json')
$contract.next_work[0]='Assemble complete numeric source in original C29 order from retained range/margin/hole/raw/fjord/lone/regional/island fields and whole summit tables. Apply exact source-pass donor inheritance, final family blend, whole stamp-base rise and current datum carry, including the four northern physical fixed-water cells. Preserve legacy prior upl_mean. Complete D47 numerical preparation and all 51 fitting groups before growth/carving; retain the actual ceiling guard and avoid crop-created outlets.'
$contract.next_work[-1]='Use catalogue v22: all 601 prior assets unchanged, six new arrays, 607 total. All 12 island jobs passed without a new fault. Four earlier native/fatal incidents remain undiagnosed; retain v3 worker-only imports, fresh cache prefix without writes, pinned manifests, unchanged limits and stop/preserve on another fault. Independent backup remains unverified.'
Write-New 'ChatGPT/world_model/profiles/carrand_system_contract_v73.json' $contract
$status='**Current Saral integration:** [Contract v73](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v73.json>) completes the original island source passes: 45 legacy islands / 194,270 cells and 65 plateau islands / 663,130 cells; 80 independent checks pass with zero differences. Whole source assembly, numerical driver preparation, whole-group fitting and actual growth/carving remain. All 601 prior assets are unchanged (607 catalogued). No visual decision is pending.'
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md')){
    $p=Join-Path $taskRoot ('ChatGPT/world_model/'+$name);$t=[IO.File]::ReadAllText($p)
    if([regex]::Matches($t,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*').Count -ne 1){throw 'Status marker mismatch'}
    $t=[regex]::Replace($t,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',$status)
    $t=[regex]::Replace($t,'(?m)^\*\*Data preservation:\*\*[^\r\n]*',{param($m)$m.Value.Replace('integrity catalogue v21','integrity catalogue v22').Replace('/evidence/carrand_data_preservation_v21.json','/evidence/carrand_data_preservation_v22.json')})
    if($name -eq 'HANDOFF_CARRAND_PILOT.md'){$t=[regex]::Replace($t,'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*','**Runtime follow-up:** Four earlier native/fatal incidents remain undiagnosed; v72 / SI-154 preserves the explicit worker-only import/cache-isolation recovery. All 12 island jobs passed without a new fault under the unchanged limits. Contract v73 / SI-156 through SI-159 is the current checkpoint. Continue v3 launcher, pinned manifests and stop/preserve on another fault. No numerical job is live.')}
    [IO.File]::WriteAllText($p,$t,$encoding)
}
$audit=@'


## SI-156: complete island source support

One sparse array retains all 1,583,813 complete-body cells required by the 45 selected legacy components and 124 selected plateau-contract bodies. It binds original class/protection/free predicates, inventory and legacy IDs, final prepass ownership and prior lone-cluster membership. The original 36 plain-kept choices remain intact. All complete body counts/bboxes and 194,270 legacy / 663,130 contract source-cell totals agree with prior whole-grid ownership. Eleven independent checks use a different 31-row native scan, alternate predicate formulation and reverse sparse lone join; every value matches.

## SI-157: legacy island numerical fields

The actual C29 legacy-island numerical body runs on all 45 complete components, preserving original global bbox seed keys, whole-bbox noise normalization, original size/stamp peak caps, covariance ridge, coastal grading and seeded highland centres. All 194,270 source cells retain shape, start, group and peak; constants and the ceiling/peak alias are explicit. This original pass does not assign upl_mean or source_protect: the source assembler must retain their earlier values rather than overwrite them with zero. Nine independent checks reconstruct every field and all character/peak decisions with separately written formulas. Every measured difference is zero.

## SI-158: complete plateau-contract numerical fields

All 124 selected bodies are processed as complete islands. Sixty-five receive the original plateau recipe over 663,130 cells; 59 have fewer than three eligible contract cells because their source ownership remains with existing regions/fjords/stamps/protection. They are explicitly recorded as skipped, never silently dropped or built as another recipe. The largest complete padded bbox is 344,240 cells. It was run first under the existing limit, then the remaining source-order batches: 196,474 / 198,293 / 203,460 / 64,903 output cells. Global centroid metrics, true cell areas, seeded block centres/levels, whole-body noise normalization, core area/speck restoration, guarded 8 km taper, variable rim/coast/lowland and regional/fjord precedence remain as in the original source.

Four independent verifiers use separately written geometry and field equations, direct native seeded starts, independent area/metric access and a maximum-filter ring for core restoration. They reproduce every seeded centre, level, removed speck count, taper and saved field. All 60 checks pass with zero measured error. Shared original noise/RNG primitives and immutable constants are disclosed; the producer AST numerical loop is not reused by verification.

A console-only batch summary initially printed zero cells because a PowerShell hashtable lookup used Int32 keys against stored Int64 keys. The batch generator itself used the original label type, and its profile body lists were correct. String-normalized keys yielded the actual counts above before the remaining jobs launched. No profile, array or numerical job was changed. A draft support exporter also had its prior-lone payload key corrected to candidate_component before its first execution; no failed numerical attempt resulted.

## SI-159: island checkpoint and source-assembly boundary

All 12 serial bounded jobs passed with no new runtime fault or worker failure. Eighty independent checks pass. Catalogue v22 verifies all 601 previous assets unchanged and six new arrays: 607 assets / 515,508,969 bytes, comprising 457 NPY/NPZ containers, 84 checkpoint blobs and 66 plates. Both original input identities and all source/config snapshots are retained. The fourth runtime incident remains undiagnosed; v3 worker-only imports and isolated cache lookup continue under the same limits. Integrity verification is not an independent backup.

Contract v73 preserves all prior rulings and evidence. All major original source-assignment families are now retained, but their final assembly is still required: exact pass donors, final family blend, whole-component base rise and current lake/flowing-body datum carry including the four physical fixed-water cells. Actual D47 preparation, 51 whole fitting groups, growth/carving, final joins, hydrology and cross-plate transfer proof remain. Do not treat these source arrays as final terrain or hydraulic certification. No visual decision is pending; the goal remains active.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md'),$audit,$encoding)
$run=@'


## 12 October continuation: complete island numerical source

Contract v73 / SI-156 through SI-159 records 45 legacy and 65 built plateau islands (857,400 source cells); 59 other selected plateau bodies retain their prior source ownership. Twelve bounded jobs and 80 independent checks pass with zero measured numerical difference. Catalogue v22 preserves all 601 previous assets and six new arrays (607 total). No new runtime incident occurred. Continue complete source assembly in original C29 order, exact source-pass donors, final family blend, whole base rise/current datum/four fixed-water controls, then numerical D47 preparation, whole-group fitting and growth/carving. Preserve prior upl_mean through the legacy island pass. No job is live and no visual decision is pending.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/RUN_CONTROL.md'),$run,$encoding)
@{contract='v73';jobs=$jobs.Count;checks=$checks;assets=$preservation.assets.Count;peak_mib=$peak/1MB}|ConvertTo-Json
