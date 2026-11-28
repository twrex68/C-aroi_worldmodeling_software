param([int]$MaxBatches=12)
$ErrorActionPreference='Stop'
$repo=(Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../../../..')).Path
Set-Location -LiteralPath $repo
$env:CEAROI_ROOT=(Resolve-Path -LiteralPath '../../..').Path
$python=Join-Path $env:CEAROI_ROOT 'ChatGPT/world_model/.venv/Scripts/python.exe'
$launcher=Join-Path $repo 'ChatGPT/world_model/evidence/fa34/run_job.ps1'
$round=Join-Path $repo 'ChatGPT/world_model/evidence/fa34'
$mutex=[Threading.Mutex]::new($false,'Local\CearoiFjordRecovered20261128')
if(-not $mutex.WaitOne(0)){return}
try {
    for($i=0;$i -lt $MaxBatches;$i++){
        $control=Get-Content -Raw -LiteralPath (Join-Path $round 'CONTROL.json')|ConvertFrom-Json
        $pending=@($control.jobs|Where-Object {-not (Test-Path -LiteralPath (Join-Path $round ($_.id+'_owner.result.json')))})
        if($pending.Count){throw ('A worker still owns '+$pending[0].id)}
        $numbers=@(Get-ChildItem -LiteralPath $round -Directory|Where-Object {$_.Name -match '^regional_r[0-9]+$'}|ForEach-Object {[int]($_.Name -replace '^regional_r','')})
        $n=1+($numbers|Measure-Object -Maximum).Maximum
        & $launcher -Round fa34 -Job ('regional_r'+$n) -Worker 'ChatGPT/world_model/evidence/fa33/regional.py' -Wall 590 -Python $python
        if($LASTEXITCODE -ne 0){throw ('Fjord construction stopped at '+$n)}
        & $launcher -Round fa34 -Job ('check_r'+$n) -Worker 'ChatGPT/world_model/evidence/fa33/check.py' -Wall 580 -Python $python
        if($LASTEXITCODE -ne 0){throw ('Fjord readback stopped at '+$n)}
        $check=Get-Content -Raw -LiteralPath (Join-Path $round ('check_r'+$n+'/out/CHECK.json'))|ConvertFrom-Json
        if($check.status -ne 'PASS'){throw 'Fjord readback did not pass'}
        Write-Output ('Verified squares '+$check.plots)
        if($check.remaining_ordinary_screen -eq 0){break}
    }
} finally {$mutex.ReleaseMutex();$mutex.Dispose()}
