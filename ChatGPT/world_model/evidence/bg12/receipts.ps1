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
       $o.logical_output_bytes -gt $job.output_bytes -or $o.accounting.reported_peak_job_memory_bytes -gt $job.memory_bytes -or $o.exit_code -ne 0){throw $key}
    [pscustomobject]@{job=$key;seconds=$o.elapsed_seconds;bytes=$o.logical_output_bytes;peak=$o.accounting.reported_peak_job_memory_bytes}
}
foreach($stem in 'main','shift'){
    $path="$PSScriptRoot/build_r1/out/$stem"
    $meta=Get-Content "$path.json" -Raw|ConvertFrom-Json
    if((Get-FileHash "$path.npz").Hash -ne $meta.fields_sha256 -or
       (Get-FileHash "${path}_diagnostic.npz").Hash -ne $meta.proof_sha256){throw $stem}
}
$rows|Export-Csv "$PSScriptRoot/jobs.csv"
$rows|Format-Table
