param([int]$FirstStep=3,[int]$LastStep=300,[string]$ParentReceipt='ChatGPT/world_model/evidence/carrand_northern_segment_002_v1.json')
$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));Set-Location -LiteralPath $taskRoot
$encoding=[Text.UTF8Encoding]::new($false);$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/'
$chainRoot=Join-Path $taskRoot ($e+'carrand_northern_growth_chain_v1')
$python='C:/Users/Zakalwe/AppData/Local/Programs/Python/Python313/python.exe'
function Ref($path){$f=Join-Path $taskRoot $path;@{path=$path;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Read-Json($path){[IO.File]::ReadAllText((Join-Path $taskRoot $path))|ConvertFrom-Json -AsHashtable}
function Write-New($name,$value){$s=[IO.File]::Open((Join-Path $chainRoot $name),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,$encoding);try{$w.Write(($value|ConvertTo-Json -Depth 100))}finally{$w.Dispose()}}
function Check-Ref($ref){$now=Ref $ref.path;if($now.sha256 -ne $ref.sha256 -or $now.bytes -ne $ref.bytes){throw ('Bound input changed: '+$ref.path)}}
if($FirstStep -ne 3 -or $LastStep -ne 300){throw 'This measured chain is scoped to inherited steps 3 through 300'}
if(Test-Path -LiteralPath $chainRoot){throw 'Fresh chain directory required; never automatically restart a stopped chain'}
[void][IO.Directory]::CreateDirectory($chainRoot)
$step=$FirstStep;$lastCompleted=$FirstStep-1
try{
    $policy=Read-Json ($p+'carrand_northern_execution_policy_v3.json')
    if(!$policy.approved -or !$policy.active -or $policy.limits.wall_seconds -ne 600 -or $policy.limits.memory_bytes -ne 12000000000L -or $policy.limits.output_bytes -ne 268435456 -or $policy.limits.cpu_count -ne 4){throw 'Author policy mismatch'}
    $parent=Read-Json $ParentReceipt;$pc=Read-Json $parent.result.control.path
    if(!$parent.passed -or $parent.accounting.active_processes -ne 0 -or !$pc.full_growth_step_verified -or $pc.completed_steps -ne 2){throw 'Measured full continuation missing'}
    $bound=@((Ref ($p+'carrand_northern_execution_policy_v3.json')),(Ref ($p+'carrand_northern_growth_step_v2.json')),
        (Ref ($t+'prepare_carrand_northern_segment_v1.ps1')),(Ref ($t+'launch_carrand_scoped_worker_v4.py')),
        (Ref ($t+'grow_carrand_northern_segment_v1.py')),(Ref ($t+'carrand_segmented_growth_v2.py')),(Ref ($t+'saral_driver_growth_state_v4.py')),
        (Ref ($t+'run_carrand_northern_growth_chain_v1.ps1')))
    # Pin every existing numerical dependency, including the terrain engine/floor.
    $base=Read-Json ($p+'carrand_northern_growth_step_v2.json');$deps=Read-Json $base.inputs.provenance_dependencies.path
    $bound+=@($deps.sources);$bound+=@($base.inputs.Values);$bound=@($bound|Sort-Object path -Unique)
    foreach($ref in $bound){Check-Ref $ref}
    Write-New 'START.json' @{schema='carrand-northern-growth-chain-v1';started_utc=[DateTime]::UtcNow.ToString('o');first_step=$FirstStep;last_step=$LastStep;parent_receipt=(Ref $ParentReceipt);policy=(Ref ($p+'carrand_northern_execution_policy_v3.json'));sources=$bound;controller_pid=$PID;serial_jobs=$true;automatic_retry=$false;stop_on_failure=$true;fits_or_hydrology_launched=$false}
    for($step=$FirstStep;$step -le $LastStep;$step++){
        foreach($ref in $bound){Check-Ref $ref}
        # Reserve the worst permitted output for all remaining steps, plus the
        # ordinary disk floor. This never deletes or replaces previous data.
        $disk=[IO.DriveInfo]::new([IO.Path]::GetPathRoot($taskRoot))
        $reserve=[long]($LastStep-$step+1)*268435456L+1073741824L
        if($disk.AvailableFreeSpace -lt $reserve){throw 'Insufficient free disk for all remaining preserved bounded outputs'}
        Write-New ('STEP_{0:D3}_START.json' -f $step) @{step=$step;started_utc=[DateTime]::UtcNow.ToString('o');parent_receipt=(Ref $ParentReceipt);free_bytes=$disk.AvailableFreeSpace;reserved_maximum_bytes=$reserve}
        $receiptPath=& (Join-Path $taskRoot ($t+'prepare_carrand_northern_segment_v1.ps1')) -Step $step -ParentReceipt $ParentReceipt
        & $python -X faulthandler -B (Join-Path $taskRoot ($t+'launch_carrand_scoped_worker_v4.py')) --report $receiptPath
        if($LASTEXITCODE -ne 0){throw ('Bounded step failed: '+$step+'; exit '+$LASTEXITCODE)}
        $receipt=Read-Json $receiptPath;$control=Read-Json $receipt.result.control.path
        if(!$receipt.passed -or $receipt.accounting.active_processes -ne 0 -or $receipt.changed.Count -ne 0 -or !$control.passed -or !$control.full_growth_step_verified -or $control.completed_steps -ne $step){throw 'Terminal step verification failed'}
        foreach($ref in @($control.checkpoint,$control.commit,$control.parent_link)){Check-Ref $ref}
        Write-New ('STEP_{0:D3}_RESULT.json' -f $step) @{passed=$true;step=$step;finished_utc=[DateTime]::UtcNow.ToString('o');receipt=(Ref $receiptPath);control=$receipt.result.control;checkpoint=$control.checkpoint;commit=$control.commit;parent_link=$control.parent_link;seconds=$receipt.seconds;peak_memory_bytes=$receipt.accounting.reported_peak_job_memory_bytes;output_bytes=$receipt.final_output_bytes;native_floor_margin_min_m=$control.native_floor_margin_min_m}
        $lastCompleted=$step;$ParentReceipt=$receiptPath
    }
    Write-New 'COMPLETE.json' @{passed=$true;finished_utc=[DateTime]::UtcNow.ToString('o');completed_steps=$lastCompleted;final_receipt=(Ref $ParentReceipt);raw_growth_complete=$true;terrain_complete=$false;hydrology_complete=$false;next_work='Verify full inherited growth and retained data; apply whole-component fits and final ceilings, then downstream terrain/carving stages and author review plates.'}
}catch{
    Write-New 'STOPPED.json' @{passed=$false;stopped_utc=[DateTime]::UtcNow.ToString('o');attempted_step=$step;last_completed_step=$lastCompleted;parent_receipt=$ParentReceipt;error=$_.Exception.Message;automatic_retry=$false;scope='Stopped on first failed gate or bounded execution. Inspect exact receipts and preserve all attempts before any explicit corrected continuation.'}
    throw
}
