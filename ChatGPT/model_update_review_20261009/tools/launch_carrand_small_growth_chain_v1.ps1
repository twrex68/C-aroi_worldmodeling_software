$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
$taskParent=Get-Process -Id 40604
if($taskParent.StartTime.ToUniversalTime().ToFileTimeUtc() -ne 134363406031906880L){throw 'Parent controller identity differs'}
$taskEvidence='ChatGPT/world_model/evidence/'
$taskRecord=Join-Path $taskRoot ($taskEvidence+'carrand_small_growth_chain_v1_launch.json')
if((Test-Path -LiteralPath $taskRecord) -or (Test-Path -LiteralPath (Join-Path $taskRoot ($taskEvidence+'carrand_small_growth_chain_v1')))){throw 'Fresh launch required'}
$taskHold=Join-Path $taskRoot ($taskEvidence+'carrand_region121_growth_chain_v1/HOLD_carrand_remaining_fine_v1.json')
$taskAck=[IO.File]::ReadAllText($taskHold.Replace('HOLD_','ACK_'))|ConvertFrom-Json -AsHashtable
if($taskAck.hold.sha256 -ne (Get-FileHash -LiteralPath $taskHold).Hash.ToLowerInvariant() -or $taskAck.next_step -ne 94 -or $taskAck.worker_active){throw 'Parent not held at required boundary'}
if(Test-Path -LiteralPath $taskHold.Replace('HOLD_','RELEASE_')){throw 'Parent hold already released'}
foreach($taskStem in @('carrand_small_region_007_full_c050_v2','carrand_small_region_066_full_c050_v2','carrand_small_growth_equivalence_v1')){
    $taskReceipt=[IO.File]::ReadAllText((Join-Path $taskRoot ($taskEvidence+$taskStem+'.json')))|ConvertFrom-Json -AsHashtable
    if(!$taskReceipt.passed -or $taskReceipt.accounting.active_processes -ne 0 -or $taskReceipt.changed.Count){throw 'Required baseline is not passing and terminal'}
}
$taskPython='C:/Users/Zakalwe/AppData/Local/Programs/Python/Python313/python.exe'
$taskScript=Join-Path $PSScriptRoot 'run_carrand_small_growth_chain_v1.py'
$taskArguments='-X faulthandler -B "'+$taskScript+'"'
$taskChild=Start-Process -FilePath $taskPython -ArgumentList $taskArguments -WorkingDirectory $taskRoot -WindowStyle Hidden -RedirectStandardOutput (Join-Path $taskRoot ($taskEvidence+'carrand_small_growth_chain_v1_stdout.log')) -RedirectStandardError (Join-Path $taskRoot ($taskEvidence+'carrand_small_growth_chain_v1_stderr.log')) -PassThru
$taskValue=@{controller_pid=$taskChild.Id;controller_start_utc=$taskChild.StartTime.ToUniversalTime().ToString('o');parent_controller_pid=$taskParent.Id;parent_creation_filetime=$taskParent.StartTime.ToUniversalTime().ToFileTimeUtc();source='ChatGPT/model_update_review_20261009/tools/run_carrand_small_growth_chain_v1.py';command_arguments=$taskArguments;hidden=$true;remaining_regions=61;initial_run_release_required=$true;serial=$true;automatic_retry=$false;parent_resumes_only_after_success=$true}
$taskPending=$taskRecord+'.pending'
$taskStream=[IO.File]::Open($taskPending,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
$taskWriter=[IO.StreamWriter]::new($taskStream,[Text.UTF8Encoding]::new($false))
try{$taskWriter.Write(($taskValue|ConvertTo-Json -Depth 8));$taskWriter.Write("`n")}finally{$taskWriter.Dispose()}
[IO.File]::Move($taskPending,$taskRecord)
$taskValue|ConvertTo-Json -Depth 8
