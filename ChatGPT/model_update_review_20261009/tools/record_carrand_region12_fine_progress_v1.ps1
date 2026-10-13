$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$enc=[Text.UTF8Encoding]::new($false);$cache=@{}
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json -AsHashtable}
function Ref($p){$f=Join-Path $taskRoot $p;if(!$cache.ContainsKey($f)){$cache[$f]=@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}};$cache[$f]}
function Check($r){$now=Ref $r.path;if($now.sha256 -ne $r.sha256 -or ($null -ne $r.bytes -and $now.bytes -ne $r.bytes)){throw ('Changed input '+$r.path)}}
function Write-New($p,$v){$s=[IO.File]::Open((Join-Path $taskRoot $p),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,$enc);try{$w.Write(($v|ConvertTo-Json -Depth 100))}finally{$w.Dispose()}}
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/'
$names=@('geometry','fine_start','fine_k','fine_d','fine_u','fine_acc','return_rounding','fine_verified','growth_step','recovery_verified','segment_002')
$jobs=@();$controls=@{}
foreach($suffix in $names){$name='carrand_fit_region_012_'+$suffix+'_v1';$r=Read-Json ($e+$name+'.json');if(!$r.passed -or $r.accounting.active_processes -ne 0 -or $r.changed.Count -ne 0){throw ('Nonpassing job '+$name)};Check $r.result.control;$c=Read-Json $r.result.control.path;if(!$c.passed){throw 'Failed control'};$controls[$suffix]=$c;$jobs+=@{receipt=(Ref ($e+$name+'.json'));control=$r.result.control;seconds=$r.seconds;peak_memory_bytes=$r.accounting.reported_peak_job_memory_bytes;output_bytes=$r.final_output_bytes;checks=$c.checks.Count}}
$fine=$controls.fine_verified;$round=$controls.return_rounding;$first=$controls.growth_step;$second=$controls.segment_002;$recovery=$controls.recovery_verified;$geo=$controls.geometry
if(!$fine.full_resampling_verified -or !$round.original_dtype_return_verified -or !$recovery.full_size_checkpoint_recovery_verified -or !$second.full_growth_step_verified -or $second.completed_steps -ne 2 -or $fine.native_floor_cells -ne 27 -or $fine.model_floor_cells -ne 200){throw 'Proof standing differs'}
foreach($r in @($first.checkpoint,$first.commit,$second.checkpoint,$second.commit,$second.parent_link)){Check $r}
if($first.journal_signature -ne $second.journal_signature -or $first.algorithm_signature -ne $second.algorithm_signature){throw 'Continuation signature changed'}
$presPath=$e+'carrand_data_preservation_v34.json';$pres=Read-Json $presPath
if(!$pres.passed -or $pres.summary.asset_count -ne $pres.summary.matching_existing_binding){throw 'Preservation incomplete'}
foreach($r in @($pres.assets)+@($pres.original_inputs)){Check $r}
$resumePath=$e+'carrand_chain_hold_region12_fine_v1_resumed.json';$resume=Read-Json $resumePath
if(!$resume.applied -or !$resume.same_controller_resumed -or $resume.worker_or_launcher_suspended){throw 'Northern controller not resumed'}
$chain=$e+'carrand_northern_growth_chain_v1';$start=Read-Json ($chain+'/START.json');$proc=Get-Process -Id $start.controller_pid -ErrorAction Stop
if($proc.StartTime.ToUniversalTime().Ticks -ne ([datetime]$resume.controller_start_utc).ToUniversalTime().Ticks){throw 'Controller identity changed'}
foreach($r in $start.sources){Check $r}
if((Test-Path -LiteralPath (Join-Path $taskRoot ($chain+'/STOPPED.json'))) -or (Test-Path -LiteralPath (Join-Path $taskRoot ($chain+'/COMPLETE.json')))){throw 'Chain terminal; refresh state'}
if(!(Test-Path -LiteralPath (Join-Path $taskRoot ($chain+'/STEP_018_START.json')))){throw 'Resumed controller did not advance'}
$lastFile=Get-ChildItem -LiteralPath (Join-Path $taskRoot $chain) -Filter 'STEP_*_RESULT.json' -File|Sort-Object Name|Select-Object -Last 1
$lastPath=$lastFile.FullName.Substring($taskRoot.Length+1).Replace('\','/');$last=Read-Json $lastPath
foreach($r in @($last.receipt,$last.control,$last.checkpoint,$last.commit,$last.parent_link)){Check $r}
$queued=Ref ($p+'carrand_fit_region_012_segment_003_v1.json')
if(Test-Path -LiteralPath (Join-Path $taskRoot ($e+'carrand_fit_region_012_segment_003_v1.json'))){throw 'Queued step already executed; refresh record'}
$finding=@{
 schema='carrand-region12-fine-progress-v1';passed=$true;written_utc=[DateTime]::UtcNow.ToString('o');previous_goal_turn_classification='progress: complete native regional preparation and retained context repairs committed as b0ef499'
 jobs=$jobs;successful_jobs=11;failed_jobs=0
 documentation_setup_issue=@{finding='PowerShell treated a typographic apostrophe in the status string as a quote and rejected the helper before execution.';fix='Removed the apostrophe; no numerical job or documentation write ran in the failed parse.';failed_source=(Ref ($t+'record_carrand_region12_fine_progress_v1_parser_failure.ps1.txt'))}
 fine_grid=@{control=$jobs[7].control;native_bbox=$fine.native_bbox;native_shape=$fine.native_shape;model_shape=$fine.model_shape;model_cells=$fine.model_cells;model_owned_cells=$fine.model_owned_cells;original_driver_replay_checks=$fine.checks.Count;fiso=$geo.fiso;full_resampling_verified=$true;native_floor_cells=27;model_floor_cells=200;rounding_control=$jobs[6].control;minimum_limiting_native_margin_m=$round.minimum_actual_native_margin_m;original_driver_expressions_replayed=$true}
 growth=@{first=$jobs[8];recovery=$jobs[9];second=$jobs[10];completed_steps=2;inherited_total_steps=300;remaining_steps=298;first_checkpoint=$first.checkpoint;latest_checkpoint=$second.checkpoint;latest_commit=$second.commit;parent_link=$second.parent_link;algorithm_signature=$second.algorithm_signature;journal_signature=$second.journal_signature;full_size_exact_recovery=$true;exact_state_supplied_to_next_step=$true;full_history_retained=$true;minimum_native_margin_after_second_m=$second.native_floor_margin_min_m;latest_ledger=$second.latest_ledger;queued_step_three=$queued;queued_step_three_executed=$false;raw_growth_complete=$false}
 preservation=@{catalogue=(Ref $presPath);assets_verified=$pres.summary.asset_count;bytes=$pres.summary.bytes;originals_verified=2;stable_snapshot_through_northern_step=17;stable_region12_steps=2;all_assets_bound=$true;active_later_outputs_not_in_complete_snapshot=$true;independent_backup_verified=$false}
 controller=@{pid=$proc.Id;start_time_utc=$proc.StartTime.ToUniversalTime().ToString('o');observed_live=$true;latest_completed=$last.step;latest_result=(Ref $lastPath);hold=(Ref ($e+'carrand_chain_hold_region12_fine_v1.json'));resume=(Ref $resumePath);active_sources_unchanged=$true;worker_or_launcher_interrupted=$false}
 terrain_complete=$false;whole_fits_complete=$false;hydrology_complete=$false;new_author_decision_required=$false
}
$findingPath=$e+'carrand_region12_fine_progress_v1.json';Write-New $findingPath $finding
$contract=Read-Json ($p+'carrand_system_contract_v85.json');$contract.supersedes=Ref ($p+'carrand_system_contract_v85.json')
$contract.status='Region-12 full fine-grid conversion and actual growth/recovery pilots pass. All 11,842,614 model input cells match the original driver expressions; 200 model bounds protect 27 native constraints through the exact rounded return. Two actual steps retain exact float64 state and complete history. Northern raw growth resumed after step seventeen. Region-12 remaining 298 steps, other fit dependencies, whole fits, final terrain and hydrology remain.'
$contract.region12_fine_growth_progress_v86=Ref $findingPath
$contract.next_work[0]='Confirm the original northern controller PID/start and terminal records; continue that same chain through 300 without overlap. Region 12 has passed complete fine resampling, actual first-step measurement, fresh full-state recovery and a contiguous second step; its step-three profile is prepared and unexecuted. Resume from its exact second-step checkpoint at a serial boundary, preserving the 300-step recipe, all history, source ownership, held controls and 200 model bounds for 27 native constraints. Continue preparing the other 65 required initial growth regions, including held-saddle effects for regions 121 and 143; use complete grown memberships before whole-group fitting. Then complete final terrain joins, review plates and hydrology. No partial group statistics or raw-growth completion substitutes for final terrain.'
Write-New ($p+'carrand_system_contract_v86.json') $contract
$status='**Current Saral integration:** [Contract v86](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v86.json>) records the verified 11.84-million-cell fine grid for Region 12 and two actual erosion steps. Original-driver input replay and fresh full-state recovery pass; 200 model bounds protect all 27 native shoreline constraints. Arrays and exact checkpoint history are retained. Northern raw growth is running. Remaining evolution, other fit dependencies, whole fits, final terrain, review and hydrology remain.'
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md')){
 $file=Join-Path $taskRoot ('ChatGPT/world_model/'+$name);$text=[IO.File]::ReadAllText($file)
 if([regex]::Matches($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*').Count -ne 1){throw 'Current marker mismatch'}
 $text=[regex]::Replace($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',$status)
 $text=[regex]::Replace($text,'\[integrity catalogue v\d+\]\(<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v\d+\.json>\)','[integrity catalogue v34](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v34.json>)')
 if($name -eq 'HANDOFF_CARRAND_PILOT.md'){$text=[regex]::Replace($text,'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*','**Runtime follow-up:** Contract v86 / SI-206–209: original northern controller PID 51192 (start 2026-10-12T23:23:14.4074856Z) resumed after step seventeen and the serial region-12 fine-grid/growth proof. Region 12 is at two of 300 raw steps; step three is prepared but unexecuted. Confirm the actual process identity and terminal records before any numerical launch. Policy remains 600 seconds / four cores / 12 decimal GB / 256 MiB, serial, one attempt and no automatic retries. Catalogue v34 covers stable data through northern step seventeen and regional step two. Both regions still need remaining growth and whole fits.')}
 [IO.File]::WriteAllText($file,$text,$enc)
}
$audit=@"


## SI-206: actual region-12 fine geometry and original-driver replay

The 1480 by 2842 native tile has aspect $($geo.fiso), giving the original rows-up model shape 4167 by 2842: 11,842,614 cells, 4,356,677 selected. All five original native geometry arrays match an independent analytic strip reconstruction byte-for-byte. The inherited pre-sediment allocation witness gives a 2,604,067,760-byte lower bound, explicitly not a peak estimate. The actual geometry and resampling retain every selected source cell and fixed physical control.

Four coefficient arrays and the model start are serialized separately. The independent verifier executes the actual original D47 AST statements through the fine-grid preparation boundary, then evaluates the original four erosion argument expressions; all saved heights, ownership, outlets, geometry and coefficients match exactly. All 21 replay checks pass. The original float32-delivery / float64 Gaussian / float64 interpolation / native float32 return also passes: 200 model-cell bounds protect all 27 native constraints on the simultaneous limiting surface, minimum native clearance 0.009979248046875 m. No height is raised or patched to pass this proof.

## SI-207: real regional growth and fresh exact recovery

The complete regional grid advanced its first original erosion step in $([math]::Round($jobs[8].seconds,3)) seconds, peak job memory $($jobs[8].peak_memory_bytes) bytes, under unchanged scoped limits. Its exact float64 checkpoint is 37,348,246 bytes. Eleven growth checks pass, including held cells, internal floor enforcement, sediment balance, diffusion conservation and the fully rounded native return.

Fresh-process recovery reaches the actual next erosion-call boundary and checks every recovered state cell and input, the original pit baseline, history and journal signature; all 23 checks pass and the original journal is unchanged. The contiguous second step then runs from that exact parent: $([math]::Round($jobs[10].seconds,3)) seconds, peak $($jobs[10].peak_memory_bytes) bytes, $($second.checks.Count) passing checks. Previous ledger and crest history remain exact, the numerical signature is unchanged, and current conservation/shore-floor checks pass. Both steps and the copied parent state remain retained. Region 12 has two of 300 raw steps; no fitting or completed terrain is claimed.

## SI-208: stable retention and original northern continuation

All eleven numerical jobs in this slot passed; no numerical failure, native fault or automatic retry occurred. The first documentation-helper invocation had a parse error from a typographic apostrophe in a single-quoted PowerShell string. No helper statement ran; the failed source is retained verbatim as record_carrand_region12_fine_progress_v1_parser_failure.ps1.txt and the working helper removes that punctuation. Northern step seventeen completed normally in 259.501 seconds while only the orchestration shell was held. Catalogue v34 verifies $($pres.summary.asset_count) bound assets / $($pres.summary.bytes) bytes, all $($pres.summary.prior_assets_checked) previous assets and both original inputs unchanged. It includes native/fine arrays, rounded-return witnesses and regional checkpoint history through step two, plus northern data through step seventeen. No independent backup is asserted. The same northern controller resumed and step eighteen started with unchanged pinned sources. Later live outputs are excluded from the stable catalogue and separately bound by the controller.

## SI-209: execution readiness and remaining connected-system work

Region-12 step three is prepared but unexecuted, bound to its exact second-step parent and passing recovery/segmentation proofs. It may execute only in a free serial slot; do not duplicate or overlap the original northern chain. Preserve the original 300-step recipe and all source ownership, fixed controls and native floor bounds. The other 65 initial fit-dependency regions remain; regions 121 and 143 require their full held-saddle effects. Whole fits require complete grown memberships. Raw growth still precedes final joins, relief/shore checks, author plates and hydrology. Contract v86 retains all preceding contract fields and these limits; no new author geography decision is needed for the current numerical work.
"@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md'),$audit,$enc)
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/RUN_CONTROL.md'),"`n`n## 12 October evening: region-12 fine grid and two actual growth steps verified`n`nContract v86 / SI-206–209: 11,842,614 fine-grid cells replay the original driver inputs exactly; 200 model bounds protect 27 native floors through the exact rounded return. First full step, fresh complete-state recovery and a contiguous second step pass. Region-12 step three is prepared, not executed; 298 raw steps remain. The original northern controller resumed after step seventeen. Catalogue v34 covers stable regional data through step two and northern data through step seventeen. Confirm live process identity and terminal records; keep jobs serial. Other dependencies, whole fits, final terrain and hydrology remain.`n",$enc)
@{passed=$true;contract='v86';last_northern_completed=$last.step;regional_completed=2;assets=$pres.summary.asset_count}|ConvertTo-Json
