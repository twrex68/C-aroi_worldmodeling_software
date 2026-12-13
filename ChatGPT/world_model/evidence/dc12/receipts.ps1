$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
$plan=Get-Content "$PSScriptRoot/CONTROL.json" -Raw|ConvertFrom-Json
$rows=foreach($job in $plan.jobs){
    $key=$job.id
    $o=Get-Content "$PSScriptRoot/${key}_owner.result.json" -Raw|ConvertFrom-Json
    foreach($stage in 'precheck','owner'){
        $gate=Get-Content "$PSScriptRoot/${key}_$stage.obligations.json" -Raw|ConvertFrom-Json
        if(!$gate.allowed){throw $key}
    }
    if((Get-FileHash "$PSScriptRoot/${key}_source.py").Hash -ne $job.sha256 -or
       $o.accounting.active_processes -ne 0 -or $o.elapsed_seconds -gt $job.wall_seconds -or
       $o.logical_output_bytes -gt $job.output_bytes -or $o.accounting.reported_peak_job_memory_bytes -gt $job.memory_bytes){throw $key}
    $failed=$key -in 'inventory_r1','inventory_r2','inventory_r3','plains_r1','verify_r1'
    if(($o.exit_code -ne 0) -ne $failed){throw $key}
    [pscustomobject]@{job=$key;exit=$o.exit_code;seconds=$o.elapsed_seconds;bytes=$o.logical_output_bytes;peak=$o.accounting.reported_peak_job_memory_bytes}
}
$rows|Export-Csv "$PSScriptRoot/jobs.csv" -NoTypeInformation
$index=Get-Content "$PSScriptRoot/verify_r2/out/index.json" -Raw|ConvertFrom-Json -AsHashtable
foreach($key in $index.Keys){
    $r=$index[$key]
    if((Get-FileHash "$PSScriptRoot/$($r.batch)/out/$key.npz").Hash -ne $r.sha256){throw $key}
    if($r.ContainsKey('updated_sha256')){
        $stem=if($key -eq 'b24_74_00'){'estuary'}else{$key}
        if((Get-FileHash "$PSScriptRoot/verify_r2/out/$stem.npz").Hash -ne $r.updated_sha256){throw $key}
    }
}
$rows|Measure-Object -Property seconds,bytes,peak -Sum -Maximum|Format-Table Property,Count,Sum,Maximum
