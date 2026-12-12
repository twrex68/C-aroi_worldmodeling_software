$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
$batch=Get-Content "$PSScriptRoot/batch_r1/out/times.json" -Raw|ConvertFrom-Json
$owner=Get-Content "$PSScriptRoot/batch_r1_owner.result.json" -Raw|ConvertFrom-Json
$wall=[double](Get-Content "$PSScriptRoot/batch_r1.seconds.txt")
$prior=Get-Content "$PSScriptRoot/../m12/batch_r1/out/times.json" -Raw|ConvertFrom-Json
if($owner.exit_code -ne 0 -or $owner.accounting.active_processes -ne 0 -or
   $owner.accounting.reported_peak_job_memory_bytes -gt 4294967296 -or $wall -gt 300 -or
   $batch.cells -ne 175140 -or $batch.tiles.Count -ne 9 -or
   (Compare-Object $prior.tiles $batch.tiles)){throw 'Invalid batch'}
foreach($stage in 'precheck','owner'){
    $gate=Get-Content "$PSScriptRoot/batch_r1_$stage.obligations.json" -Raw|ConvertFrom-Json
    if(!$gate.allowed){throw $stage}
}
$rows=foreach($tile in $batch.tiles){
    $new=(Get-FileHash "$PSScriptRoot/batch_r1/out/$tile.npz").Hash
    $old=(Get-FileHash "$PSScriptRoot/../m12/batch_r1/out/$tile.npz").Hash
    if($old -ne $new){throw $tile}
    [pscustomobject]@{tile=$tile;sha256=$new}
}
$rows|Export-Csv "$PSScriptRoot/identities.csv"
[pscustomobject]@{dry_cells=$batch.cells;wall_s=$wall;owner_s=$owner.elapsed_seconds;
    outside_owner_s=$wall-$owner.elapsed_seconds;cells_per_s=$batch.cells/$wall;
    seconds_over_limit=$wall-$batch.cells/7500;passed=($batch.cells/$wall -ge 7500)} |
    ConvertTo-Json|Set-Content "$PSScriptRoot/summary.json"
