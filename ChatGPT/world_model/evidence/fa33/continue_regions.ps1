param(
    [Parameter(Mandatory=$true)][ValidatePattern('^[a-z][a-z0-9_]{2,28}$')][string]$Round,
    [string]$DataRoot,
    [ValidateRange(0,2048)][int]$MaxBatches=0
)
# A foreground, restartable production entry point. Every numerical and verification
# invocation still goes through the production obligations gate and owned worker.
$ErrorActionPreference='Stop'
$canonical=(Get-Item -LiteralPath $PSScriptRoot).FullName
$tree=(Resolve-Path -LiteralPath (Join-Path $canonical '../../../..')).Path
if(-not $DataRoot){
    $candidate=Join-Path $tree 'ChatGPT/world_model/.venv/Scripts/python.exe'
    if(Test-Path -LiteralPath $candidate){$DataRoot=$tree}
    else{$DataRoot=(Resolve-Path -LiteralPath (Join-Path $tree '../../..')).Path}
}
$env:CEAROI_ROOT=(Resolve-Path -LiteralPath $DataRoot).Path
$interp=Join-Path $env:CEAROI_ROOT 'ChatGPT/world_model/.venv/Scripts/python.exe'
if(-not (Test-Path -LiteralPath $interp)){throw 'Project terrain interpreter not found'}
$folder=Join-Path (Split-Path $canonical -Parent) $Round
$launcher=Join-Path $folder 'run_job.ps1'
$env:CEAROI_FJORD_ROUND=$folder
Push-Location -LiteralPath $tree
try {
    if(-not (Test-Path -LiteralPath $folder)){
        New-Item -ItemType Directory -Path $folder | Out-Null
        Copy-Item -LiteralPath (Join-Path $canonical 'OBLIGATIONS.json') -Destination (Join-Path $folder 'OBLIGATIONS.json')
        $source=Get-Content -Raw -LiteralPath (Join-Path $canonical 'run_job.ps1')
        $source=$source.Replace("if(`$Round -cne 'fa33'","if(`$Round -cne '$Round'")
        [IO.File]::WriteAllText($launcher,$source)
        $control=@{round=$Round;authority='D-116, D-117, D-126 approved LP regional fjord construction';attempts_started=0;layouts_started=0;jobs=@()}
        $control | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $folder 'CONTROL.json') -Encoding utf8
    }
    if(Test-Path -LiteralPath (Join-Path $folder 'checkpoint/CHECKPOINT.json')){throw 'This evidence round is closed. Use a fresh round name to resume from the F catalogue.'}
    if(-not (Test-Path -LiteralPath $launcher)){throw 'Selected folder has no owned production launcher'}
    function Invoke-FjordWorker([string]$kind,[string]$worker,[int]$wall){
        $number=1
        while(Test-Path -LiteralPath (Join-Path $folder ("${kind}_r"+$number))){$number+=1}
        $id="${kind}_r"+$number
        & $launcher -Round $Round -Job $id -Worker ("ChatGPT/world_model/evidence/fa33/"+$worker) -Wall $wall -Python $interp | Out-Host
        if($LASTEXITCODE -ne 0){throw "Worker $id stopped. Its receipt and captured failure remain in $folder."}
        return (Join-Path $folder $id)
    }
    $count=0
    do {
        $current=Invoke-FjordWorker 'regional' 'regional.py' 600
        $batch=Get-Content -Raw -LiteralPath (Join-Path $current 'out/BUILT.json') | ConvertFrom-Json
        $count+=1
        $audit=Invoke-FjordWorker 'check' 'check.py' 600
        $receipt=Get-Content -Raw -LiteralPath (Join-Path $audit 'out/CHECK.json') | ConvertFrom-Json
        Write-Output ("Verified "+$receipt.plots+" northern terrain squares. GIS "+$receipt.vrt)
        if($batch.products.Count -eq 0 -and $batch.deferred.Count -eq 0){break}
    } while($MaxBatches -eq 0 -or $count -lt $MaxBatches)
} finally {
    Pop-Location
}
