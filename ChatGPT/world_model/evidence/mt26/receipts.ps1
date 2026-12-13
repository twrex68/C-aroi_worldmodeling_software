$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
$ctl=Get-Content "$PSScriptRoot/CONTROL.json" -Raw|ConvertFrom-Json
$rows=foreach($j in $ctl.jobs){
    $k=$j.id
    $owner=Get-Content "$PSScriptRoot/${k}_owner.result.json" -Raw|ConvertFrom-Json
    foreach($g in 'precheck','owner'){
        $gate=Get-Content "$PSScriptRoot/${k}_$g.obligations.json" -Raw|ConvertFrom-Json
        if(!$gate.allowed){throw $k}
    }
    $expected=0
    if($k -eq 'trial_r2'){
        if(!(Select-String -Quiet -Path "$PSScriptRoot/trial_r2/out/FAILURE.txt" -SimpleMatch 'ValueError: edges must descend to neighbours')){throw $k}
        $expected=1
    }
    if($k -eq 'trial_r1'){
        if(!(Select-String -Quiet -Path "$PSScriptRoot/trial_r1/out/FAILURE.txt" -SimpleMatch 'assert_array_equal(v[:,w//2]')){throw $k}
        $expected=1
    }
    if(($owner.exit_code -ne $expected) -or $owner.accounting.active_processes -ne 0 -or
       $owner.elapsed_seconds -gt $j.wall_seconds -or $owner.logical_output_bytes -gt $j.output_bytes -or
       $owner.accounting.reported_peak_job_memory_bytes -gt $j.memory_bytes -or
       (Get-FileHash "$PSScriptRoot/${k}_source.py").Hash -ne $j.sha256){throw $k}
    [pscustomobject]@{id=$k;exit=$owner.exit_code;seconds=$owner.elapsed_seconds;bytes=$owner.logical_output_bytes;peak=$owner.accounting.reported_peak_job_memory_bytes}
}
$rows|Export-Csv "$PSScriptRoot/jobs.csv"
$sum=($rows|Measure-Object seconds -Sum).Sum
if($sum -gt 900){throw 'budget exceeded'}
$records=foreach($f in Get-ChildItem $PSScriptRoot -File -Recurse -Include *.npz,*.png,*.py,*.tif,*.html,*.in){
    [pscustomobject]@{file=[IO.Path]::GetRelativePath($PSScriptRoot,$f.FullName);sha256=(Get-FileHash $f.FullName).Hash;bytes=$f.Length}
}
$records|Export-Csv "$PSScriptRoot/identities.csv"
$rows|Measure-Object -Property seconds,bytes,peak -Maximum -Sum|Format-Table Property,Count,Sum,Maximum








