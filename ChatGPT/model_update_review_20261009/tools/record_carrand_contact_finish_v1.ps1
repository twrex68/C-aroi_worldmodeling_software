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
$jobs=@('carrand_contact_island_pass_context_v1','carrand_contact_island_pass_fields_v1','carrand_contact_source_cores_v1','carrand_contact_base_support_diagnosis_v1','carrand_contact_base_support_v1','carrand_contact_source_cores_v2','carrand_contact_start_ceiling_diagnosis_v1','carrand_contact_source_cores_v3','carrand_contact_source_finish_verified_v1','carrand_contact_source_finish_verified_v2')
$failed=@('carrand_contact_source_cores_v1','carrand_contact_source_cores_v2','carrand_contact_source_finish_verified_v1')
foreach($name in $jobs){
    $r=Read-Json ($prefix+$name+'.json');$expect=$name -notin $failed
    if($r.passed -ne $expect -or $r.accounting.active_processes -ne 0 -or $r.reason -or $r.exit_code -ne $(if($expect){0}else{1})){throw "Unexpected job outcome: $name"}
}
$preservation=Read-Json ($prefix+'carrand_data_preservation_v9.json')
if(!$preservation.passed -or $preservation.summary.matching_existing_binding -ne 470 -or $preservation.summary.prior_assets_checked -ne 462){throw 'Preservation incomplete'}
$verification=Read-Json ($prefix+'carrand_contact_source_finish_verified_v2.work/CARRAND_CONTACT_SOURCE_FINISH_VERIFIED_v2.json')
if(!$verification.passed -or @($verification.checks.PSObject.Properties).Count -ne 37){throw 'Source verification incomplete'}
$contract=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v60.json'
$contract.supersedes=Ref 'ChatGPT/world_model/profiles/carrand_system_contract_v60.json'
$contract.status='Complete island/pass assignments and certified source interiors through family blending and R135 stamp-base rise are saved for all three contact mountains. Actual source operators pass 37 independent checks. Original pre-carry datums remain; current lake-ID/datum carry, full driver groups/growth/fits and receiving carving are next.'
$evidence=[ordered]@{}
foreach($row in @(
    @('island_pass_context','carrand_contact_island_pass_context_v1.work/CARRAND_CONTACT_ISLAND_PASS_CONTEXT_v1.json'),
    @('before_blend_fields','carrand_contact_island_pass_fields_v1.work/CARRAND_CONTACT_BEFORE_BLEND_FIELDS_v1.json'),
    @('base_support_diagnosis','carrand_contact_base_support_diagnosis_v1.work/CARRAND_CONTACT_BASE_SUPPORT_DIAGNOSIS_v1.json'),
    @('base_support','carrand_contact_base_support_v1.work/CARRAND_CONTACT_BASE_SUPPORT_v1.json'),
    @('pass_start_ceiling_diagnosis','carrand_contact_start_ceiling_diagnosis_v1.work/CARRAND_CONTACT_START_CEILING_DIAGNOSIS_v1.json'),
    @('pre_carry_source','carrand_contact_source_cores_v3.work/CARRAND_CONTACT_PRE_CARRY_SOURCE_v3.json'),
    @('verification','carrand_contact_source_finish_verified_v2.work/CARRAND_CONTACT_SOURCE_FINISH_VERIFIED_v2.json')
)){$evidence[$row[0]]=Ref ($prefix+$row[1])}
$contract.lone_contact_source_preparation|Add-Member -NotePropertyName finished_pre_carry_source -NotePropertyValue ([ordered]@{
    evidence=$evidence;receipts=@($jobs|ForEach-Object {Ref ($prefix+$_.ToString()+'.json')})
    verification_checks=37;source_core_cells=@(353700,31208);complete_target_components=@(100,103,108)
    island_bodies_built=@(106,109);island_cells=4869;pass_component=31;pass_cells=364
    source_pass_start_above_copied_ceiling_cells=38;source_pass_start_max_excess_m=603.8208618164062
    isolated_actual_driver_ceiling_reconciliation_proven=$true;full_driver_pass_profile_proven=$false
    required_base_donor_min_margins_km=@(4.73818689293325,101.38944328027283)
    stamp_max_base_rise_m=@(2212.4226629982095,1523.3697184535013);planetary_cap_bind_cells=0
    source_equations_through_stamp_base_rise_complete_for_cores=$true
    current_datum_carry_complete=$false;driver_ready=$false;terrain_adopted=$false
    scope='Original island/pass rules and certified source finishing only. Complete original target mountains are retained, with neighbouring components where they intersect the cores. The source pass ordering dependency is recorded, not repaired by altering terrain. Current lake datum carry and complete driver/fitting domains are still required.'
})
$contract.data_retention.previous_audit=$contract.data_retention.audit
$contract.data_retention.audit=Ref ($prefix+'carrand_data_preservation_v9.json')
$contract.next_work[0]='Continue from CARRAND_CONTACT_PRE_CARRY_SOURCE_v3: certified source interiors through actual island/pass, family blend and R135 base-rise equations, with 37 independent checks. Apply source lake-ID migration and current separate lake/valley datum carry. Close complete actual driver groups before pre-raise, growth and whole-component fitting; carry the 38 released-pass start/ceiling dependencies through actual driver preparation and final pass-profile validation. Original source datums and ceilings are not current terrain or summit clearance.'
$contract.next_work[-1]='Before delivery compare retained assets with catalogue v9. All 462 prior assets are unchanged; 470 current assets have matching producer/prior bindings. Preserve every original, failed, partial and superseded generation. Independent backup remains unverified.'
Write-New 'ChatGPT/world_model/profiles/carrand_system_contract_v61.json' $contract
$status='**Current Saral integration:** [Contract v61](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v61.json>) binds completed original island/pass assignments and certified source interiors through family blending and R135 mountain-base rise. All three contact mountains remain whole; 37 independent checks reproduce the actual source operators. The 38 released-pass start/ceiling dependencies are explicit. Current lake-ID/datum carry and complete driver growth/fits remain. All 462 prior assets are unchanged (470 now catalogued). No visual decision is pending.'
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md')){
    $path=Join-Path $taskRoot ('ChatGPT/world_model/'+$name);$text=[IO.File]::ReadAllText($path)
    if([regex]::Matches($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*').Count -ne 1){throw "Current status marker mismatch: $name"}
    $text=[regex]::Replace($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',$status)
    $text=[regex]::Replace($text,'(?m)^\*\*Data preservation:\*\*[^\r\n]*',{param($m)$m.Value.Replace('integrity catalogue v8','integrity catalogue v9').Replace('/evidence/carrand_data_preservation_v8.json','/evidence/carrand_data_preservation_v9.json')})
    if($name -eq 'HANDOFF_CARRAND_PILOT.md'){$text=[regex]::Replace($text,'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',{param($m)$m.Value.Replace('contract v60 for the exact next work','contract v61 for the exact next work')})}
    [IO.File]::WriteAllText($path,$text,$encoding)
}
$audit=@'


## SI-103: resumption and complete native island/pass ownership

The preceding goal turn answered the author's hydrology rollout question without changing artifacts: no progress for the goal audit, with no blocking condition. This continuation revalidated contract v60 and commit e947c1b, leaving unrelated untracked files untouched. The complete inventory has 265 land components; every nonmain body matches its original inventory row directly. Spherical-area lower/upper bounds independently prove the same main body. All six encountered lake islands retain complete native identities and water-ring support. Bodies 90/91 are one-cell islets below the legacy recipe threshold; bodies 92/100/106/109 remain in the contract and are excluded from the plain-share draw because they are lake islands. The original keep-fjord/protection rules leave zero contract cells on 92/100; 106 and 109 have 831 and 4,038 cells. These are inherited lake islands, distinct from the approved Falls break islands.

A whole-native class scan retains original pass component 31, all 364 cells, with 85 cells of surrounding context. Its nearest upland donor is at most nine native pixels away. Original whole-component release is used; no cropped pass identity or partial pass is adopted.

## SI-104: actual island and pass source assignments

The bounded worker compiles and executes the actual C29 island loop, including the inherited chain's 8 km support taper bounded by the island core-width guard, original seed keys, spherical areas and centroid metric. Bodies 106/109 receive their original plateau fields; fjord/protected cells remain exact. The actual pass-release equations copy the complete pass's nearest upland fields, retain local seeded starts and release its source protection. All 4,869 island cells and 364 pass cells are saved in new before-blend fields; source arrays and earlier outputs are unchanged.

## SI-105: retained finishing refusals and corrected context

Source-core v1 refuses because its crop alone cannot certify every mountain-base smoothing donor. A diagnostic using both saved domains still finds 34 uncertified support cells affecting 19/25 target cells on neighbouring lones 73/74, not the three tributary-contact mountains. The output footprint is retained. Expanded support reads another 64 native cells of original classes, lake IDs and protection. Unknown cells stay possible donors unless original source eligibility excludes them; existing field overlaps must match exactly. With those raw exclusions and both known domains, every required donor is certified: minimum margins 4.7381868929 and 101.3894432803 km. No unknown elevation is supplied. The v1 receipt and source snapshot are preserved. A guessed stderr filename was absent during read-only inspection; the worker JSON supplied the diagnosis, with no file mutation.

Core v2 passes all context checks but refuses an overbroad newly added start-below-ceiling assertion. Diagnosis finds exactly 38 released-pass cells, already present before blending/base rise, up to 603.8208618164 m above their copied neighbour ceilings. C29 deliberately copies a neighbour's ceiling while retaining the local reference start; D47 explicitly reconciles finite transient-upland ceilings after pre-raise. Core v3 keeps the exact source equations and every nonpass ordering check, records these source dependencies and preserves all original starts/targets. This is not a final pass-shape or hydraulic clearance waiver. Actual full driver preparation, growth and fits must still demonstrate the finished pass profile.

## SI-106: completed source interiors and independent operator proof

Pre-carry source v3 retains cores [1232,1756,3558,4233] and [1492,1658,4233,4421], 353,700 and 31,208 cells. The exact 23-cell Gaussian support is used; the cores meet without a two-column gap. Target lones 100, 103 and 108 remain complete. R135 raises 8,241/1,327 stamp cells, by maxima 2,212.422663/1,523.369718 m, with zero planetary-cap binds. These are source base/ceiling fields at old datums, not completed terrain.

Independent verifier v1 reaches the actual source base-rise expression but hits the existing 256 MiB limit with a normal NumPy allocation refusal (4.52 MiB request); no native fault or output verification is claimed. V2 frees completed input arrays before that expression, preserving the same footprint, operators and limits. All 37 checks pass: actual C29 blend/base-rise expressions reproduce saved fields exactly; each active island reproduces in a tighter surrounding crop; brute local distance checks validate pass donors; protected values and water ownership stay exact; all three target mountains remain whole. An isolated execution of D47's actual domain and ceiling guard confirms the 38 source exceptions' intended reconciliation. This is not a full driver execution or proof of final passes/summits.

## SI-107: preservation and continuation

Catalogue v9 verifies all 462 prior assets unchanged and binds eight new arrays: 470 retained assets, 320 NPY/NPZ containers, 84 checkpoint blobs and 66 plates, totaling 224,040,426 bytes. Every asset's prior/producer binding and both original input identities match. Independent backup and a new header audit are not claimed.

Ten serial bounded jobs are terminal: seven pass and three normal, diagnosed refusals are retained. All have zero active processes under the unchanged one-CPU / 256 MiB / 120 s / 8 MiB policy. No installation, native fault, deletion or author-geography change occurred. Contract v61 advances to current separate lake-ID/datum carry and complete driver groups/growth/fits; the source pass dependency stays explicit. Real receiving-network carving, downstream survival, water accounting, full recovery and other-plate proofs remain. The goal stays active; no plate decision is pending.
'@
$path=Join-Path $taskRoot 'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md'
if([IO.File]::ReadAllText($path).Contains('## SI-103:')){throw 'Audit continuation already exists'}
[IO.File]::AppendAllText($path,$audit.Replace("`r`n","`n").Replace("`n","`r`n")+"`r`n",$encoding)
$run=@'


## Contact source finishing and retained stage dependencies

Contract v61 binds original complete-island/pass assignments and certified source interiors through final family blending and R135 stamp-base rise. Thirty-seven independent checks reproduce actual source operators and retain all three complete target mountains. Expanded raw eligibility certifies every base-rise donor without changing the output footprint. Thirty-eight released-pass starts exceed copied source ceilings; the actual isolated D47 guard reconciles them, while the full driver/pass-shape proof remains required. Current lake-ID/datum carry and complete driver groups are next. Ten jobs ran serially (seven passes; two source-finishing refusals and one verifier memory refusal retained); no native fault or policy change. Catalogue v9 is the retention baseline: 470 assets, all 462 prior assets unchanged. These cores are not driver-ready terrain.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/RUN_CONTROL.md'),$run.Replace("`r`n","`n").Replace("`n","`r`n")+"`r`n",$encoding)
@{contract='v61';assets=470;passed_jobs=7;retained_refusals=3;independent_checks=37}|ConvertTo-Json
