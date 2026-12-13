param([int]$MaxBatches=7)
$ErrorActionPreference='Stop'
$repo=(Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../../../..')).Path
Set-Location -LiteralPath $repo
$env:CEAROI_ROOT=(Resolve-Path -LiteralPath '../../..').Path
$python=Join-Path $env:CEAROI_ROOT 'ChatGPT/world_model/.venv/Scripts/python.exe'
$launcher=Join-Path $PSScriptRoot 'run_job.ps1'
$mutex=[Threading.Mutex]::new($false,'Local\CearoiLM37NativeSectors')
if(-not $mutex.WaitOne(0)){return}
try {
    for($batch=0;$batch -lt $MaxBatches;$batch++){
        do {
            $control=Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'CONTROL.json')|ConvertFrom-Json
            $pending=@($control.jobs|Where-Object {-not (Test-Path -LiteralPath (Join-Path $PSScriptRoot ($_.id+'_owner.result.json')))})
            if($pending.Count){Start-Sleep -Seconds 6}
        } while($pending.Count)
        $completed=@(Get-ChildItem -Path (Join-Path $PSScriptRoot 'build_r*/out/BUILT.json')|ForEach-Object {Get-Content -Raw -LiteralPath $_.FullName|ConvertFrom-Json})
        $baseline=$completed|Where-Object sector -eq 0|Select-Object -First 1
        if(-not $baseline){throw 'Baseline sector is required'}
        $selected=@($completed|Where-Object key -eq $baseline.key)
        if(@($selected.sector|Sort-Object -Unique).Count -eq $baseline.total){Write-Output 'All native mountain sectors are retained';break}
        $workers=@($control.jobs|Where-Object {$_.id -match '^build_r[0-9]+$'}|Sort-Object {[int]($_.id -replace '^build_r','')})
        $last=$workers[-1]
        $result=Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot ($last.id+'_owner.result.json'))|ConvertFrom-Json
        if($result.exit_code -ne 0){throw ('Review failed worker '+$last.id)}
        $number=1+[int]($last.id -replace '^build_r','')
        & $launcher -Round lm37 -Job ('build_r'+$number) -Worker 'ChatGPT/world_model/evidence/lm37/build.py' -Wall 590 -Python $python
        if($LASTEXITCODE){throw ('Construction failed at sector worker '+$number)}
        $fresh=Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot ('build_r'+$number+'/out/BUILT.json'))|ConvertFrom-Json
        Write-Output ('Retained sector '+($fresh.sector+1)+' of '+$fresh.total)
    }
} finally {$mutex.ReleaseMutex();$mutex.Dispose()}
