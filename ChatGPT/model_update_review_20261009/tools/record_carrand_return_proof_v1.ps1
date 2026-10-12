$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$enc=[Text.UTF8Encoding]::new($false);$cache=@{}
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json -AsHashtable}
function Ref($p){$f=Join-Path $taskRoot $p;if(!$cache.ContainsKey($f)){$cache[$f]=@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}};$cache[$f]}
function Check($r){$now=Ref $r.path;if($now.sha256 -ne $r.sha256 -or ($null -ne $r.bytes -and $now.bytes -ne $r.bytes)){throw ('Changed saved input '+$r.path)}}
function Write-New($p,$v){$s=[IO.File]::Open((Join-Path $taskRoot $p),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,$enc);try{$w.Write(($v|ConvertTo-Json -Depth 100))}finally{$w.Dispose()}}
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/'
$receipts=@{};$controls=@{}
foreach($name in @('carrand_return_rounding_verified_v1','carrand_postgrowth_groups_v1')){
 $r=Read-Json ($e+$name+'.json');if(!$r.passed -or $r.accounting.active_processes -ne 0 -or $r.changed.Count -ne 0){throw 'Numerical proof receipt failed'}
 Check $r.result.control;$c=Read-Json $r.result.control.path;if(!$c.passed){throw 'Numerical control failed'};Check $c.payload
 $receipts[$name]=Ref ($e+$name+'.json');$controls[$name]=$c
}
$round=$controls.carrand_return_rounding_verified_v1;$groups=$controls.carrand_postgrowth_groups_v1
if(!$round.original_dtype_return_verified -or $round.minimum_actual_native_margin_m -le 0 -or $round.growth_inputs_changed){throw 'Return rounding not resolved'}
$presPath=$e+'carrand_data_preservation_v30.json';$pres=Read-Json $presPath
if(!$pres.passed -or $pres.summary.matching_existing_binding -ne $pres.summary.asset_count){throw 'Preservation incomplete'}
foreach($r in @($pres.assets)+@($pres.original_inputs)){Check $r}
$holdPath=$e+'carrand_chain_hold_rounding_v1.json';$resumePath=$e+'carrand_chain_hold_rounding_v1_resumed.json';$hold=Read-Json $holdPath;$resume=Read-Json $resumePath
if(!$resume.applied -or !$resume.same_controller_resumed -or $resume.worker_or_launcher_suspended){throw 'Controller resume not confirmed'}
$chain=$e+'carrand_northern_growth_chain_v1';$start=Read-Json ($chain+'/START.json');$process=Get-Process -Id $start.controller_pid -ErrorAction Stop
if($process.Id -ne $hold.controller_pid -or $process.StartTime.ToUniversalTime().Ticks -ne ([datetime]$hold.controller_start_utc).ToUniversalTime().Ticks){throw 'Controller identity mismatch'}
if((Test-Path -LiteralPath (Join-Path $taskRoot ($chain+'/STOPPED.json'))) -or (Test-Path -LiteralPath (Join-Path $taskRoot ($chain+'/COMPLETE.json')))){throw 'Chain terminal; refresh state'}
foreach($r in $start.sources){Check $r}
if(!(Test-Path -LiteralPath (Join-Path $taskRoot ($chain+'/STEP_009_START.json')))){throw 'Resumed controller did not advance'}
$finished=@();foreach($file in @(Get-ChildItem -LiteralPath (Join-Path $taskRoot $chain) -Filter 'STEP_*_RESULT.json' -File|Sort-Object Name)){
 $rel=$file.FullName.Substring($taskRoot.Length+1).Replace('\','/');$r=Read-Json $rel
 foreach($ref in @($r.receipt,$r.control,$r.checkpoint,$r.commit,$r.parent_link)){Check $ref}
 $rr=Read-Json $r.receipt.path;$cc=Read-Json $r.control.path
 if(!$rr.passed -or $rr.accounting.active_processes -ne 0 -or !$cc.passed -or $cc.completed_steps -ne $r.step){throw 'Completed growth result invalid'}
 $finished+=@{step=$r.step;result=(Ref $rel);receipt=$r.receipt;control=$r.control;checkpoint=$r.checkpoint}
}
$finding=@{
 schema='carrand-return-proof-and-membership-v1';passed=$true;written_utc=[DateTime]::UtcNow.ToString('o')
 return_proof=@{receipt=$receipts.carrand_return_rounding_verified_v1;control=(Ref ($e+'carrand_return_rounding_verified_v1.work/CARRAND_RETURN_ROUNDING_VERIFIED_v1.json'));checks_passed=7;native_floor_cells=1555;model_floor_cells=9412;minimum_margin_m=$round.minimum_actual_native_margin_m;maximum_difference_from_previous_check_m=$round.maximum_change_from_previous_return_check_m;original_dtype_return_verified=$true;growth_inputs_changed=$false;complete_native_raw_return_performed=$false}
 fit_membership=@{receipt=$receipts.carrand_postgrowth_groups_v1;control=(Ref ($e+'carrand_postgrowth_groups_v1.work/CARRAND_POSTGROWTH_GROUPS_v1.json'));checks_passed=7;owned_cells=$groups.owned_cells;owned_upland_cells=$groups.owned_upland_cells;owned_non_upland_cells=$groups.owned_non_upland_cells;owned_groups=$groups.owned_group_count;required_source_groups=$groups.required_source_group_count;absent_groups=$groups.absent_group_count;matching_source_counts=$groups.source_plan_groups_with_matching_owned_count;whole_groups_certified=$false;whole_fits_complete=$false}
 controller_hold=@{hold=(Ref $holdPath);resume=(Ref $resumePath);reason='Free the serial slot after step eight completed normally, run both queued proofs and a stable preservation audit, then resume the same shell.';first_source=(Ref ($t+'control_carrand_chain_hold_v1.ps1'));fixed_source=(Ref ($t+'control_carrand_chain_hold_v2.ps1'));first_attempt_failure='PowerShell parsed the JSON timestamp as DateTime; comparing it with the ISO string failed the identity guard before any OS action. The preserved v2 compares exact UTC ticks. No worker or launcher was suspended.';first_attempt_applied=$false;worker_interrupted=$false;same_controller_resumed=$true}
 preservation=@{catalogue=(Ref $presPath);assets_verified=$pres.summary.asset_count;bytes=$pres.summary.bytes;originals_verified=2;stable_snapshot_through_step=8;all_assets_have_producer_or_prior_binding=$true;later_live_outputs_excluded_from_complete_catalogue=$true;independent_backup_verified=$false}
 live_controller=@{pid=$process.Id;start_utc=$process.StartTime.ToUniversalTime().ToString('o');observed_live=$true;completed_at_snapshot=$finished[-1].step;next_boundary_source_checks_unchanged=$true}
 completed_chain_results=$finished
 terrain_complete=$false;hydrology_complete=$false;new_terrain_decision_required=$false
 scope='Original native-return shore proof and actual prepared-tile membership verified. Raw growth continues; no partial group is certified for whole fitting. Final native terrain, complete support growth, remaining terrain stages, review and hydrology are unfinished.'
}
$findingPath=$e+'carrand_return_proof_progress_v1.json';Write-New $findingPath $finding
$contract=Read-Json ($p+'carrand_system_contract_v81.json');$contract.supersedes=Ref ($p+'carrand_system_contract_v81.json')
$contract.status='Original float32-delivery native-return shore proof passed without changing growth inputs. Actual prepared-tile fit membership is inventoried; complete neighbouring groups and raw growth are still required. The same serial controller resumed after both proofs and a stable 1,011-asset integrity audit. Full terrain and hydrology remain unfinished.'
$contract.return_proof_progress_v82=Ref $findingPath
$contract.next_work[0]='Observe the existing pinned controller and latest completed/terminal records; do not duplicate it. Finish inherited raw steps through 300. Exact original return-floor proof is now passed. After complete raw growth, build and independently verify the full native raw return. Complete the actual prepared memberships and growth of all required neighbouring fit groups before group statistics, carries or final local fits. Five matching source counts are not by themselves full-fit admission. Preserve the source order and validate shore constraints inside later lowering transforms.'
Write-New ($p+'carrand_system_contract_v82.json') $contract
$status='**Current Saral integration:** [Contract v82](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v82.json>) records a passed proof of the original float32-delivery return: all 1,555 native shore floors retain at least 0.00994873 m clearance on the limiting surface. The prepared tile contains 28 of 51 required source groups; only five have matching source counts, which does not yet admit whole fits. The same serial growth controller is running. Final native terrain, complete fitting support, remaining stages, review and hydrology remain.'
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md')){
 $file=Join-Path $taskRoot ('ChatGPT/world_model/'+$name);$text=[IO.File]::ReadAllText($file)
 if([regex]::Matches($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*').Count -ne 1){throw 'Current marker mismatch'}
 $text=[regex]::Replace($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',$status)
 $text=[regex]::Replace($text,'\[integrity catalogue v\d+\]\(<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v\d+\.json>\)','[integrity catalogue v30](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v30.json>)')
 if($name -eq 'HANDOFF_CARRAND_PILOT.md'){$text=[regex]::Replace($text,'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*','**Runtime follow-up:** Contract v82 / SI-193–195: the exact original return-floor proof and actual owned fit-group inventory passed in a free serial slot. Controller PID 51192 was held at the shell only while step eight finished, then resumed after the two proofs and catalogue v30. The resumed marker exists and step nine started. Always confirm the live PID/start time and STOPPED/COMPLETE/results before launching. Current policy remains 600 seconds / four cores / 12 decimal GB / 256 MiB, serial, one attempt and no automatic retries. Complete raw growth and all actual whole-fit support remain required.')}
 [IO.File]::WriteAllText($file,$text,$enc)
}
$audit=@"


## SI-193: original native-return floor proof passed

The queued return-rounding proof completed in 2.458 seconds, peak 836,259,840 bytes, with all seven checks passing. It executes D47's original return AST after the engine-delivery float32 boundary and independently evaluates every positive Gaussian/linear contribution. All 1,555 native shore floors are preserved on the simultaneous limiting surface of 9,412 model-floor cells; minimum clearance is 0.00994873046875 m. The earlier float64-direct check differs by at most 0.0001220703125 m. SI-190's proof omission is resolved without changing any growth input, raw state, floor or physical terrain choice. Full native raw return after all 300 steps has not yet run.

## SI-194: actual prepared fit membership quantified

The prepared-tile inventory passes all seven checks. Of 2,383,909 owned cells, 2,120,107 belong to 28 upland groups and 263,802 are non-upland. Twenty-three of the 51 required source groups have no owned members in this tile. Only groups 64, 65, 66, 10050 and 10052 match their complete source-plan counts. Matching counts alone are not complete prepared-domain/growth proof. For example, group 67's source bounding box fits in the tile, but 21,797 of its eligible cells are held context, not owned growth. This confirms why bounding-box containment must not admit whole means, percentiles or final fits. The saved membership payload retains every owned native index, source group/type, class and prepared clock for future joins. All whole-fit admissions remain closed.

## SI-195: safe controller boundary, timestamp guard fix and preservation

The first controller-hold helper rejected an ISO-string versus auto-parsed DateTime comparison before calling any OS process-control function. Its source is preserved. The v2 helper compares exact UTC ticks, verifies PID/start identity, and suspends only the orchestration shell. The active numerical step eight completed normally under its unchanged deadline. Both short proofs and catalogue v30 ran while the numerical slot was free. The same controller was resumed, its resume marker saved, and step nine started. No numerical worker was interrupted or retried; no active source/policy changed.

Catalogue v30 verifies 1,011 assets / 2,357,218,686 bytes: 815 array containers, 130 checkpoint blobs and 66 images, plus both original inputs. All 997 earlier assets match; all 1,011 have matching producer or prior-catalogue bindings. Audit v25 includes completed chain jobs even when their metadata was committed before the previous asset catalogue, and rejects an asset without a binding. Later live outputs are outside this stable snapshot and are verified at each chain boundary. Preservation is not an independent backup. Contract v82 records these results and the observed continued growth through step $($finished[-1].step); final terrain and hydrology are unfinished.
"@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md'),$audit,$enc)
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/RUN_CONTROL.md'),"`n`n## 12 October: exact return proof passed; serial growth resumed`n`nContract v82 / SI-193–195: the original intermediate float32 rounding is now included and all native shore-floor bounds pass on the limiting surface. The actual fit membership contains 28 of 51 required source groups; complete external preparation/growth still precedes whole fits. Controller PID 51192 resumed after step eight, both proofs and stable catalogue v30 (1,011 assets, both originals unchanged). Check the process start identity and chain terminal/result records before any launch. Do not overlap jobs or replace held context with invented grown group data.`n",$enc)
@{passed=$true;contract='v82';live_controller=$process.Id;completed_at_snapshot=$finished[-1].step;assets_reverified=$pres.summary.asset_count;return_proof_passed=$true}|ConvertTo-Json
