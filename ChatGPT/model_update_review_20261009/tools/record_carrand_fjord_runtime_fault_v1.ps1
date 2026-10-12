$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
function TaskRef($p){$f=Join-Path $taskRoot $p;@{path=$p;bytes=(Get-Item -LiteralPath $f).Length;sha256=(Get-FileHash -LiteralPath $f -Algorithm SHA256).Hash.ToLowerInvariant()}}
$taskAttempt='ChatGPT/world_model/evidence/carrand_fjord_numeric_verified_9_v1.json'
$taskWork='ChatGPT/world_model/evidence/carrand_fjord_numeric_verified_9_v1.work'
if((Test-Path -LiteralPath (Join-Path $taskRoot $taskAttempt)) -or (Test-Path -LiteralPath (Join-Path $taskRoot $taskWork))){throw 'Unexpected worker evidence'}
$taskEvents=@(Get-WinEvent -FilterHashtable @{LogName='Application';Id=1000,1001;StartTime=(Get-Date).AddHours(-2)} -ErrorAction Stop|Where-Object {$_.Message -like '*f6a876d0-5979-4fdf-a814-1ac380542330*'}|ForEach-Object {@{event_id=$_.Id;time_local=$_.TimeCreated.ToString('o');message=$_.Message}})
if($taskEvents.Count -ne 2){throw 'Expected exact Windows crash report events'}
$taskProcesses=@(Get-CimInstance Win32_Process|Where-Object {$_.Name -match '^python' -and $_.CommandLine -like '*carrand*'}|Select-Object ProcessId,Name,CommandLine)
if($taskProcesses.Count -ne 0){throw 'Carrand process still present'}
$taskOut=[ordered]@{
    schema='carrand-fjord-verifier-native-startup-fault-v1';written_utc=[DateTime]::UtcNow.ToString('o')
    attempted_report=$taskAttempt;work_folder_created=$false;worker_started=$false;reported_tool_exit_code=1
    exception='0xc0000005';module='python313.dll';fault_offset='0x2d7d7';report_id='f6a876d0-5979-4fdf-a814-1ac380542330'
    observed_faulthandler_location=@{source='ChatGPT/model_update_review_20261009/tools/verify_carrand_fjord_numeric_v1.py';line=93;function='<module>';phase='Recursive AST dependency discovery, before bounded run() and any verification worker'}
    verifier=(TaskRef 'ChatGPT/model_update_review_20261009/tools/verify_carrand_fjord_numeric_v1.py')
    configuration=(TaskRef 'ChatGPT/world_model/profiles/carrand_fjord_numeric_verified_9_v1.json')
    last_verified_batch=(TaskRef 'ChatGPT/world_model/evidence/carrand_fjord_numeric_verified_8_v1.json')
    preserved_unverified_batch=(TaskRef 'ChatGPT/world_model/evidence/carrand_fjord_numeric_9_v1.json')
    verified_batches=@(1..8);built_batches=@(1..9);remaining_builds_not_started=@(10,11,12)
    python_processes_remaining=$taskProcesses.Count;events=$taskEvents;root_cause_established=$false
    default_process_query_denied_then_scoped_read_succeeded=$true
    scope='Numerical sequence stopped on the new fault. No worker output or memory-cap violation is inferred. Original source, saved batches, Python installation and resource policy remain unchanged. One explicit fresh bounded runtime diagnostic may assess continuation; no failed numerical worker is automatically rerun.'
}
$taskDest=Join-Path $taskRoot 'ChatGPT/world_model/evidence/carrand_fjord_native_fault_v1.json'
if(Test-Path -LiteralPath $taskDest){throw 'Fresh incident required'}
[IO.File]::WriteAllText($taskDest,($taskOut|ConvertTo-Json -Depth 20),[Text.UTF8Encoding]::new($false))
$taskNote=@'


## 12 October interim runtime stop during full fjord source construction

Full source-mask export and independent verification passed. Fjord numerical batches 1-9 were built; batches 1-8 were independently verified. The part-9 verifier parent suffered a native access violation during AST dependency discovery before run() created a work directory or launched a worker. The sequence stopped before parts 10-12. Exact Windows events and the faulthandler location are retained in evidence/carrand_fjord_native_fault_v1.json; no Carrand Python process remained. Root cause is unresolved. Preserve all outputs; do not automatically retry. A fresh bounded diagnostic and an explicit versioned startup change are the next recovery assessment, without changing Python or the resource policy. Contract v69 remains the last completed checkpoint.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/RUN_CONTROL.md'),$taskNote,[Text.UTF8Encoding]::new($false))
@{recorded=$true;events=$taskEvents.Count;active_carrand_processes=$taskProcesses.Count;worker_started=$false}|ConvertTo-Json
