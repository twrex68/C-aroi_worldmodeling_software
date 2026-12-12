$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
$hashes=$null
$table=foreach($entry in @(@('one_r1',1),@('four_r1',4),@('nine_r1',9))){
    $job=$entry[0]
    $threads=$entry[1]
    $run=Get-Content "$PSScriptRoot/$job/out/RESULT.json" -Raw | ConvertFrom-Json
    $owner=Get-Content "$PSScriptRoot/${job}_owner.result.json" -Raw | ConvertFrom-Json
    $gate=Get-Content "$PSScriptRoot/${job}_owner.obligations.json" -Raw | ConvertFrom-Json
    if(!$gate.allowed -or $owner.exit_code -ne 0 -or $owner.accounting.active_processes -ne 0 -or
        $run.n -ne 12000 -or $run.threads -ne $threads -or
        $owner.accounting.applied_affinity_mask -ne ((1 -shl $threads)-1) -or
        $owner.accounting.reported_peak_job_memory_bytes -gt 19327352832 -or
        $owner.elapsed_seconds -gt 1800){throw "Invalid receipt $job"}
    $s=$run.seconds
    $elapsed=$s.fill+$s.fractions+$s.sort_accumulate+$s.implicit
    if([math]::Abs($elapsed-$run.total) -gt 1e-6 -or
       [math]::Abs($run.outlet_flow-180000000000) -gt 18 -or
       $run.flat_horizontal_edges -lt 1 -or $run.raised -lt 1){throw "Invalid step $job"}
    $fingerprint=$run.hashes|ConvertTo-Json -Compress
    if($hashes -and $fingerprint -ne $hashes){throw "Thread-dependent results $job"}
    $hashes=$fingerprint
    [pscustomobject]@{threads=$threads;fill_s=$s.fill;fractions_s=$s.fractions;sort_and_accumulate_s=$s.sort_accumulate;
        implicit_s=$s.implicit;total_s=$elapsed;cells_per_s=144000000/$elapsed;owner_s=$owner.elapsed_seconds;
        peak_bytes=$owner.accounting.reported_peak_job_memory_bytes}
}
$table|Export-Csv "$PSScriptRoot/timing.csv"
$table|Format-Table
