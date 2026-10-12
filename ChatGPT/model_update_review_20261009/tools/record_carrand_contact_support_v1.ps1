$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
$encoding=[Text.UTF8Encoding]::new($false)
function Read-Json([string]$Relative) { [IO.File]::ReadAllText((Join-Path $taskRoot $Relative),[Text.Encoding]::UTF8)|ConvertFrom-Json }
function Ref([string]$Relative) { $p=Join-Path $taskRoot $Relative; [ordered]@{path=$Relative;sha256=(Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $p).Length} }
function Write-New([string]$Relative,$Value) {
    $stream=[IO.File]::Open((Join-Path $taskRoot $Relative),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
    $writer=[IO.StreamWriter]::new($stream,$encoding)
    try {$writer.Write(($Value|ConvertTo-Json -Depth 100));$writer.Write("`n")} finally {$writer.Dispose()}
}
$prefix='ChatGPT/world_model/evidence/'
$good=@('carrand_contact_components_v1','carrand_contact_support_v1','carrand_contact_membership_v1','carrand_contact_fjord_geometry_v3')
foreach($name in $good) {
    $r=Read-Json ($prefix+$name+'.json')
    if(!$r.passed -or $r.exit_code -ne 0 -or $r.accounting.active_processes -ne 0 -or $r.reason) {throw "Not a completed passing job: $name"}
}
foreach($name in @('carrand_contact_fjord_geometry_v1','carrand_contact_fjord_geometry_v2')) {
    $r=Read-Json ($prefix+$name+'.json')
    if($r.passed -or $r.exit_code -ne 1 -or $r.accounting.active_processes -ne 0 -or $r.reason) {throw "Unexpected retained failure: $name"}
}
$preservation=Read-Json ($prefix+'carrand_data_preservation_v7.json')
if(!$preservation.passed -or $preservation.summary.matching_existing_binding -ne $preservation.summary.asset_count) {throw 'Preservation incomplete'}
$contract=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v58.json'
$contract.supersedes=Ref 'ChatGPT/world_model/profiles/carrand_system_contract_v58.json'
$contract.status='All nine appended-link contacts mapped to complete original lone components 100, 103 and 108. Complete source context, native lone-cluster membership and actual fjord geometry retained for two source domains. Current source elevations, full driver groups and summit clearance remain. Full 3941-feature pack and 26-cell seal proof retained; no new terrain adoption.'
$contract|Add-Member -NotePropertyName lone_contact_source_preparation -NotePropertyValue ([ordered]@{
    components=(Ref ($prefix+'carrand_contact_components_v1.work/CARRAND_CONTACT_COMPONENTS_v1.json'))
    source_support=(Ref ($prefix+'carrand_contact_support_v1.work/CARRAND_CONTACT_SUPPORT_v1.json'))
    membership=(Ref ($prefix+'carrand_contact_membership_v1.work/CARRAND_CONTACT_MEMBERSHIP_v1.json'))
    fjord_geometry=(Ref ($prefix+'carrand_contact_fjord_geometry_v3.work/CARRAND_CONTACT_FJORD_GEOMETRY_v3.json'))
    passed_receipts=@($good|ForEach-Object {Ref ($prefix+$_.ToString()+'.json')})
    retained_failures=@((Ref ($prefix+'carrand_contact_fjord_geometry_v1.json')),(Ref ($prefix+'carrand_contact_fjord_geometry_v2.json')))
    target_components=@(100,103,108);contact_features=9;unique_contact_cells=26
    source_domains=@(@{id='contact_domain_1';bbox=@(1209,1779,3535,4256);targets=@(100,108);complete_accepted_cluster=52;fjord_eligible_cells=100261;lone_upland_eligible_cells=9750},@{id='contact_domain_2';bbox=@(1469,1681,4210,4444);targets=@(103);fjord_eligible_cells=20186;lone_upland_eligible_cells=0})
    current_source_complete=$false;driver_groups_complete=$false;current_summit_clearance_proven=$false
    scope='Source preparation only. The 26 mountain-contact cells are not the separate 26 obsolete-seal cells. Whole original component identity and modifier geometry are proven; old summit extrema are not current terrain. Complete driver group closure and remaining source passes are still needed.'
})
$contract.data_retention.previous_audit=$contract.data_retention.audit
$contract.data_retention.audit=Ref ($prefix+'carrand_data_preservation_v7.json')
$contract.next_work[0]='Build fresh source fields for the retained contact domains, using complete global component extrema and original global noise normalization. Fjord geometry and whole-native lone membership are ready: 100261/20186 fjord cells and 9750/0 remaining lone-upland cells. Evaluate actual lake-island contracts, enclosed gaps and pass treatment in the western domain (74 hill and 364 pass cells), then family blending, stamp-base rise and current lake/valley datum carry. Do not treat source-preparation windows as complete independent driver tiles; close actual driver groups before whole-component fitting and current summit clearance.'
$contract.next_work[-1]='Before delivery compare retained assets with catalogue v7. All 440 prior assets are unchanged and all 449 current assets have matching producer/prior bindings. Keep all failed, partial and superseded generations. Independent backup is not verified.'
Write-New 'ChatGPT/world_model/profiles/carrand_system_contract_v59.json' $contract
$status='**Current Saral integration:** [Contract v59](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v59.json>) maps all nine tributary contacts to three complete original mountain components. Two source domains retain full component context, native lone-cluster membership and fresh fjord geometry; the western domain includes the complete eight-mountain cluster. Actual current source elevations, driver groups, summit clearance and full-stage carving remain. The complete 3,941-feature pack and exact receiving-seal proof remain bound. All 440 prior assets are unchanged (449 now catalogued). No visual decision is pending.'
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md')) {
    $path=Join-Path $taskRoot ('ChatGPT/world_model/'+$name);$text=[IO.File]::ReadAllText($path)
    if([regex]::Matches($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*').Count -ne 1) {throw "Current status marker mismatch: $name"}
    $text=[regex]::Replace($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',$status)
    $text=[regex]::Replace($text,'(?m)^\*\*Data preservation:\*\*[^\r\n]*',{
        param($m) $m.Value.Replace('integrity catalogue v6','integrity catalogue v7').Replace('/evidence/carrand_data_preservation_v6.json','/evidence/carrand_data_preservation_v7.json')
    })
    if($name -eq 'HANDOFF_CARRAND_PILOT.md') {
        $text=[regex]::Replace($text,'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',{
            param($m) $m.Value.Replace('contract v58 for the exact next work','contract v59 for the exact next work')
        })
    }
    [IO.File]::WriteAllText($path,$text,$encoding)
}
$audit=@'


## SI-94: complete original mountain membership and source domains

The immediately preceding goal turn answered the author's rollout-readiness question but did not change artifacts; it is a no-progress turn for the goal audit, with no blocking condition. This continuation revalidated the retained component work and executed the next source jobs. The earlier read-only filename misses (guessed fjord-lones files) were resolved through the actual file inventory; no data substitution followed.

Component v1 maps all nine actual appended-link contacts to complete original lone mountains 100, 103 and 108: 2,978 / 5,621 / 1,670 cells. There are 26 unique mountain-contact cells, all originally dry and unprotected under the real bitmask. These are a different set from the 26 obsolete-seal cells. Pixel counts, bounding boxes, coordinate sums and original height extrema match the whole-sheet component records. Three raw context packs are retained; this certifies identities, not current elevations or summit clearance.

Source support v1 streams the complete original partition and component identities. Mountains 100 and 108 belong to accepted lone-cluster 52, containing eight lones, so its full bounds are included in the western source domain [1209,1779,3535,4256]. The eastern source domain [1469,1681,4210,4444] contains complete mountain 103. All five previously recorded component families replay exactly; the earlier raw arrays remain exact inside these domains. Complete global extrema are available for neighbouring components even where the preparation boundary clips them. These are source-preparation domains, not proven independently draining driver tiles.

## SI-95: actual modifier ownership and full-native membership replay

Both domains contain active authored fjord terrain: 100,261 and 20,186 eligible cells. Neither intersects a bound rough-region support rectangle. The western domain also has 74 hill cells, 364 pass cells and several original lake-island bodies; their actual source passes still need evaluation. The eastern domain is on the main land body. Do not generalize older Saral absence proofs to these locations.

Membership v1 executes the existing whole-sheet strip algorithm for the new domains. Its current C29 lone-upland branch matches the previously verified source branch exactly; all global cluster records and normalization replay. Target mountains 100/108 map to accepted group 52, whose entire membership is retained. Mountain 103 maps to rejected single-lone candidate 61; it gains no lone-cluster upland. With fjord precedence applied, the remaining lone-upland eligibility is 9,750 cells in the western domain and zero in the eastern. Other accepted groups partly touch the western preparation boundary; no completed driver-group claim is made.

## SI-96: fresh fjord geometry, two preserved refusals and correction

Geometry v1 stops normally before computation: the new AST signature checker assumes FJ_MEAN and FJ_PEAK are separate assignment statements, but the original source uses one tuple assignment. V2 inspects tuple targets correctly and confirms the actual C29 fjord branch and target constants match the verified prior source. It then refuses the larger western domain because the earlier 128-cell water-search guarantee is insufficient under its conservative maximum-distance test. Both exit-1 receipts and immutable source snapshots remain; neither is a native fault or a terrain output.

V3 expands the search to 256 cells and proves each cell's selected nearest-water distance is strictly below its lower bound to every omitted source cell. Minimum proof margins are 94.1933662285 and 141.891355668 native pixels; maximum selected water distances are 166.652332717 and 115.108644332. It retains the original whole-region axis with matching input identities, replays full-native stamp-density normalization, and reproduces every earlier Osul geometry array exactly. All 17 checks pass. The two new packs retain profile coordinates, inland taper, receiving-water distance, normalized stamp density and fjord eligibility.

The initial fjord summit rule cannot raise these three original summit targets because all exceed its 2,500 m upper bound. That is not current summit approval: later stamp-base rise, separate lake datum carry, driver growth and fitting can change their targets and shape. No noise was locally renormalized, source input changed or channel geometry moved.

## SI-97: preservation and continuation

PowerShell/.NET catalogue v7 verifies all 440 prior retained assets unchanged and all nine new arrays against their producer bindings: 449 assets, 299 NPY/NPZ containers, 84 checkpoint blobs and 66 plates, totaling 197,106,822 bytes. All 449 bindings and the same two original inputs match. This is local integrity evidence, not a new numerical/header audit or independent backup.

The six retained bounded receipts covering the uncommitted component work and this continuation are terminal with zero active processes: four passes and two diagnosed normal refusals. The existing serial one-CPU / 256 MiB / 120 s / 8 MiB policy is unchanged. No new native fault, installation, deletion or terrain adoption occurred.

Contract v59 retains every author approval. Next build actual current source fields from these complete identities, globally normalized source texture and prepared fjord/lone geometry; evaluate islands, passes and enclosed gaps where present; apply source blending, base rise and individual lake/valley carry. Then close real driver groups, run growth and whole-component fits, and test current summit/bed clearance. Full-feature glacial context, downstream terrain survival, water accounting, recovery and other-plate proofs remain. No new visual decision is pending.
'@
$path=Join-Path $taskRoot 'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md'
[IO.File]::AppendAllText($path,$audit.Replace("`r`n","`n").Replace("`n","`r`n")+"`r`n",$encoding)
$run=@'


## Complete contact-mountain source preparation

Contract v59 binds exact component membership, complete source domains, whole-native lone-cluster membership and fjord geometry. All jobs used the unchanged serial limits; two normal failed checks were diagnosed and retained as separate generations. Source windows are not independently draining driver tiles. Complete actual group boundaries before growth/fitting, and do not infer current summit safety from original source extrema or the initial fjord height bound. Catalogue v7 is the next retention comparison: 449 assets, with all 440 prior assets unchanged and nine new arrays bound.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/RUN_CONTROL.md'),$run.Replace("`r`n","`n").Replace("`n","`r`n")+"`r`n",$encoding)
@{contract='v59';assets=$preservation.summary.asset_count;passed_jobs=$good.Count;retained_normal_failures=2}|ConvertTo-Json
