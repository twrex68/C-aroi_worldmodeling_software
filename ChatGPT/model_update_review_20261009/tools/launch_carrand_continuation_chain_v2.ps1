$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$taskE='ChatGPT/world_model/evidence/'
$taskRecord=Join-Path $taskRoot ($taskE+'carrand_continuation_chain_v2_launch.json')
if((Test-Path -LiteralPath $taskRecord) -or (Test-Path -LiteralPath (Join-Path $taskRoot ($taskE+'carrand_continuation_chain_v2')))){throw 'Fresh controller required'}
$taskProcesses=@(Get-CimInstance Win32_Process -Filter "Name='python.exe'"|Where-Object{$_.CommandLine -like '*carrand*'})
if($taskProcesses.Count){throw 'Existing Carrand Python process must be inspected'}
$taskReceipt=[IO.File]::ReadAllText((Join-Path $taskRoot ($taskE+'carrand_reboot_recovery_v1.json')))|ConvertFrom-Json -AsHashtable -DateKind String
if(!$taskReceipt.passed -or $taskReceipt.accounting.active_processes -ne 0 -or $taskReceipt.changed.Count){throw 'Preflight not passing and terminal'}
$taskPython='C:/Users/Zakalwe/AppData/Local/Programs/Python/Python313/python.exe'
$taskScript=Join-Path $PSScriptRoot 'run_carrand_continuation_chain_v2.py';$taskArguments='-X faulthandler -B "'+$taskScript+'"'
$taskChild=Start-Process -FilePath $taskPython -ArgumentList $taskArguments -WorkingDirectory $taskRoot -WindowStyle Hidden -RedirectStandardOutput (Join-Path $taskRoot ($taskE+'carrand_continuation_chain_v2_stdout.log')) -RedirectStandardError (Join-Path $taskRoot ($taskE+'carrand_continuation_chain_v2_stderr.log')) -PassThru
$taskValue=[ordered]@{controller_pid=$taskChild.Id;controller_start_utc=$taskChild.StartTime.ToUniversalTime().ToString('o');creation_filetime=$taskChild.StartTime.ToUniversalTime().ToFileTimeUtc();source='ChatGPT/model_update_review_20261009/tools/run_carrand_continuation_chain_v2.py';command_arguments=$taskArguments;hidden=$true;initial_run_release_required=$true;serial=$true;automatic_retry=$false;remaining_small_regions=58;remaining_jobs=1675}
$taskStream=[IO.File]::Open($taskRecord+'.pending',[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None);$taskWriter=[IO.StreamWriter]::new($taskStream,[Text.UTF8Encoding]::new($false))
try{$taskWriter.Write(($taskValue|ConvertTo-Json -Depth 8));$taskWriter.Write("`n");$taskWriter.Flush();$taskStream.Flush($true)}finally{$taskWriter.Dispose()}
[IO.File]::Move($taskRecord+'.pending',$taskRecord)
$taskValue|ConvertTo-Json -Depth 8
