$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
$taskE='ChatGPT/world_model/evidence/'
$taskP='ChatGPT/world_model/profiles/'
function Read-TaskJson([string]$Rel){return ([IO.File]::ReadAllText((Join-Path $taskRoot $Rel))|ConvertFrom-Json -AsHashtable -DateKind String)}
function Task-Ref([string]$Rel){$p=Join-Path $taskRoot $Rel;$f=Get-Item -LiteralPath $p;return [ordered]@{path=$Rel;bytes=$f.Length;sha256=(Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.ToLowerInvariant()}}
function Write-TaskJson([string]$Rel,$Value){$s=[IO.File]::Open((Join-Path $taskRoot $Rel),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None);$w=[IO.StreamWriter]::new($s,[Text.UTF8Encoding]::new($false));try{$w.Write(($Value|ConvertTo-Json -Depth 100));$w.Write("`n")}finally{$w.Dispose()}}
$taskReceipt=Read-TaskJson ($taskE+'carrand_prepared_fit_membership_verified_v1.json')
if(!$taskReceipt.passed -or $taskReceipt.accounting.active_processes -ne 0 -or $taskReceipt.changed.Count){throw 'Independent membership proof not terminal and passing'}
$taskProof=Read-TaskJson $taskReceipt.result.control.path
if(!$taskProof.full_prepared_fit_membership_complete -or @($taskProof.checks.Values|Where-Object{!$_}).Count){throw 'Independent membership gate failed'}
$taskAudit=Read-TaskJson ($taskE+'carrand_data_preservation_v51.json')
if(!$taskAudit.passed -or $taskAudit.failures.Count){throw 'Preservation audit failed'}
$taskIds=@{40240=134363472110596369L;40604=134363406031906880L;4500=134363345526766463L;28784=134363304090507367L}
foreach($taskPid in $taskIds.Keys){if((Get-Process -Id $taskPid).StartTime.ToUniversalTime().ToFileTimeUtc() -ne $taskIds[$taskPid]){throw 'Controller identity changed'}}
$taskAck=Read-TaskJson ($taskE+'carrand_small_growth_chain_v1/ACK_carrand_prepared_membership_v1.json')
if($taskAck.next_region -ne 16 -or $taskAck.worker_active){throw 'Unexpected child boundary'}
$taskProgress=[ordered]@{schema='carrand-prepared-membership-progress-v1';written_utc=[DateTime]::UtcNow.ToString('o');previous_goal_turn_classification='Verified wait: live erosion controller and first running-region checkpoints inspected during the status request. This turn completed Region5 and established independent complete prepared fitting membership.';candidate=(Task-Ref ($taskE+'carrand_prepared_fit_membership_v2.json'));verified_receipt=(Task-Ref ($taskE+'carrand_prepared_fit_membership_verified_v1.json'));verification=$taskReceipt.result.control;actual_prepared_fit_cells=$taskProof.actual_prepared_fit_cells;prepared_regions=67;fit_groups=51;excluded_cells=$taskProof.excluded_physical_controls;data_preservation=(Task-Ref ($taskE+'carrand_data_preservation_v51.json'));region5=(Task-Ref ($taskE+'carrand_small_growth_chain_v1/REGION_005_RESULT.json'));completed_small_regions=@(66,7,5);remaining_small_regions=60;boundary_ack=(Task-Ref ($taskE+'carrand_small_growth_chain_v1/ACK_carrand_prepared_membership_v1.json'));profile_setup_refusal=(Task-Ref ($taskE+'carrand_prepared_membership_profile_refusal_v1.json'));source_terrain_changed=$false;whole_fits_complete=$false;terrain_complete=$false;hydrology_complete=$false}
$taskProgressPath=$taskE+'carrand_prepared_membership_progress_v1.json'
Write-TaskJson $taskProgressPath $taskProgress
$taskOldPath=$taskP+'carrand_system_contract_v102.json';$taskOld=Read-TaskJson $taskOldPath;$taskNew=Read-TaskJson $taskOldPath
$taskNew.supersedes=Task-Ref $taskOldPath
$taskNew.status='All67 prepared growth regions now have independently verified exact fitting membership: 5,069,771 cells in51 groups. Four source-plan cells are approved water, protected in every covering preparation. Small Regions66,7,5 have finished300 steps. Resume the60 remaining smaller regions at16 after bounded delivery; parent holds stay. Raw growth, native return, spatial fitting context, whole fits, terrain integration and hydrology remain incomplete.'
$taskNew.prepared_fit_membership_v103=[ordered]@{progress=(Task-Ref $taskProgressPath);verification=$taskReceipt.result.control;native_membership=$taskProof.native_membership;full_prepared_fit_membership_complete=$true;whole_fits_complete=$false;raw_growth_complete=$false;preservation=$taskProgress.data_preservation;next_region=16;remaining_small_regions=60;author_geography_changed=$false}
$taskNew.next_work[0]='Complete bounded metadata verification and local delivery of the prepared-membership milestone, then release only controller40240 HOLD_carrand_prepared_membership_v1 at Region16. It finishes the60 remaining small regions before automatically resuming Region12194, then Region14358 and northern32. Region12 still needs its remaining298 steps. Prepare complete native return and spatial fitting operands from exact saved membership; do not fit unfinished raw growth or use cropped support.'
foreach($taskKey in $taskOld.Keys){if($taskKey -notin @('supersedes','status','next_work')){if(($taskOld[$taskKey]|ConvertTo-Json -Depth 100 -Compress) -cne ($taskNew[$taskKey]|ConvertTo-Json -Depth 100 -Compress)){throw ('Unintended contract change: '+$taskKey)}}}
Write-TaskJson ($taskP+'carrand_system_contract_v103.json') $taskNew
$taskStatus='**Current Saral integration:** [Contract v103](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v103.json>) binds independently verified membership of all 51 fitting groups across all 67 prepared growth regions: 5,069,771 cells. Four omitted source-plan cells are approved water, protected in both covering preparations. Small Regions 66, 7 and 5 have completed 300 steps each; 60 remain. Native return, spatial fit context, whole fits, remaining terrain stages, review and hydrology remain incomplete.'
$taskRuntime='**Runtime follow-up:** Contract v103 / SI-278–279. Controller 40240 (FILETIME 134363472110596369) is held at Region 16 by HOLD_carrand_prepared_membership_v1. After bounded metadata verification and local delivery, release only that hold. The controller then completes the 60 remaining small regions before releasing Region 121 at step 94; later parents remain held. Region 121 is 93/600, Region 143 is 57/600, northern is 31/300 and Region 12 is 2/300. Exact RELEASE/RESULT records supersede this checkpoint description. Native metadata fault cause remains unverified; no direct unbounded metadata publication or automatic numerical retry.'
foreach($taskName in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md')){
    $taskPath=Join-Path $taskRoot ('ChatGPT/world_model/'+$taskName);$taskText=[IO.File]::ReadAllText($taskPath,[Text.Encoding]::UTF8)
    if([regex]::Matches($taskText,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*').Count -ne 1){throw 'Unexpected status line count'}
    $taskText=[regex]::Replace($taskText,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',$taskStatus)
    if($taskName -eq 'HANDOFF_CARRAND_PILOT.md'){$taskText=[regex]::Replace($taskText,'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',$taskRuntime)}
    $taskText=$taskText.Replace('integrity catalogue v50','integrity catalogue v51').Replace('evidence/carrand_data_preservation_v50.json','evidence/carrand_data_preservation_v51.json')
    [IO.File]::WriteAllText($taskPath,$taskText,[Text.UTF8Encoding]::new($false))
}
$taskNote=@"

## SI-278: complete actual prepared fitting membership

The previous status turn was a verified wait on live controller 40240. Region 5 then completed 300/300 steps in 592.210 s, retaining six checkpoints, with 223,084,544 bytes reported peak job memory and 11,047,627 output bytes. The child acknowledged the new hold at the Region 16 boundary without interrupting a numerical job. Parent holds and every pinned numerical source remain unchanged.

The new bounded inventory reads all 67 actual prepared ownership masks and their registered source group/type fields. It accounts for 7,069,886 owned growth cells; the 51 selected fitting groups contain 5,069,771 actual prepared cells, versus 5,069,775 in the historical source plan. No owned overlaps or added selected-group cells occur. The four exclusions belong to group 89, native indices 12661204 through 12661207. Independent verification reproduces exact sorted sets and per-region/group counts from prepared masks and full-sheet group/type arrays. Direct physical-control reads identify all four as approved water (historical class 12), protected and unowned in both covering preparations, Regions 4 and 12. All 11 independent checks pass in 3.312 s; the inventory passed in 18.114 s. No terrain, mask, shore, water level or numerical recipe changed.

Complete prepared membership is now proven. It does not prove finished raw growth, native return, complete spatial operands for smoothing/fitting, whole fits, terrain joins or hydrology. Those remain next. The sparse native membership array and exact region dependencies are retained for the real fitting stage.

## SI-279: setup refusal, preservation and continuation

Profile builder v1 was refused before launching any worker because it omitted the preparation policy's required native_source and geometry stage names. Its source and partial dependency file are retained. Builder v2 adds actual passed source and geometry receipt bindings; no gate was removed. Both subsequent numerical jobs passed with zero active workers and unchanged sources. Preservation catalogue v51 verifies all 3,813 assets (14,934,479,472 bytes), including all 3,806 prior assets, 496 checkpoint blobs, the new membership array and both original inputs; no independent backup is claimed.

Contract v103 preserves all prior author decisions and records membership completion, three completed small regions and 60 remaining. Final metadata verification stays inside the owned bounded worker. Commit the stable milestone and release only HOLD_carrand_prepared_membership_v1 at Region 16. Existing controllers handle later parent releases after their full schedules. Do not edit their pinned sources, release parents early or retry numerical/native failures automatically. The earlier metadata native-fault cause remains unverified.
"@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md'),$taskNote,[Text.UTF8Encoding]::new($false))
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/RUN_CONTROL.md'),"`n`n## 13 October: full prepared fitting membership verified`n`nContract v103 / SI-278–279. All 67 preparations and 51 group memberships are independently verified; four source-plan exclusions are approved water. Regions 66, 7 and 5 completed 300 steps. Controller 40240 is held at Region 16 for bounded metadata delivery and a local commit, then resumes its 60 remaining regions. Source pins, parent holds, resource limits and no-retry rules remain intact. Catalogue v51 preserves all 3,813 assets. Exact release/terminal receipts govern live state.`n",[Text.UTF8Encoding]::new($false))
[ordered]@{passed=$true;contract='v103';membership_cells=$taskProof.actual_prepared_fit_cells;assets=$taskAudit.summary.asset_count;remaining_regions=60}|ConvertTo-Json
