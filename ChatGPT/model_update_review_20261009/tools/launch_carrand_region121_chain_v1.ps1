$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
$parent=Get-Process -Id 4500 -ErrorAction Stop
if($parent.StartTime.ToUniversalTime().ToString('o') -ne '2026-10-13T03:09:12.6766463Z'){throw 'Parent controller identity differs'}
$e='ChatGPT/world_model/evidence/'
$record=Join-Path $taskRoot ($e+'carrand_region121_growth_chain_v1_launch.json')
if((Test-Path -LiteralPath $record) -or (Test-Path -LiteralPath (Join-Path $taskRoot ($e+'carrand_region121_growth_chain_v1')))){throw 'Fresh launch required'}
$hold=Join-Path $taskRoot ($e+'carrand_region143_growth_chain_v1/HOLD_carrand_region121_growth_v1.json')
$ack=Get-Content -LiteralPath $hold.Replace('HOLD_','ACK_') -Raw | ConvertFrom-Json
if($ack.hold.sha256 -ne (Get-FileHash -LiteralPath $hold).Hash.ToLowerInvariant() -or $ack.next_step -ne 58 -or $ack.worker_active){throw 'Parent is not held at the required boundary'}
if(Test-Path -LiteralPath $hold.Replace('HOLD_','RELEASE_')){throw 'Parent hold already released'}
$receipt=Get-Content -LiteralPath (Join-Path $taskRoot ($e+'carrand_fit_region_121_segment_002_v1.json')) -Raw | ConvertFrom-Json
if(!$receipt.passed -or $receipt.accounting.active_processes -ne 0 -or $receipt.changed.Count){throw 'Regional step 2 is not terminal'}
$python='C:/Users/Zakalwe/AppData/Local/Programs/Python/Python313/python.exe'
$script=Join-Path $PSScriptRoot 'run_carrand_region121_growth_chain_v1.py'
$arguments='-X faulthandler -B "'+$script+'"'
$stdout=Join-Path $taskRoot ($e+'carrand_region121_growth_chain_v1_stdout.log')
$stderr=Join-Path $taskRoot ($e+'carrand_region121_growth_chain_v1_stderr.log')
$child=Start-Process -FilePath $python -ArgumentList $arguments -WorkingDirectory $taskRoot -WindowStyle Hidden -RedirectStandardOutput $stdout -RedirectStandardError $stderr -PassThru
$value=@{controller_pid=$child.Id;controller_start_utc=$child.StartTime.ToUniversalTime().ToString('o');parent_controller_pid=$parent.Id;parent_creation_filetime=$parent.StartTime.ToFileTimeUtc();
    parent_controller_start_utc=$parent.StartTime.ToUniversalTime().ToString('o');source='ChatGPT/model_update_review_20261009/tools/run_carrand_region121_growth_chain_v1.py';
    command_arguments=$arguments;hidden=$true;first_step=3;last_step=600;initial_run_release_required=$true;serial=$true;automatic_retry=$false;parent_resumes_only_after_success=$true}
$stream=[IO.File]::Open($record,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
$writer=[IO.StreamWriter]::new($stream,[Text.UTF8Encoding]::new($false))
try{$writer.Write(($value|ConvertTo-Json -Depth 8));$writer.Write("`n")}finally{$writer.Dispose()}
$value|ConvertTo-Json -Depth 8
