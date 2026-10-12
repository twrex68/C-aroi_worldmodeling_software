$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$enc=[Text.UTF8Encoding]::new($false)
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json -AsHashtable}
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Write-New($p,$v){$s=[IO.File]::Open((Join-Path $taskRoot $p),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,$enc);try{$w.Write(($v|ConvertTo-Json -Depth 100))}finally{$w.Dispose()}}
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/'
$one=Read-Json ($e+'carrand_northern_growth_step_v2.json');$two=Read-Json ($e+'carrand_northern_segment_002_v1.json')
$recovery=Read-Json ($e+'carrand_northern_recovery_verified_v1.json');$segments=Read-Json ($e+'carrand_segments_verified_v2.json');$failed=Read-Json ($e+'carrand_segments_verified_v1.json')
$control=Read-Json $two.result.control.path;$pres=Read-Json ($e+'carrand_data_preservation_v29.json')
foreach($r in @($one,$two,$recovery,$segments)){if(!$r.passed -or $r.accounting.active_processes -ne 0 -or $r.changed.Count){throw 'Required result not passed/terminal/immutable'}}
if(!$pres.passed -or $pres.summary.prior_assets_checked -ne 979 -or $control.completed_steps -ne 2 -or !$control.full_growth_step_verified){throw 'Preservation or full continuation missing'}
if($failed.passed -or $failed.exit_code -ne 1 -or $failed.accounting.active_processes -ne 0){throw 'Unexpected retained failure'}
$contract=Read-Json ($p+'carrand_system_contract_v79.json');$contract.supersedes=Ref ($p+'carrand_system_contract_v79.json')
$contract.status='Two full northern fine-grid erosion steps completed, with exact fresh-process recovery and verified immutable journal segmentation. Author-approved limits: 600 seconds, four cores, 12 decimal GB, 256 MiB output per serial job. Remaining inherited raw growth can proceed on the pinned stop-on-failure chain; whole fits, subsequent terrain stages, review and hydrology remain.'
$contract.prior_authorized_northern_resources=$contract.authorized_northern_resources.Clone()
$a=$contract.authorized_northern_resources
$a.approval=Ref ($p+'carrand_northern_execution_approval_v3.json');$a.policy=Ref ($p+'carrand_northern_execution_policy_v3.json');$a.enforcement=Ref ($e+'carrand_northern_growth_step_v2.json')
$a.checkpoint_recovery=$recovery.result.control;$a.checkpoint_recovery_receipt=Ref ($e+'carrand_northern_recovery_verified_v1.json');$a.wall_seconds=600;$a.output_bytes=268435456;$a.full_solver_peak_measured=$true;$a.full_checkpoint_size_measured=$true
$contract.pending_resampled_execution_decision.selected='Four cores / 12 decimal GB maximum retained; delayed older reply also approves 256 MiB output. Subsequent time instruction approves 600 seconds.'
$contract.pending_resampled_execution_decision.approval=$a.approval
$contract.pending_northern_step_time_decision=@{proposal=(Ref ($p+'carrand_northern_step_time_proposal_v1.json'));approved=$true;resolved=$true;question=$null;approval=$a.approval;current_wall_seconds=600}
$contract.data_retention.previous_audit=$contract.data_retention.audit;$contract.data_retention.audit=Ref ($e+'carrand_data_preservation_v29.json')
$contract.northern_growth_readiness_v80=@{
 first_step_receipt=(Ref ($e+'carrand_northern_growth_step_v2.json'));first_step=$one.result.control
 full_recovery_receipt=(Ref ($e+'carrand_northern_recovery_verified_v1.json'));full_recovery=$recovery.result.control
 segmentation_receipt=(Ref ($e+'carrand_segments_verified_v2.json'));segmentation=$segments.result.control
 retained_segmentation_failure=(Ref ($e+'carrand_segments_verified_v1.json'))
 second_step_receipt=(Ref ($e+'carrand_northern_segment_002_v1.json'));second_step=$two.result.control
 chain_source=(Ref ($t+'run_carrand_northern_growth_chain_v1.ps1'));chain_status_directory=($e+'carrand_northern_growth_chain_v1')
 chain_status_rule='Read START, per-step RESULT, STOPPED or COMPLETE records for live progress beyond this two-step snapshot. No restart is automatic. COMPLETE means raw erosion only.'
 completed_full_steps=2;inherited_steps=300;remaining_steps=298;model_cells=22995828;model_owned_cells=7076948
 full_growth_step_verified=$true;full_size_checkpoint_recovery_verified=$true;actual_full_size_continuation_verified=$true
 whole_fits_complete=$false;terrain_complete=$false;hydrology_computed=$false
}
$contract.next_work[0]='Continue pinned serial raw-growth steps 3 through 300, each with a 600-second deadline and a fresh preserved journal segment. Stop at any numerical, runtime, provenance, output or disk gate. Consult the chain evidence directory for current progress; do not duplicate or auto-retry a live/stopped chain. Then verify complete growth and data before whole fits, final local ceilings, downstream terrain and hydrology. No execution approval remains pending.'
Write-New ($p+'carrand_system_contract_v80.json') $contract
$status='**Current Saral integration:** [Contract v80](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v80.json>) records two completed full northern erosion steps, exact fresh-process recovery and preserved journal segments. The ten-minute / four-core / 12 GB / 256 MiB limits are approved. Remaining raw growth proceeds through the serial stop-on-failure chain; its per-step records are the live progress authority. Whole fits, final terrain/carving, review and hydrology remain.'
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md')){
 $file=Join-Path $taskRoot ('ChatGPT/world_model/'+$name);$text=[IO.File]::ReadAllText($file)
 if([regex]::Matches($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*').Count -ne 1){throw 'Current marker mismatch'}
 $text=[regex]::Replace($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',$status)
 if($name -eq 'HANDOFF_CARRAND_PILOT.md'){
  $text=[regex]::Replace($text,'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*','**Runtime follow-up:** Contract v80 / SI-186–189 supersedes the pending time decision. The original two-minute timeout remains preserved. First full step: 244.006 seconds / 6.568 GB / 75,189,190-byte float64 checkpoint. Full-grid fresh recovery passes, as does an actual second step from the exact parent. The serial chain has no automatic retries and stops on any failed gate. Inspect evidence/carrand_northern_growth_chain_v1 for active, stopped or completed raw growth. Historical native faults remain undiagnosed; none occurred in these pilots.')
  $text=$text.Replace('integrity catalogue v28','integrity catalogue v29').Replace('evidence/carrand_data_preservation_v28.json','evidence/carrand_data_preservation_v29.json')
 }
 [IO.File]::WriteAllText($file,$text,$enc)
}
$audit=@"


## SI-186: author approves the ten-minute limit and earlier output proposal

The delayed answer 'Approve 8 GiB / 256 MiB pilots (Recommended)' resolves the old output proposal. The separately stated ceiling of four cores and 12 decimal GB remains. The subsequent 'update time limit' answers the concrete 600-second proposal. Approval/policy v3 preserve both replies and their provenance; the original proposals remain unchanged historical records. Launcher v4 validates exact approvals, prerequisites and limits. The first fresh profile differs only in its policy binding, retaining the exact worker, numerical signature and inputs. Ordinary policy is unchanged. An initial sandbox Python syntax launch was denied before execution; the approved bounded launches used escalation. No automatic approval review rejected them.

## SI-187: first full northern step and fresh-process recovery pass

The 22,995,828-cell step completed in $($one.seconds) seconds, with peak $($one.accounting.reported_peak_job_memory_bytes) bytes. Its exact float64 checkpoint is 75,189,190 bytes; nine checks pass, including all held cells and all 1,555 native shore limits after original return filtering. Minimum native margin is 37.3781128 m. Internal limiting was exercised at 61 incision cells and 13 diffusion faces. The rounded sediment balance is zero and diffusion volume residual is 1.52587890625e-5 m km2. The ledger records 7,009 new pits; raw growth is not final drainage integrity or hydraulic certification.

Fresh recovery passes 23 checks in $($recovery.seconds) seconds. It executes the original signed state adapter through entry to the next erosion call and compares every float64 cell, original pit baseline, retained history and all numerical operands. It does not itself execute a second step; the following actual continuation supplies that separate evidence. No original array or checkpoint is modified.

## SI-188: bounded journal continuation and retained metadata failure

Copying an ever-growing journal would eventually exceed per-job output limits and the old 256-entry journal limit. Each fresh segment instead seeds the exact parent blob, retains its global step, original pits, full history, ledger and signature, and records a hash-bound link to the untouched parent commit. Local sequence numbers restart at one; no previous state is deleted. Every commit reserves space for existing output, temporary/published hardlink names and metadata before publication. The original numerical engine and state adapter are unchanged.

The first small segmentation proof failed on a duplicate parent-sidecar filename at the second segment. Helper v2 puts the sidecar inside its own segment directory. Failed v1 journals remain intact. Corrected v2 matches three uninterrupted reference steps bit-for-bit in float64, original pits, crest history, ledgers, signature and final output. This is a bookkeeping fix, not a numerical change.

The actual full-size second step completed in $($two.seconds) seconds with peak $($two.accounting.reported_peak_job_memory_bytes) bytes and $($two.final_output_bytes) bytes of final output. It explicitly hashes the recovered state at the real next-step engine call, advances exactly one inherited step, and retains the complete previous histories. All $($control.checks.Count) checks pass, including native shore margin $($control.native_floor_margin_min_m) m and conservation. Its checkpoint is $($control.checkpoint.bytes) bytes. Completed raw steps: 2 of 300; whole fits and final local ceilings remain mandatory.

## SI-189: preservation and finite serial continuation

Catalogue v29 verifies $($pres.summary.asset_count) producer-bound assets / $($pres.summary.bytes) bytes. All 979 prior assets and both original inputs are unchanged; failed witness journals and all full-size checkpoint copies are included. Independent backup remains unverified. Source/configuration snapshots and receipts preserve all attempts; no new native fault occurred.

The pinned controller runs only inherited raw steps 3 through 300, serially, using one fresh bounded attempt per step. Each passing receipt and checkpoint is checked before the next dispatch. It reserves the maximum permitted output for all remaining jobs (plus disk floor), checks pinned sources, and stops on any failed execution, semantic or integrity gate. There is no automatic retry or world rollout. At the first measured cold-step rate, the remaining raw growth is roughly 20 hours; this is an extrapolation, not a completion promise. Raw-growth completion still requires whole-component fits, final ceiling/shore validation, later terrain/carving stages, author plates and hydrology. Live progress is in evidence/carrand_northern_growth_chain_v1; the static contract records the verified two-step starting point.
"@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md'),$audit,$enc)
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/RUN_CONTROL.md'),"`n`n## 12 October: ten-minute limit active; complete-grid recovery and continuation verified`n`nContract v80 / SI-186–189: 600-second / four-core / 12 decimal GB / 256 MiB scoped limits approved. Full northern steps 1 and 2 pass, with exact fresh recovery and immutable journal segments. Catalogue v29 verifies all previous assets and new checkpoints. The pinned serial chain covers inherited steps 3–300 and stops without retry at the first failure. Read evidence/carrand_northern_growth_chain_v1/START.json, per-step RESULT files, STOPPED.json or COMPLETE.json before any continuation; never duplicate a running chain. COMPLETE means raw growth, not completed terrain or hydrology. All later fits, final local ceiling checks, terrain joins and hydrology remain.`n",$enc)
@{contract='v80';completed_steps=2;assets=$pres.summary.asset_count;approved_seconds=600}|ConvertTo-Json
