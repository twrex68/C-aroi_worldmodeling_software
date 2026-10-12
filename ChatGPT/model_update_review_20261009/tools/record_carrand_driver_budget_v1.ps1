$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$encoding=[Text.UTF8Encoding]::new($false)
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json}
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Write-New($p,$v){$stream=[IO.File]::Open((Join-Path $taskRoot $p),[IO.FileMode]::CreateNew);$writer=[IO.StreamWriter]::new($stream,$encoding);try{$writer.Write(($v|ConvertTo-Json -Depth 100))}finally{$writer.Dispose()}}
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/'
$receipt=Read-Json ($e+'carrand_northern_driver_budget_v1.json');$control=Read-Json ($e+'carrand_northern_driver_budget_v1.work/CARRAND_NORTHERN_DRIVER_BUDGET_v1.json')
if(!$receipt.passed -or !$control.passed -or $receipt.accounting.active_processes -ne 0 -or $control.driver_tile_cells -ne 7746264 -or $control.retained_lower_bound_mib -le 256 -or $control.pre_growth_lower_bound_mib -le 256){throw 'Budget proof incomplete'}
$existing=Read-Json ($p+'bounded_host_policy_v1.json');$limits=Read-Json ($p+'bounded_host_policy_v1.json');$limits=$limits.limits
$limits.memory_bytes=4294967296L;$limits.output_bytes=134217728L
$proposal=[ordered]@{
    schema='carrand-scoped-execution-policy-proposal-v1';status='PROPOSED_AWAITING_AUTHOR_DECISION';approved=$false;active=$false
    prior_policy=(Ref ($p+'bounded_host_policy_v1.json'));evidence=(Ref ($e+'carrand_northern_driver_budget_v1.work/CARRAND_NORTHERN_DRIVER_BUDGET_v1.json'))
    scope='Measured full northern connected-group geometry/preparation/growth pilots, followed by checkpointed execution only after each preceding stage passes. Not a world rollout or geography approval.'
    proposed_limits=$limits;serial_jobs=$true;automatic_retry=$false;stop_on_native_fault=$true
    memory_limit_gib=4.;output_limit_mib=128.;wall_seconds_unchanged=120;cpu_count_unchanged=1
    planned_sequence=@(
        'Retain the original 256 MiB / 8 MiB policy for ordinary source exports and audits. Finish full registered driver background and fitting inputs with saved source evidence reused.'
        'With explicit authorization recorded, run original full-tile geometry under the scoped limits and measure actual peak commitment; save only bounded diagnostics.'
        'After complete numerical preparation and source-readiness gates, run one actual full-group growth step with current fixed water, true driver boundary and registered geometry; save a versioned checkpoint within 128 MiB.'
        'Validate fixed cells, source signatures, floor constraints, whole-group ownership and checkpoint recovery before subsequent growth chunks. Every job retains the 120-second deadline and stops on failure; no automatic retry or widening of limits.'
    )
    rationale='The unmodified driver needs at least 347.208 MiB for mandatory inputs plus returned geometry and at least 701.804 MiB during geometry creation, excluding runtime, prepared arrays, resampling, erosion, fitting and checkpoint compression. Four GiB is a proposed pilot ceiling, not a measured full-solver requirement. A native float32 height field is about 29.55 MiB before compression, so the existing 8 MiB checkpoint budget is also too small to rely on.'
    alternative='Keep 256 MiB / 8 MiB and develop a globally coupled streamed solver with independent equivalence tests. Do not split the connected physical solve into independent crop solves.'
    host_memory_observation=$control.host_memory_observation;host_health_certified=$false;earlier_native_or_fatal_incidents_unresolved=4
    preservation='No original inputs or existing arrays replaced. No installation, remote publication or larger job launched by this proposal.'
}
Write-New ($p+'carrand_northern_execution_policy_proposal_v1.json') $proposal
$contract=Read-Json ($p+'carrand_system_contract_v75.json');$contract.supersedes=Ref ($p+'carrand_system_contract_v75.json')
$contract.status='The complete northern source checkpoint v75 is retained. Exact driver preflight establishes one 1,626 by 4,764 cell connected tile; its mandatory inputs/geometry exceed the current 256 MiB execution cap before growth. A scoped 4 GiB memory / 128 MiB checkpoint-output pilot policy is proposed, not active. Author execution-policy choice is pending; no full tile solve launched and no geography changed.'
$contract|Add-Member -NotePropertyName pending_execution_decision -NotePropertyValue ([ordered]@{
    kind='resource_policy';proposal=(Ref ($p+'carrand_northern_execution_policy_proposal_v1.json'));required_before_larger_jobs=$true
    question='Approve the scoped 4 GiB memory / 128 MiB output policy for measured full-group pilots, keeping one CPU, one job at a time and 120-second checkpoints, or keep the current 256 MiB / 8 MiB limits and implement a streamed solver?'
    selected=$null;approved=$false
})
$contract.lone_contact_source_preparation|Add-Member -NotePropertyName full_driver_resource_preflight -NotePropertyValue ([ordered]@{
    control=(Ref ($e+'carrand_northern_driver_budget_v1.work/CARRAND_NORTHERN_DRIVER_BUDGET_v1.json'));receipt=(Ref ($e+'carrand_northern_driver_budget_v1.json'))
    actual_tile_bbox=$control.actual_driver_tile_bbox;actual_tile_shape=$control.actual_driver_tile_shape;cells=7746264
    retained_input_and_geometry_lower_bound_mib=$control.retained_lower_bound_mib;pre_growth_geometry_lower_bound_mib=$control.pre_growth_lower_bound_mib
    measured_tiny_grid_live_geometry_bytes_per_cell=72;returned_geometry_bytes_per_cell=24
    full_solver_peak_measured=$false;existing_policy_changed=$false;full_growth_launched=$false;geography_changed=$false
})
$contract.next_work[0]='Obtain the author execution-policy choice in the proposed northern policy. No larger job until explicit authorization. V75 complete movable source remains valid. Full background/fitting preparation can use existing bounded exports; actual whole-group growth requires an approved larger measured pilot or a globally coupled streamed implementation. Do not use independent crop solves or present source preparation as finished terrain.'
Write-New ($p+'carrand_system_contract_v76.json') $contract
$status='**Current Saral integration:** [Contract v76](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v76.json>) retains the complete v75 northern source and records an execution-policy decision. The actual connected driver tile is 1,626 × 4,764 cells: mandatory inputs and geometry need at least 347 MiB, and geometry construction at least 702 MiB before the solver. The current cap is 256 MiB. A scoped 4 GiB / 128 MiB-output pilot is proposed, not active; author choice is pending. Geography and all 719 retained assets are unchanged.'
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md')){
    $file=Join-Path $taskRoot ('ChatGPT/world_model/'+$name);$text=[IO.File]::ReadAllText($file)
    if([regex]::Matches($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*').Count -ne 1){throw 'Status marker mismatch'}
    $text=[regex]::Replace($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',$status)
    if($name -eq 'HANDOFF_CARRAND_PILOT.md'){$text=[regex]::Replace($text,'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*','**Runtime follow-up:** Contract v76 / SI-170 records the pending execution-policy choice. The safe preflight passed at the existing limits, with no full tile allocation or native fault. V75 remains preserved; four earlier native/fatal incidents remain undiagnosed. No larger policy is active and no numerical job is live.')}
    [IO.File]::WriteAllText($file,$text,$encoding)
}
$audit=@'


## SI-170: actual full-group driver resource boundary

V75 made concrete progress: all 2,383,909 movable source cells, their current datums and four fixed-water cells are preserved. The next inspection derives the actual D47 tile from complete membership and the driver's 24-cell held buffer: [104,1730,64,4828], shape 1,626 by 4,764, 7,746,264 cells. This connected group must not be replaced by independent crop solves, which would introduce different drainage boundaries.

The actual geom_from_affine body from erosion v4 was executed on two tiny grids, tracing distinct live NumPy storage at its return. Both show 24 bytes per cell in returned geometry and 72 live bytes per cell during construction. The mandatory driver job inputs add at least 23 bytes per cell. Thus mandatory inputs plus returned geometry alone require 347.208 MiB; geometry construction plus those inputs requires at least 701.804 MiB. Both exclude Python/NumPy/Numba, fixed/prepared arrays, expression temporaries, resampling, the erosion engine, fits and compression. This is a proved lower bound, not a measured full-job peak. No full-tile allocation or growth was attempted.

A read-only GlobalMemoryStatusEx observation reports roughly 63.7 GiB physical RAM, 41.0 GiB available, and 35% memory load. An earlier sandbox CIM inventory read was denied; the bounded Windows memory-status call succeeded. Host availability is a momentary observation and does not diagnose the four earlier native/fatal incidents.

The proposed policy allows at most 4 GiB private commitment and 128 MiB output for measured northern full-group pilots, retaining one CPU, serial jobs, 120-second deadlines, one attempt, stop-on-failure and preservation. It starts with real full-tile geometry, then one actual growth step only after complete preparation, and recovery/constraint checks before further chunks. The proposed ceiling is not a claim that the solver has been measured to fit. The 128 MiB output proposal accommodates full native height checkpoints (29.55 MiB each before compression); the old 8 MiB limit cannot be assumed sufficient.

The original operating policy remains unchanged. A concrete author choice is pending between this scoped larger pilot and retaining current limits with a new globally coupled streamed implementation. No larger job, install or geography change is authorized by the preflight. All v75 source arrays remain valid. The task is unfinished, and no completion or blocked status is claimed on this first resource decision.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md'),$audit,$encoding)
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/RUN_CONTROL.md'),"`n`n## 12 October continuation: full-group resource decision`n`nContract v76 / SI-170 binds the exact 7,746,264-cell northern driver tile and proves that its mandatory inputs/geometry exceed the original 256 MiB cap. A scoped 4 GiB memory / 128 MiB-output pilot is proposed, not active. Keep the original policy until explicit author choice. No full solve was launched; v75 source and catalogue v25 remain intact.`n",$encoding)
@{contract='v76';proposal='carrand_northern_execution_policy_proposal_v1.json';existing_policy_unchanged=$true;pending_execution_choice=$true}|ConvertTo-Json
