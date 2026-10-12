$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
$encoding=[Text.UTF8Encoding]::new($false)
function Read-Json([string]$Relative) {[IO.File]::ReadAllText((Join-Path $taskRoot $Relative),[Text.Encoding]::UTF8)|ConvertFrom-Json}
function Ref([string]$Relative) {$p=Join-Path $taskRoot $Relative;[ordered]@{path=$Relative;sha256=(Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $p).Length}}
function Write-New([string]$Relative,$Value) {
    $stream=[IO.File]::Open((Join-Path $taskRoot $Relative),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
    $writer=[IO.StreamWriter]::new($stream,$encoding)
    try{$writer.Write(($Value|ConvertTo-Json -Depth 100));$writer.Write("`n")}finally{$writer.Dispose()}
}
$prefix='ChatGPT/world_model/evidence/'
$jobs=@('carrand_lake_ids_v1','carrand_contact_water_v1','carrand_contact_carry_support_v1','carrand_contact_carry_1_v1','carrand_contact_carry_2_v1','carrand_contact_carry_verified_v1','carrand_contact_driver_groups_v1')
foreach($name in $jobs){
    $r=Read-Json ($prefix+$name+'.json')
    if(!$r.passed -or $r.accounting.active_processes -ne 0 -or $r.reason -or $r.exit_code -ne 0){throw "Unexpected job outcome: $name"}
}
$preservation=Read-Json ($prefix+'carrand_data_preservation_v10.json')
if(!$preservation.passed -or $preservation.summary.matching_existing_binding -ne 476 -or $preservation.summary.prior_assets_checked -ne 470){throw 'Preservation incomplete'}
$verification=Read-Json ($prefix+'carrand_contact_carry_verified_v1.work/CARRAND_CONTACT_CARRY_VERIFIED_v1.json')
if(!$verification.passed -or @($verification.checks.PSObject.Properties).Count -ne 75){throw 'Source carry verification incomplete'}
$groups=Read-Json ($prefix+'carrand_contact_driver_groups_v1.work/CARRAND_CONTACT_DRIVER_GROUPS_v1.json')
if(!$groups.passed -or @($groups.targets|Where-Object {$_.driver_ready}).Count -ne 0){throw 'Unexpected driver readiness'}
$contract=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v61.json'
$contract.supersedes=Ref 'ChatGPT/world_model/profiles/carrand_system_contract_v61.json'
$contract.status='Current separate lake/flowing-reach identities, water surfaces, beds and source land datum carry are saved for the two contact cores and pass 75 independent checks. All three source mountains remain complete. Actual initial driver grouping extends to unknown support edges, so complete group/fitting context, downstream identity consumers, growth and receiving carving remain.'
$evidence=[ordered]@{}
foreach($row in @(
    @('lake_namespace','carrand_lake_ids_v1.work/CARRAND_LAKE_ID_NAMESPACE_v1.json'),
    @('current_water','carrand_contact_water_v1.work/CARRAND_CONTACT_WATER_v1.json'),
    @('current_source_support','carrand_contact_carry_support_v1.work/CARRAND_CONTACT_CARRY_SUPPORT_v1.json'),
    @('carried_source_1','carrand_contact_carry_1_v1.work/CARRAND_CONTACT_CARRIED_SOURCE_v1.json'),
    @('carried_source_2','carrand_contact_carry_2_v1.work/CARRAND_CONTACT_CARRIED_SOURCE_v1.json'),
    @('verification','carrand_contact_carry_verified_v1.work/CARRAND_CONTACT_CARRY_VERIFIED_v1.json'),
    @('initial_driver_group_survey','carrand_contact_driver_groups_v1.work/CARRAND_CONTACT_DRIVER_GROUPS_v1.json')
)){$evidence[$row[0]]=Ref ($prefix+$row[1])}
$contract.lone_contact_source_preparation|Add-Member -NotePropertyName current_contact_source_carry -NotePropertyValue ([ordered]@{
    evidence=$evidence;receipts=@($jobs|ForEach-Object {Ref ($prefix+$_.ToString()+'.json')})
    verification_checks=75;source_core_cells=@(353700,31208);complete_target_components=@(100,103,108)
    current_datum_carry_complete_for_saved_cores=$true;whole_system_source_carry_complete=$false
    whole_legacy_lake_namespace_inventoried=$true;legacy_max_lake_id=5
    reserved_named_lake_ids=[ordered]@{carrand=6;wuran=7;osul=8;saral=9}
    reserved_pool_lake_ids=[ordered]@{C1=10;C2=11;C3=12;C5=13};flowing_C4_lake_id=0
    source_lake_ids_migrated_for_saved_cores=$true;production_lake_id_consumers_migrated=$false
    legacy_ids_and_reference_retained=$true;named_lakes_in_saved_cores=@('wuran','osul')
    source_water_cells=219112;source_plain_cells=22913;source_feature_cells=142883
    exact_full_weight_native_plain_controls=17177;dry_shore_floor_cells=5334
    planetary_cap_limited_cells=0;largest_absolute_shift_rounding_error_m=0.000244140625
    source_pass_start_above_copied_ceiling_cells=38;full_driver_pass_profile_proven=$false
    driver_initial_group_survey_only=$true;all_target_initial_groups_reach_unknown_support=$true
    initial_group_cells_for_100_and_108=98730;initial_group_cells_for_103=19985
    whole_driver_groups_closed=$false;whole_upland_fit_groups_closed=$false
    driver_ready=$false;current_summit_clearance_proven=$false;terrain_adopted=$false
    scope='Current lake/land datum carry for certified source cores only. Physical surfaces and submerged beds remain separate; flowing reaches keep body identity with lake ID zero. All original source targets and relative fields are preserved. Initial local driver groups are lower bounds before pass preparation; their unknown edges cannot be used as terrain outlets. Full-system migration, complete driver/fit domains and later stages remain.'
})
$contract.data_retention.previous_audit=$contract.data_retention.audit
$contract.data_retention.audit=Ref ($prefix+'carrand_data_preservation_v10.json')
$contract.next_work[0]='Continue from the two CARRAND_CONTACT_CARRIED_SOURCE_v1 controls: current separate water/bed/body/lake identities and source datum carry pass 75 independent checks. Close actual driver and whole-upland fitting groups beyond the current source cores: mountains 100/108 share an initial 98,730-cell local group and 103 a 19,985-cell group, both reaching unknown support. Apply actual pass preparation before final grouping. Preserve the 38 released-pass source start/ceiling dependencies through pre-raise, growth and final fits. Implement downstream current lake-ID consumers; source heights and ceilings are not current summit/receiving clearance.'
$contract.next_work[-1]='Before delivery compare retained assets with catalogue v10. All 470 prior assets are unchanged; 476 current assets have matching producer/prior bindings. Preserve every original, failed, partial and superseded generation. Independent backup remains unverified.'
Write-New 'ChatGPT/world_model/profiles/carrand_system_contract_v62.json' $contract
$status='**Current Saral integration:** [Contract v62](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v62.json>) binds the current separate lake/flowing-reach identities, water surfaces, beds and source datum carry for both contact cores. Seventy-five independent checks pass; all three source mountains remain whole. Actual initial driver groups reach unknown support, so full group/fitting context and downstream identity consumers remain before growth and receiving carving. All 470 prior assets are unchanged (476 now catalogued). No visual decision is pending.'
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md')){
    $path=Join-Path $taskRoot ('ChatGPT/world_model/'+$name);$text=[IO.File]::ReadAllText($path)
    if([regex]::Matches($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*').Count -ne 1){throw "Current status marker mismatch: $name"}
    $text=[regex]::Replace($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',$status)
    $text=[regex]::Replace($text,'(?m)^\*\*Data preservation:\*\*[^\r\n]*',{param($m)$m.Value.Replace('integrity catalogue v9','integrity catalogue v10').Replace('/evidence/carrand_data_preservation_v9.json','/evidence/carrand_data_preservation_v10.json')})
    if($name -eq 'HANDOFF_CARRAND_PILOT.md'){$text=[regex]::Replace($text,'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',{param($m)$m.Value.Replace('contract v61 for the exact next work','contract v62 for the exact next work')})}
    [IO.File]::WriteAllText($path,$text,$encoding)
}
$audit=@'


## SI-108: current identity namespace and exact water export

This continuation follows aa5ca43 and contract v61. The author asked what remains to prove carving for other plates; the answer distinguishes complete terrain-chain survival, physical connectivity and water budgets, processing/recovery proof, and representative transfer pilots with visual review. Work continues under the standing serial limits. A read-only lookup for a guessed masks-approval filename found no file; the current contract supplied the actual binding. No substitute data was used.

The whole original LP lake-ID raster has five positive IDs. The old ID 1 combines Carrand (991,658 cells), Wuran (141,028), Osul (110,529) and their connecting mask (60,049). Saral is old ID 3 (52,913). Reserve new IDs 6/7/8/9 for the four named lakes and 10/11/12/13 for C1/C2/C3/C5. Flowing C4 and other reaches retain separate water-body codes and lake ID zero. Historical mask code 6 is not the present Saral river. The reservation covers the full namespace; it does not migrate the complete production raster or its consumers.

The current reader v13 with terrain manifest v16 exports water at every native centre in the two saved source cores. Core 1 contains 94,224 Wuran, 101,256 Osul and 13,992 northern flowing cells. Core 2 contains 1,770 Osul and 7,870 northern flowing cells. No fine Falls break island, Saral bank or valley-grade control intersects these cores. The inherited lake islands keep their original source treatment; they are not the ten Falls break islands. Physical water levels and submerged beds are stored separately at float64 precision.

## SI-109: current source datum carry and independent validation

The support producer uses the exact latest bank-aware native plain calibration, the saved regional datum and the existing finite 32-cell residual/raise transitions. Current northern levels v2 supply their dry-bank floors; the older basin-partition floor is not substituted. Named-lake shore minima remain exact. Original land ownership and current water are exclusive. The identity helper refuses an old replaced-lake cell with no supported current water/island interpretation; unrelated legacy IDs remain untouched.

Two serial jobs execute the actual C29 source-boundary carry. Across 384,908 native cells they retain 219,112 water cells, 22,913 genuine plain cells and 142,883 feature cells. All 5,334 dry-shore minima survive. Source absolute feature targets move together; the relative process fields and protection remain unchanged. Realized feature rises are 45.6481–467.8633 m in core 1 and 297.5562–517.1969 m in core 2, with zero planetary-cap binds. Original reference arrays and merged IDs remain alongside their current counterparts. The current field is not a finished terrain surface.

Seventy-five independent reopened-array checks pass. They check exact current water/bed values and named-lake levels, distinct IDs and flowing-reach semantics, all 48,815 native controls within the cores, and 17,177 full-weight genuine plain controls landing exactly at their saved float32 targets. Absolute target increments agree within 0.000244140625 m; no source feature is flattened into a plain. All three complete mountain footprints (100/103/108) remain. Separate fixtures exercise all four named lakes, four pools, C4, other flowing reaches, unrelated IDs, an island and refusal of unsupported migration. Those fixture results are not whole-system production migration. The 38 released-pass start/ceiling dependencies remain unchanged and still need full driver preparation and final pass validation.

## SI-110: actual initial driver groups require more context

The actual D47 initial domain and make_tiles operator run read-only over the union of known carried source cores. Their 142,883 domain cells form seven local groups and three local tiles. Mountains 100/108 share a 98,730-cell local group reaching the north and west support edges; mountain 103 lies in a 19,985-cell local group reaching its support edges. Both have minimum distance one cell to unknown support, below the nine-cell possible-connectivity guard and 24-cell held buffer. The locally bucketed tile containing 103 also crosses 48,880 unknown cells. Its tile is a diagnostic result of local bucketing, not a production tile plan.

These are lower bounds on growth groups, before actual pass preparation. Whole upland fitting groups also remain unclosed: IDs 80–88 and 10052 appear with 100/108; 87–89 with 103. No unknown cell is promoted to held terrain, no crop edge becomes a final outlet and no growth tile is launched. Next gather/produce complete context for the real groups and fit statistics, use current lake identities in downstream consumers, then run preparation, growth, fits and receiving-network carving. Merely having each named mountain's original stamp complete is insufficient.

## SI-111: retained data and continuation status

Catalogue v10 verifies all 470 previous assets unchanged and adds six bound arrays: two water exports, two carry-support packs and two carried source packs. It covers 476 assets, including 326 NPY/NPZ containers, 84 checkpoint blobs and 66 plates, totaling 237,109,977 bytes. Every prior/producer binding and both original inputs match. This is local integrity evidence, not an independent backup or new whole-catalogue header audit.

Seven serial bounded jobs pass with zero active processes under the unchanged one-CPU / 256 MiB / 120 s / 8 MiB / one-attempt policy. No numerical refusal, native fault, installation, deletion or author-geography change occurred in this continuation. Contract v62 preserves all prior author decisions, leaves solve_ready false and keeps the visual queue empty. Full driver groups, source pass preparation, current summits/receiving clearance, downstream stage survival, hydrology and transfer pilots remain. The goal stays active.
'@
$path=Join-Path $taskRoot 'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md'
if([IO.File]::ReadAllText($path).Contains('## SI-108:')){throw 'Audit continuation already exists'}
[IO.File]::AppendAllText($path,$audit.Replace("`r`n","`n").Replace("`n","`r`n")+"`r`n",$encoding)
$run=@'


## Current contact source carry and driver context survey

Contract v62 binds separate current lake/flowing-body identities, physical water/beds and source land datum carry for 384,908 native cells. The actual C29 boundary runs in two serial jobs; 75 independent checks pass. Exact latest native plain controls and 5,334 dry-shore minima survive. Original IDs/reference and all relative source fields are preserved. The actual D47 initial group survey shows both target growth groups reach unknown support; a local tile also crosses unknown cells. Complete driver/pass/fitting context must be acquired before growth. Seven jobs pass without policy changes or native faults. Catalogue v10 preserves all 470 prior assets, with 476 now bound. This is source proof, not final terrain or hydrology acceptance.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/RUN_CONTROL.md'),$run.Replace("`r`n","`n").Replace("`n","`r`n")+"`r`n",$encoding)
@{contract='v62';assets=476;passed_jobs=7;independent_checks=75;driver_ready=$false}|ConvertTo-Json
