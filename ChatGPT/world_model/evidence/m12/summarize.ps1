$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
function Read-TimingGroup([string]$Mode,[string[]]$Jobs) {
    $sum=[ordered]@{mode=$Mode;cells=0;launch=0.;controls=0.;graph=0.;solve=0.;checks=0.;export=0.;wall=0.;owner=0.}
    $tiles=@()
    foreach($job in $Jobs){
        $receipt=Get-Content "$PSScriptRoot/${job}_owner.result.json" -Raw | ConvertFrom-Json
        if($receipt.exit_code -ne 0 -or $receipt.accounting.active_processes -ne 0){throw $job}
        $timing=Get-Content "$PSScriptRoot/$job/out/times.json" -Raw | ConvertFrom-Json
        $wall=[double](Get-Content "$PSScriptRoot/$job.wall")
        $sum.wall+=$wall
        $sum.owner+=$receipt.elapsed_seconds
        $sum.cells+=$timing.cells
        $tiles+=$timing.tiles
        foreach($field in 'controls','graph','solve','checks','export'){
            $sum[$field]+=$timing.seconds.$field
            $wall-=$timing.seconds.$field
        }
        if($wall -lt 0){throw 'Phase accounting exceeds elapsed wall'}
        $sum.launch+=$wall
    }
    $truth=Get-Content "$PSScriptRoot/../is28/check_r6/out/READY.json" -Raw | ConvertFrom-Json
    if($sum.cells -ne $truth.summary.dry_samples -or (Compare-Object $tiles $truth.accepted.tile)){throw 'Different work'}
    $sum['cells_per_second']=$sum.cells/$sum.wall
    $sum['cells_per_owner_second']=$sum.cells/$sum.owner
    [pscustomobject]$sum
}
$table=@(
    Read-TimingGroup 'separate' @('a_r2','b_r1','c_r1','d_r1','e_r1','f_r2','g_r1','h_r1','i_r1')
    Read-TimingGroup 'batch' @('batch_r1')
)
$table | Export-Csv "$PSScriptRoot/timing.csv" -NoTypeInformation
$table | Format-List
