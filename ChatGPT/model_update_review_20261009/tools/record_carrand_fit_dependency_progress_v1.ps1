$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$enc=[Text.UTF8Encoding]::new($false);$cache=@{}
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json -AsHashtable}
function Ref($p){$f=Join-Path $taskRoot $p;if(!$cache.ContainsKey($f)){$cache[$f]=@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}};$cache[$f]}
function Check($r){$now=Ref $r.path;if($now.sha256 -ne $r.sha256 -or ($null -ne $r.bytes -and $now.bytes -ne $r.bytes)){throw ('Changed saved input '+$r.path)}}
function Write-New($p,$v){$s=[IO.File]::Open((Join-Path $taskRoot $p),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,$enc);try{$w.Write(($v|ConvertTo-Json -Depth 100))}finally{$w.Dispose()}}
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/'
$jobs=@();$controls=@{}
foreach($name in @('carrand_fit_growth_dependencies_v1','carrand_fit_growth_dependencies_verified_v1','carrand_missing_fit_controls_v1')){
 $r=Read-Json ($e+$name+'.json');if(!$r.passed -or $r.accounting.active_processes -ne 0 -or $r.changed.Count -ne 0){throw 'Dependency job not terminal/passing'}
 Check $r.result.control;$c=Read-Json $r.result.control.path;if(!$c.passed){throw 'Dependency control failed'}
 if($c.payload){Check $c.payload};$controls[$name]=$c
 $jobs+=@{receipt=(Ref ($e+$name+'.json'));control=$r.result.control;seconds=$r.seconds;peak_memory_bytes=$r.accounting.reported_peak_job_memory_bytes;output_bytes=$r.final_output_bytes}
}
$map=$controls.carrand_fit_growth_dependencies_v1;$physical=$controls.carrand_missing_fit_controls_v1
if($map.source_regions.Count -ne 67 -or $physical.current_northern_missing_land_cells -ne 0 -or $physical.approved_water_cells -ne 4 -or $physical.remaining_nonfixed_source_fit_cells -ne 2949664){throw 'Dependency counts differ'}
$presPath=$e+'carrand_data_preservation_v31.json';$pres=Read-Json $presPath
if(!$pres.passed -or $pres.summary.asset_count -ne $pres.summary.matching_existing_binding){throw 'Preservation incomplete'}
foreach($r in @($pres.assets)+@($pres.original_inputs)){Check $r}
$resumePath=$e+'carrand_chain_hold_fitdeps_v1_resumed.json';$resume=Read-Json $resumePath
if(!$resume.applied -or !$resume.same_controller_resumed -or $resume.worker_or_launcher_suspended){throw 'Controller not resumed'}
$chain=$e+'carrand_northern_growth_chain_v1';$start=Read-Json ($chain+'/START.json');$proc=Get-Process -Id $start.controller_pid -ErrorAction Stop
if($proc.Id -ne $resume.controller_pid -or $proc.StartTime.ToUniversalTime().Ticks -ne ([datetime]$resume.controller_start_utc).ToUniversalTime().Ticks){throw 'Controller identity changed'}
foreach($r in $start.sources){Check $r}
if((Test-Path -LiteralPath (Join-Path $taskRoot ($chain+'/STOPPED.json'))) -or (Test-Path -LiteralPath (Join-Path $taskRoot ($chain+'/COMPLETE.json')))){throw 'Chain terminal; refresh state'}
if(!(Test-Path -LiteralPath (Join-Path $taskRoot ($chain+'/STEP_012_START.json')))){throw 'Resumed chain did not advance'}
$lastFile=Get-ChildItem -LiteralPath (Join-Path $taskRoot $chain) -Filter 'STEP_*_RESULT.json' -File|Sort-Object Name|Select-Object -Last 1
$lastPath=$lastFile.FullName.Substring($taskRoot.Length+1).Replace('\','/');$last=Read-Json $lastPath
foreach($r in @($last.receipt,$last.control,$last.checkpoint,$last.commit,$last.parent_link)){Check $r}
$finding=@{
 schema='carrand-fit-dependency-progress-v1';passed=$true;written_utc=[DateTime]::UtcNow.ToString('o');previous_goal_turn_classification='progress: original-return proof, actual fit inventory, stable retention and resumed growth committed as 7b538dd'
 jobs=$jobs
 source_dependency_counts=@{required_source_fit_cells=5069775;already_owned_source_fit_cells=2120107;initial_missing_source_fit_cells=2949668;initial_growth_regions=67;held_pass_controls=18;source_cells_in_all_required_initial_regions=7064744;source_regions_with_held_passes=@(121,143);remaining_nonfixed_source_fit_cells=2949664;remaining_initial_regions=66;actual_post_saddle_membership_proven=$false}
 fixed_water_reconciliation=@{excluded_source_fit_cells=4;current_initial_region=4;all_four_are_approved_falls_water=$true;matches_previous_fixed_exclusion_indices=$true;missing_current_region_land_cells=0;new_physical_water_or_island_created=$false;current_growth_inputs_changed=$false;scope='Source-stage fit counts include four approved water exclusions. They are not terrain to grow or missing dry land.'}
 next_source_preparation=@{initial_region=12;initial_source_cells=1547312;needed_fit_cells=1503462;source_buffer_bbox=@(264,1752,4411,7261);conservative_native_buffer_cells=4240800;held_pass_contacts=@();prepared_worker=(Ref ($t+'plan_carrand_fit_region_source_v1.py'));queued_profile=(Ref ($p+'carrand_fit_region_012_source_plan_v1.json'));numerically_executed=$false;scope='Complete source membership and physical-control planning is prepared only. Full numeric source context, actual D47 preparation, final grouping, resampling and measured solve resources remain mandatory before additional erosion.'}
 preservation=@{catalogue=(Ref $presPath);assets_verified=$pres.summary.asset_count;bytes=$pres.summary.bytes;originals_verified=2;stable_snapshot_through_step=11;all_assets_bound=$true;active_later_outputs_not_in_complete_snapshot=$true;independent_backup_verified=$false}
 controller=@{pid=$proc.Id;start_time_utc=$proc.StartTime.ToUniversalTime().ToString('o');observed_live=$true;latest_completed=$last.step;latest_result=(Ref $lastPath);hold=(Ref ($e+'carrand_chain_hold_fitdeps_v1.json'));resume=(Ref $resumePath);active_sources_unchanged=$true;worker_or_launcher_interrupted=$false}
 terrain_complete=$false;whole_fits_complete=$false;hydrology_complete=$false;new_author_decision_required=$false
}
$findingPath=$e+'carrand_fit_dependency_progress_v1.json';Write-New $findingPath $finding
$contract=Read-Json ($p+'carrand_system_contract_v82.json');$contract.supersedes=Ref ($p+'carrand_system_contract_v82.json')
$contract.status='Northern raw growth continues. Every missing source fit member is mapped and independently checked against complete initial growth regions; four are existing Falls water exclusions, leaving 2,949,664 nonfixed source fit cells across 66 other initial regions. Actual saddle preparation, complete numeric source/growth and final whole fits remain. All 1,019 retained assets and both originals pass catalogue v31. No approved terrain or current growth input changed.'
$contract.fit_dependency_progress_v83=Ref $findingPath
$contract.next_work[0]='Confirm the live controller PID/start and chain terminal/result records; continue the same serial northern growth through 300. At a free serial slot, run the queued source plan for initial dependency region 12, then export and verify its complete numeric source context using the existing current-datum reader. Its source count is 1,547,312 cells with no held-saddle contacts; actual driver grouping and solve resources must still be proved. Other required initial regions include 121 and 143 with 18 held-pass controls. Four source-count gaps inside the running region are already-approved Falls water and must stay excluded. Build full native raw return only after all inherited steps pass; complete actual full-fit memberships and required growth before any group statistics or final terrain fit.'
Write-New ($p+'carrand_system_contract_v83.json') $contract
$status='**Current Saral integration:** [Contract v83](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v83.json>) records verified source-fit dependencies: 2,949,664 nonfixed cells remain across 66 other initial growth regions. Four apparent gaps in the current region are exactly the approved Falls water exclusions, with no missing dry land. The same serial northern growth controller is running; source planning for dependency region 12 is queued. Actual saddle preparation, complete source/growth, whole fits, remaining terrain stages, review and hydrology remain.'
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md')){
 $file=Join-Path $taskRoot ('ChatGPT/world_model/'+$name);$text=[IO.File]::ReadAllText($file)
 if([regex]::Matches($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*').Count -ne 1){throw 'Current marker mismatch'}
 $text=[regex]::Replace($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',$status)
 $text=[regex]::Replace($text,'\[integrity catalogue v\d+\]\(<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v\d+\.json>\)','[integrity catalogue v31](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v31.json>)')
 if($name -eq 'HANDOFF_CARRAND_PILOT.md'){$text=[regex]::Replace($text,'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*','**Runtime follow-up:** Contract v83 / SI-196–198: the same controller (PID 51192, created 2026-10-12T23:23:14.4074856Z) resumed after step eleven, dependency mapping/verification, current-control classification and stable catalogue v31. Observe its actual live handle and STOPPED/COMPLETE/results before any launch. The queued region-12 source-plan profile has not run; use a free serial slot and preserve exact source context, physical exclusions and inherited preparation. Current policy remains 600 seconds / four cores / 12 decimal GB / 256 MiB, serial, one attempt and no automatic retries. No final fit or new terrain approval is claimed.')}
 [IO.File]::WriteAllText($file,$text,$enc)
}
$audit=@"


## SI-196: complete source-fit growth dependencies mapped and independently checked

The producer reproduces all original full-native source-region labels, bounds, counts and first cells against the preserved streaming topology. All 5,069,775 required source fit cells are mapped to complete initial erosion regions; 2,120,107 are in the current ownership and 2,949,668 are outside it. The independent verifier reconstructs the entire missing-index set from global source groups and current ownership, then uses separate per-component Euclidean distance transforms to verify every missing member's region. Both pass all eight checks.

The 67 required initial regions contain 7,064,744 source-domain cells. Eighteen held-saddle controls touch two regions (121 and 143); their conservative contact closure adds no further initial region. Actual fixed-control exclusions and D47 saddle preparation can change final ownership/topology, so this is a source dependency inventory, not an admission to erosion. Source region 12 is the next prepared source-plan target: 1,547,312 source cells, 1,503,462 required fit cells, a conservative 4,240,800-cell buffer and no held-saddle contacts. Its queued planner has syntax/source checks only and has not run. Complete numeric context, actual driver grouping, geometry and measured solve resources remain required.

## SI-197: four apparent missing fit members are approved Falls water

Every one of the 2,949,668 missing source fit cells was sampled through the bound current terrain reader. All nine checks pass: exactly four are approved Falls water, zero are islands, and none of the remaining cells intersects a bank, valley-grade or finite reader-floor control. The four native indices equal the previously preserved northern fixed exclusions exactly. They are not missing land and must never be added to erosion or dry group statistics. No current northern land is missing; 2,949,664 nonfixed source-fit cells remain in 66 other initial regions. Registered datum and scaffold floors are separate source-assembly inputs and must still be applied; the zero reader-floor count is not a claim that those other controls are absent.

## SI-198: serial boundary, stable retention and continuing growth

The controller shell was held while step eleven's numerical worker completed normally. The dependency producer, independent verifier and approved-control classifier then ran serially under unchanged scoped bounds. Catalogue v31 verifies 1,019 assets / 2,817,735,263 bytes (817 array containers, 136 checkpoint blobs, 66 images), all with matching prior/producer bindings, plus both unchanged original inputs. The same controller resumed and step twelve started; all its pinned sources remain unchanged. Latest completed result at this documentation snapshot is step $($last.step). Later active outputs are verified by the chain and are outside this stable catalogue. No terrain worker was interrupted, no automatic retry occurred and no geography decision changed. Contract v83 preserves this progress and the region-12 preparation queue. Full terrain and hydrology remain unfinished.
"@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md'),$audit,$enc)
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/RUN_CONTROL.md'),"`n`n## 12 October evening: complete source-fit dependency inventory`n`nContract v83 / SI-196–198: source dependency mapping and independent verification pass. Four apparent missing members equal existing approved Falls water; 2,949,664 nonfixed source fit members remain in 66 other initial erosion regions. Region 12 has no held-pass contacts and a prepared, unexecuted source planner. Preserve exact source/current-datum context before D47 preparation. Controller PID 51192 resumed after the serial proof slot; always check its actual live handle and terminal records before launches. Catalogue v31 covers 1,019 unchanged/bound assets and both originals through step eleven, not later changing work directories. This remains preparation and raw growth, not final terrain or hydrology.`n",$enc)
@{passed=$true;contract='v83';live_controller=$proc.Id;last_completed=$last.step;retained_assets=$pres.summary.asset_count;missing_nonfixed_fit_cells=2949664}|ConvertTo-Json
