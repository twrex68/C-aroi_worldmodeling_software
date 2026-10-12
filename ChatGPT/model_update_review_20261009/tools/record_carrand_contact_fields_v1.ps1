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
$jobs=@('carrand_contact_stamp_textures_v1','carrand_contact_upland_textures_v1','carrand_contact_families_v1','carrand_contact_holes_v1','carrand_contact_fjord_fields_v1','carrand_contact_lone_context_v1','carrand_contact_lone_fields_v1','carrand_contact_source_prefix_verified_v1')
foreach($name in $jobs){$r=Read-Json ($prefix+$name+'.json');if(!$r.passed -or $r.exit_code -ne 0 -or $r.accounting.active_processes -ne 0 -or $r.reason){throw "Not a completed passing job: $name"}}
$preservation=Read-Json ($prefix+'carrand_data_preservation_v8.json')
if(!$preservation.passed -or $preservation.summary.matching_existing_binding -ne $preservation.summary.asset_count){throw 'Preservation incomplete'}
$contract=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v59.json'
$contract.supersedes=Ref 'ChatGPT/world_model/profiles/carrand_system_contract_v59.json'
$contract.status='Fresh C29 source fields through stamp, fabric, seeded-start, fjord and lone-upland equations are retained for both contact domains. Independent saved-field verification passes 51 checks, including exact overlaps and original mountain equations. Island/pass treatment, final blending/base rise, current datum carry, driver growth/fits and full carving remain.'
$evidence=[ordered]@{}
foreach($row in @(
    @('stamp_textures','carrand_contact_stamp_textures_v1.work/CARRAND_CONTACT_STAMP_TEXTURES_v1.json'),
    @('upland_textures','carrand_contact_upland_textures_v1.work/CARRAND_CONTACT_UPLAND_TEXTURES_v1.json'),
    @('families','carrand_contact_families_v1.work/CARRAND_CONTACT_FAMILIES_v1.json'),
    @('holes','carrand_contact_holes_v1.work/CARRAND_CONTACT_HOLES_v1.json'),
    @('fjord_fields','carrand_contact_fjord_fields_v1.work/CARRAND_CONTACT_BEFORE_LONE_FIELDS_v1.json'),
    @('lone_context','carrand_contact_lone_context_v1.work/CARRAND_CONTACT_LONE_CONTEXT_v1.json'),
    @('before_island_fields','carrand_contact_lone_fields_v1.work/CARRAND_CONTACT_BEFORE_ISLAND_FIELDS_v1.json'),
    @('verification','carrand_contact_source_prefix_verified_v1.work/CARRAND_CONTACT_SOURCE_PREFIX_VERIFIED_v1.json')
)){$evidence[$row[0]]=Ref ($prefix+$row[1])}
$contract.lone_contact_source_preparation|Add-Member -NotePropertyName fresh_source_prefix -NotePropertyValue ([ordered]@{
    evidence=$evidence;receipts=@($jobs|ForEach-Object {Ref ($prefix+$_.ToString()+'.json')})
    verification_checks=51;overlap_cells=9752;source_domain_cells=@(410970,49608);protected_source_cells=@(251038,22587)
    fjord_cells=@(100261,20186);lone_upland_cells=@(9750,0);enclosed_holes_overwritten_by_fjord=31
    original_global_noise_moments_preserved=$true;all_previous_noise_and_warp_windows_exact=$true
    source_complete=$false;current_datum_carry_complete=$false;driver_ready=$false;terrain_adopted=$false
    scope='Actual current-source prefix, before original island/pass rules, final blending/base rise and separate lake datum carry. The 9750 lone-upland cells use source lones 114/115/121/124; source domains include neighbouring groups, not just target cluster 52. Never feed this unfinished prefix to Stage D.'
})
$contract.data_retention.previous_audit=$contract.data_retention.audit
$contract.data_retention.audit=Ref ($prefix+'carrand_data_preservation_v8.json')
$contract.next_work[0]='Continue from CARRAND_CONTACT_BEFORE_ISLAND_FIELDS_v1 (actual C29 stamp/fabric/fjord/lone source prefix; 51 independent checks). Evaluate original island contracts, including complete native lake-island bodies, and release the actual complete pass components where required; then final family blending, stamp-base rise, source lake-ID migration and current individual lake/valley carry. Close actual driver groups before growth and whole-component fitting. Original pre-carry source levels and ceilings are not current terrain or summit clearance.'
$contract.next_work[-1]='Before delivery compare retained assets with catalogue v8. All 449 prior assets are unchanged; 462 current assets have matching producer/prior bindings. Preserve every original, failed, partial and superseded generation. Independent backup remains unverified.'
Write-New 'ChatGPT/world_model/profiles/carrand_system_contract_v60.json' $contract
$status='**Current Saral integration:** [Contract v60](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v60.json>) binds fresh source fields through the actual stamp, fabric, fjord and lone-upland equations for both contact domains. Independent saved-field verification passes 51 checks, including exact overlaps and complete-component mountain equations. Island/pass rules, final source blending/base rise, current lake datum carry and driver terrain remain. The full 3,941-feature pack and prior geography approvals are unchanged. All 449 prior assets are unchanged (462 now catalogued). No visual decision is pending.'
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md')){
    $path=Join-Path $taskRoot ('ChatGPT/world_model/'+$name);$text=[IO.File]::ReadAllText($path)
    if([regex]::Matches($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*').Count -ne 1){throw "Current status marker mismatch: $name"}
    $text=[regex]::Replace($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',$status)
    $text=[regex]::Replace($text,'(?m)^\*\*Data preservation:\*\*[^\r\n]*',{param($m)$m.Value.Replace('integrity catalogue v7','integrity catalogue v8').Replace('/evidence/carrand_data_preservation_v7.json','/evidence/carrand_data_preservation_v8.json')})
    if($name -eq 'HANDOFF_CARRAND_PILOT.md'){$text=[regex]::Replace($text,'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',{param($m)$m.Value.Replace('contract v59 for the exact next work','contract v60 for the exact next work')})}
    [IO.File]::WriteAllText($path,$text,$encoding)
}
$audit=@'


## SI-98: fresh source continuation and exact native texture sampling

The previous goal turn made progress, preserved in commit b4aeb15: complete component/support/membership/fjord geometry. This turn revalidated that state and continued into actual C29 source fields. A guessed read-only margin-field filename was absent; the file inventory resolved the actual helpers, with no source substitution or failed numerical generation.

The new sampler retains original full-native seeded lattices and verified global moments, holding one octave's coefficients at a time. It uses the prior globally aligned, full-width interpolation strips; no cropped seed or local normalization is introduced. The saved seed, fabric, fjord, fjord-k and lone-cluster windows replay with exactly zero error, as do overlapping samples in the new domains. All five texture fields are preserved in four new NPZ packs. This extends sampling to larger source domains while retaining the existing 256 MiB limit; it does not change the terrain recipe.

## SI-99: actual family fields, enclosed gaps and fjord elevations

Family v1 recomputes both original whole-native warp axes, reproducing global statistics and every earlier saved warp window exactly. Frozen terrain-district loading is enforced. Both domains have complete 400 km ruled-range context, unwarped mountain-family lookups, warped background families, glacial flags and coherence. The two complete family/warp packs are retained.

The full-native hole scan reproduces every prior component, accepted label and count. The western domain has 31 enclosed-gap cells; the eastern has none. All 31 lie in the later fjord assignment mask, and neither source domain has range or class-11 cells. The original margin branch can therefore only write those local holes, all of whose affected fields are overwritten by the actual fjord branch. Its separate hole/lem-extra ownership is retained. This is a checked specialization for these domains, not a general margin bypass.

Fresh source fields execute the actual C29 stamp-uplift, globally seeded low-start, fabric/protection and fjord assignment statements with complete global component reductions. All 13 encountered lone components have original summits above the initial fjord profile's 2,500 m upper bound. The 100,261 / 20,186 fjord cells receive actual source mean and peak targets; original protected heights and process fields remain held. These are pre-carry source levels, not final lake-relative terrain. Both source stages and all input textures remain saved independently.

## SI-100: complete neighbouring lone support and actual upland fields

The lone-context job streams all native lone components again and matches their complete original statistics. The finite 60 km maximum/20 km Gaussian summit envelope agrees under two sufficient halos. Nearest-lone distances for the 9,750 eligible cells are at most 35.8468966579 pixels, below the 145-pixel omitted-source lower bound. Their source lones are 114, 115, 121 and 124; this support would be lost by considering only the three target mountains or cluster 52. The prior Wuran context replays exactly, including its nearest family and coordinates. Context classes/labels and the new sampled fields are retained.

The actual C29 lone assignments apply to those 9,750 western cells and zero eastern cells using the whole-native membership maximum and the original 18 km texture. They preserve all other fields, fjord cells, protected cells and lone summit targets exactly. The new before-island source packs retain all intermediate fields. Original island/pass rules, final family blending, stamp-base rise and current separate lake/valley datum carry remain required before driver use.

## SI-101: independent saved-field verification

A separate worker reopens the retained before-island fields and passes 51 checks. It verifies shapes/registration, exact protection, all protected start heights and process values, finite fields, no water-upland claims, target/ceiling order and exact fjord/lone precedence. Independent whole-component lone-uplift and low-start equations have zero error; every source lone ceiling/target uses its complete original summit. All fields agree exactly across the two saved domains' 9,752-cell overlap. No enclosed gap is left without an upland treatment.

This verifies the actual source prefix over 410,970 and 49,608 stored cells (overlap counted in each). It does not complete source island/pass/base-rise/datum stages, actual driver-group closure, terrain growth or fitting, present-day summit clearance, full glacial carving or physical hydrology. Lower old source-water values are intentionally not treated as the approved current lake surfaces.

## SI-102: preservation and next work

PowerShell/.NET catalogue v8 verifies all 449 prior assets unchanged and binds 13 new arrays: 462 assets, 312 NPY/NPZ containers, 84 checkpoint blobs and 66 plates, totaling 215,829,476 bytes. All 462 producer/prior bindings and the same two original inputs match. Independent backup and new numerical/header inspection are not claimed by this hash audit.

All eight new bounded jobs pass, with zero active processes and the unchanged serial one-CPU / 256 MiB / 120 s / 8 MiB policy. There is no failed numerical attempt, new native fault, installation, deletion or author-design change in this continuation. Contract v60 queues the original island/pass treatments and complete source finishing, followed by current terrain growth/fitting, receiving-network carving and the remaining system/rollout proofs. The goal remains active; no new plate decision is pending.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md'),$audit.Replace("`r`n","`n").Replace("`n","`r`n")+"`r`n",$encoding)
$run=@'


## Actual contact source prefix

Contract v60 binds fresh source fields through the original stamp/fabric/start/fjord/lone equations. Native noise moments and family warps replay old windows exactly; no cropped normalization is used. Fifty-one independent checks validate the retained prefix, including exact overlap and full-component mountain equations. Do not feed these before-island fields to Stage D: island/pass rules, final blending/base rise, lake-ID migration and current datum carry remain. Catalogue v8 is the next retention baseline (462 assets, all 449 previous assets unchanged). All eight jobs passed at the existing serial limits.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/RUN_CONTROL.md'),$run.Replace("`r`n","`n").Replace("`n","`r`n")+"`r`n",$encoding)
@{contract='v60';assets=$preservation.summary.asset_count;passed_jobs=$jobs.Count;independent_checks=51}|ConvertTo-Json
