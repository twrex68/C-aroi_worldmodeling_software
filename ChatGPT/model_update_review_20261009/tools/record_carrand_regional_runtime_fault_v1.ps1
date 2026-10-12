$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;bytes=(Get-Item -LiteralPath $f).Length;sha256=(Get-FileHash -LiteralPath $f -Algorithm SHA256).Hash.ToLowerInvariant()}}
$attempt='ChatGPT/world_model/evidence/carrand_regional_numeric_verified_6_v1.json'
if((Test-Path -LiteralPath (Join-Path $taskRoot $attempt)) -or (Test-Path -LiteralPath (Join-Path $taskRoot ([IO.Path]::ChangeExtension($attempt,'.work'))))){throw 'Unexpected worker evidence'}
$events=@(Get-WinEvent -FilterHashtable @{LogName='Application';Id=1000,1001;StartTime=(Get-Date).AddHours(-4)}|Where-Object {$_.Message -like '*710991f1-5f1a-4e3f-b64c-50dc4ae4b36a*'}|ForEach-Object {@{event_id=$_.Id;time_local=$_.TimeCreated.ToString('o');message=$_.Message}})
if($events.Count -ne 2){throw 'Exact Windows events missing'}
$processes=@(Get-CimInstance Win32_Process|Where-Object {$_.Name -match '^python' -and $_.CommandLine -like '*carrand*'})
if($processes.Count){throw 'Carrand process still live'}
$out=[ordered]@{schema='carrand-regional-parent-import-fatal-v1';written_utc=[DateTime]::UtcNow.ToString('o');attempted_report=$attempt;worker_started=$false;work_folder_created=$false;reported_sequence_exit_code=1
    python_fatal_message='Fatal Python error: _PyEval_EvalFrameDefault: Executing a cache.'
    trace_excerpt=@('verify_carrand_regional_numeric_v1.py:7 <module>: from scipy import ndimage','scipy/ndimage/_interpolation.py:38 -> scipy.special import','scipy/special/_support_alternative_backends.py:928 <module> -> wrapper:124','scipy/_lib/_array_api.py:934 decorator -> scipy/_lib/_docscrape.py:589,148 __init__','scipy/_lib/_docscrape.py:390 _parse -> 386 _parse_summary -> 202 _read_to_next_section -> 83 read_to_next_empty_line -> 73 read_to_condition -> 64 eof')
    trace_standing='Selected frames transcribed from the terminal fatal traceback, not a complete crash dump.'
    windows_exception='0xc0000409';fault_module='ucrtbase.dll';fault_offset='0xa527e';report_id='710991f1-5f1a-4e3f-b64c-50dc4ae4b36a';events=$events
    verifier=(Ref 'ChatGPT/model_update_review_20261009/tools/verify_carrand_regional_numeric_v1.py');configuration=(Ref 'ChatGPT/world_model/profiles/carrand_regional_numeric_verified_6_v1.json')
    last_verified_batch=(Ref 'ChatGPT/world_model/evidence/carrand_regional_numeric_verified_5_v1.json');preserved_unverified_batch=(Ref 'ChatGPT/world_model/evidence/carrand_regional_numeric_6_v1.json')
    built_batches=@(1..10);verified_batches=@(1..5);unstarted_verifiers=@(7..10);active_carrand_processes=0;root_cause_established=$false
    scope='Serial sequence stopped at a fourth native/fatal runtime incident, before bounded worker creation. All ten numerical batches retained. No failed numerical worker was retried. A new bounded import diagnostic and explicit launcher mitigation are required before numerical continuation; installed runtime and job policy remain unchanged.'}
$dest=Join-Path $taskRoot 'ChatGPT/world_model/evidence/carrand_regional_runtime_fault_v1.json';if(Test-Path -LiteralPath $dest){throw 'Fresh incident required'}
[IO.File]::WriteAllText($dest,($out|ConvertTo-Json -Depth 30),[Text.UTF8Encoding]::new($false))
$note=@'


## 12 October interim runtime stop during regional source verification

All ten regional numerical batches are built; independent batches 1-5 pass. Verifier 6 aborted in the parent during SciPy import, before bounded run()/worker creation: Python reported _PyEval_EvalFrameDefault: Executing a cache, and Windows recorded ucrtbase.dll 0xc0000409. Exact events and trace excerpts are preserved in carrand_regional_runtime_fault_v1.json. No Carrand Python process remains. This is the fourth native/fatal incident; the cause remains unknown. Stop numerical launches pending a fresh bounded diagnostic and explicit launcher change. Investigate worker-only heavy imports and an empty bytecode-cache prefix with writes disabled; do not modify the installed runtime or claim a cause from that mitigation. Contract v71 remains the last completed checkpoint.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/RUN_CONTROL.md'),$note,[Text.UTF8Encoding]::new($false))
@{recorded=$true;events=$events.Count;active_carrand_processes=0}|ConvertTo-Json
