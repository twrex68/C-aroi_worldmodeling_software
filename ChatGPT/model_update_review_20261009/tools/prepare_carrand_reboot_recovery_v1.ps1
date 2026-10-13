$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
$taskE='ChatGPT/world_model/evidence/';$taskP='ChatGPT/world_model/profiles/';$taskT='ChatGPT/model_update_review_20261009/tools/'
function Read-TaskJson([string]$Rel){return ([IO.File]::ReadAllText((Join-Path $taskRoot $Rel))|ConvertFrom-Json -AsHashtable -DateKind String)}
function Task-Ref([string]$Rel){$p=Join-Path $taskRoot $Rel;return [ordered]@{path=$Rel;bytes=(Get-Item -LiteralPath $p).Length;sha256=(Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant()}}
function Write-TaskText([string]$Rel,[string]$Text){
    $p=Join-Path $taskRoot $Rel;if(Test-Path -LiteralPath $p){throw "Fresh path required: $Rel"}
    $bytes=[Text.UTF8Encoding]::new($false).GetBytes($Text)
    $s=[IO.File]::Open($p+'.pending',[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
    try{$s.Write($bytes,0,$bytes.Length);$s.Flush($true)}finally{$s.Dispose()}
    [IO.File]::Move($p+'.pending',$p)
}
function Write-TaskJson([string]$Rel,$Value){Write-TaskText $Rel (($Value|ConvertTo-Json -Depth 100)+"`n")}
$taskLive=@(Get-CimInstance Win32_Process -Filter "Name='python.exe'"|Where-Object{$_.CommandLine -like '*carrand*'})
if($taskLive.Count){throw 'Carrand process still live; inspect its identity'}
$taskDamaged=@()
foreach($p in @($taskE+'carrand_continuation_chain_v1/JOB_0002_START.json';$taskP+'carrand_small_region_042_full_c050_v2.json';$taskP+'carrand_small_region_042_full_c050_v2_dependencies.json')){
    $raw=[IO.File]::ReadAllBytes((Join-Path $taskRoot $p));if(!$raw.Length -or @($raw|Where-Object{$_ -ne 0}).Count){throw "Expected retained zero-filled setup: $p"}
    $taskDamaged+=,[ordered]@{identity=(Task-Ref $p);nonzero_bytes=0;role='Damaged unpublished setup; never used as a valid configuration or progress record'}
}
$taskEmpty=$taskE+'carrand_small_region_042_full_c050_v2.work'
if(!(Test-Path -LiteralPath (Join-Path $taskRoot $taskEmpty)) -or @(Get-ChildItem -LiteralPath (Join-Path $taskRoot $taskEmpty) -Force).Count){throw 'Expected empty unpublished Region42 work directory'}
$taskEvents=@(Get-WinEvent -FilterHashtable @{LogName='System';StartTime=[datetime]'2026-10-13T13:15:00';Id=41,6005,6008,12} -MaxEvents 12|ForEach-Object{[ordered]@{time_utc=$_.TimeCreated.ToUniversalTime().ToString('o');id=$_.Id;provider=$_.ProviderName;record_id=$_.RecordId;message=$_.Message}})
if(!@($taskEvents|Where-Object{$_.id -eq 41}).Count){throw 'Expected observed reboot event not present'}
$taskIncident=[ordered]@{schema='carrand-controller-interruption-v2';observed_utc=[DateTime]::UtcNow.ToString('o');previous_goal_turn_classification='Progress: Region38 completed all300 steps; the status request was interrupted before its answer. Current process inventory establishes controller10996 is absent.';live_carrand_python_processes=0;prior_controller_pid=10996;prior_creation_filetime='134363925197715539';start=(Task-Ref ($taskE+'carrand_continuation_chain_v1/START.json'));last_completed_result=(Task-Ref ($taskE+'carrand_continuation_chain_v1/JOB_0001_RESULT.json'));zero_filled_files=$taskDamaged;unpublished_work_directory=$taskEmpty;published_region42_checkpoint_present=$false;system_events=$taskEvents;last_boot_utc=(Get-CimInstance Win32_OperatingSystem).LastBootUpTime.ToUniversalTime().ToString('o');cause='Unexpected host reboot observed; underlying reboot cause and exact cause of zero-filled files remain unproven.';recovery='Verify retained states and source closure; preserve malformed setup; use fresh Region42 v3 paths with unchanged numerical worker. No published Region42 state exists to resume or silently fall back from.'}
Write-TaskJson ($taskE+'carrand_controller_interruption_v2.json') $taskIncident

$taskOld=[IO.File]::ReadAllText((Join-Path $taskRoot ($taskT+'prepare_carrand_small_growth_v2.py')))
$taskNew=$taskOld.Replace('from launch_carrand_scoped_worker_v5 import validate_policy',"from launch_carrand_scoped_worker_v5 import validate_policy`nfrom carrand_durable_metadata_v1 import save")
$taskNew=$taskNew.Replace("'prepare_carrand_small_growth_v2.py'):","'prepare_carrand_small_growth_v2.py','prepare_carrand_small_growth_v3.py','carrand_durable_metadata_v1.py'):")
$taskNew=$taskNew.Replace("full_c%03d_v2'","full_c%03d_v3'")
Write-TaskText ($taskT+'prepare_carrand_small_growth_v3.py') $taskNew

$taskOld=[IO.File]::ReadAllText((Join-Path $taskRoot ($taskT+'run_carrand_continuation_chain_v1.py')))
$taskNew=$taskOld.Replace('carrand_continuation_chain_v1','carrand_continuation_chain_v2').Replace('carrand_continuation_plan_v1','carrand_continuation_plan_v2').Replace('carrand_continuation_preflight_v1','carrand_reboot_recovery_v1').Replace("full_c050_v2'%r","full_c050_v3'%r").Replace("builder='prepare_carrand_small_growth_v2.py'","builder='prepare_carrand_small_growth_v3.py'")
$taskNew=$taskNew.Replace('from world_model.windows_job import ExclusiveRunLock',"from world_model.windows_job import ExclusiveRunLock`nfrom carrand_durable_metadata_v1 import save")
# Flush the freshly constructed profile and dependencies before numerical launch.
$taskNeedle="                if code:raise ValueError('Profile construction failed: '+str(code))"
$taskReplacement=$taskNeedle+"`n                for metadata in (P+stem+'.json',P+stem+'_dependencies.json'):`n                    read(metadata)`n                    with (ROOT/metadata).open('r+b') as stream:stream.flush();os.fsync(stream.fileno())"
if(!$taskNew.Contains($taskNeedle)){throw 'Controller insertion point changed'}
$taskNew=$taskNew.Replace($taskNeedle,$taskReplacement)
Write-TaskText ($taskT+'run_carrand_continuation_chain_v2.py') $taskNew
$taskOld=[IO.File]::ReadAllText((Join-Path $taskRoot ($taskT+'launch_carrand_continuation_chain_v1.ps1')))
$taskNew=$taskOld.Replace('carrand_continuation_chain_v1','carrand_continuation_chain_v2').Replace('carrand_continuation_preflight_v1','carrand_reboot_recovery_v1').Replace('remaining_small_regions=59;remaining_jobs=1676','remaining_small_regions=58;remaining_jobs=1675')
$taskNew=$taskNew.Replace('$taskWriter.Write("`n")}finally','$taskWriter.Write("`n");$taskWriter.Flush();$taskStream.Flush($true)}finally')
Write-TaskText ($taskT+'launch_carrand_continuation_chain_v2.ps1') $taskNew

$taskPlan=Read-TaskJson ($taskP+'carrand_continuation_plan_v1.json')
$taskPlan.schema='carrand-continuation-plan-v2';$taskPlan.interruption=Task-Ref ($taskE+'carrand_controller_interruption_v2.json')
$taskPlan.remaining_small_regions=@($taskPlan.remaining_small_regions|Where-Object{$_ -ne 38})
$taskResult=Read-TaskJson ($taskE+'carrand_continuation_chain_v1/JOB_0001_RESULT.json')
if(!$taskResult.passed -or $taskResult.completed_steps -ne 300 -or $taskResult.initial_region -ne 38){throw 'Region38 result not terminal'}
$taskPlan.retained_states+=,[ordered]@{region=38;done=300;total=300;receipt=$taskResult.receipt;control=$taskResult.control}
$taskPlan.remaining_jobs=1675
$taskPlan.scope='Remaining58 small regions use fresh v3 output paths; original numerical recipe preserved. Region38 terminal journal retained. No Region42 checkpoint existed after observed reboot; malformed v2 setup retained. Larger schedules unchanged.'
$taskSources=@{};foreach($r in $taskPlan.sources){$taskSources[$r.path]=$r}
foreach($name in @('carrand_durable_metadata_v1.py','prepare_carrand_small_growth_v3.py','run_carrand_continuation_chain_v2.py','launch_carrand_continuation_chain_v2.ps1','verify_carrand_reboot_recovery_v1.py','prepare_carrand_reboot_recovery_v1.ps1')){$r=Task-Ref ($taskT+$name);$taskSources[$r.path]=$r}
$taskCfg38=Read-TaskJson ($taskP+'carrand_small_region_038_full_c050_v2.json')
foreach($r in $taskCfg38.inputs.Values){$taskSources[$r.path]=$r}
$r=Task-Ref ($taskP+'carrand_small_region_038_full_c050_v2.json');$taskSources[$r.path]=$r
$taskPlan.sources=@($taskSources.Keys|Sort-Object|ForEach-Object{$taskSources[$_]})
if($taskPlan.remaining_small_regions.Count -ne 58 -or $taskPlan.retained_states.Count -ne 9){throw 'Unexpected recovery queue count'}
Write-TaskJson ($taskP+'carrand_continuation_plan_v2.json') $taskPlan
$taskCfg=Read-TaskJson ($taskP+'carrand_continuation_preflight_v1.json')
$taskDeps=Read-TaskJson $taskCfg.inputs.provenance_dependencies.path;$taskDeps.sources=$taskPlan.sources
Write-TaskJson ($taskP+'carrand_reboot_recovery_v1_dependencies.json') $taskDeps
$taskCfg.inputs=[ordered]@{runtime_probe=$taskCfg.inputs.runtime_probe;provenance_dependencies=(Task-Ref ($taskP+'carrand_reboot_recovery_v1_dependencies.json'));plan=(Task-Ref ($taskP+'carrand_continuation_plan_v2.json'));preservation=(Task-Ref ($taskE+'carrand_data_preservation_v52.json'));interruption=$taskPlan.interruption}
$taskCfg.worker_module='verify_carrand_reboot_recovery_v1';$taskCfg.worker_source=Task-Ref ($taskT+'verify_carrand_reboot_recovery_v1.py')
Write-TaskJson ($taskP+'carrand_reboot_recovery_v1.json') $taskCfg
[ordered]@{interruption=$taskPlan.interruption;preflight=$taskE+'carrand_reboot_recovery_v1.json';remaining_jobs=$taskPlan.remaining_jobs;remaining_small_regions=$taskPlan.remaining_small_regions.Count}|ConvertTo-Json -Depth 5
