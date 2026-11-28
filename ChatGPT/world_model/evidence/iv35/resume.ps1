param([int]$MaxBatches=36)
$ErrorActionPreference='Stop'
$roundPath=$PSScriptRoot
$repo=(Resolve-Path -LiteralPath (Join-Path $roundPath '../../../..')).Path
Set-Location -LiteralPath $repo
$env:CEAROI_ROOT=(Resolve-Path -LiteralPath '../../..').Path
$python=Join-Path $env:CEAROI_ROOT 'ChatGPT/world_model/.venv/Scripts/python.exe'
$launcher=Join-Path $roundPath 'run_job.ps1'
$lock=[Threading.Mutex]::new($false,'Local\CearoiLPIslandIV35')
if(-not $lock.WaitOne(0)){return}
try {
    for($batch=0;$batch -lt $MaxBatches;$batch++){
        $control=Get-Content -Raw -LiteralPath (Join-Path $roundPath 'CONTROL.json')|ConvertFrom-Json
        $unfinished=@($control.jobs|Where-Object {-not (Test-Path -LiteralPath (Join-Path $roundPath ($_.id+'_owner.result.json')))})
        if($unfinished.Count){throw ('An existing worker still owns '+$unfinished[0].id)}
        $previous=@($control.jobs|Where-Object {$_.id -match '^check_r[0-9]+$'}|Sort-Object {[int]($_.id -replace '^check_r','')})
        if($previous.Count){
            $last=$previous[-1].id
            $check=Get-Content -Raw -LiteralPath (Join-Path $roundPath ($last+'/out/CHECK.json'))|ConvertFrom-Json
            $build=$last.Replace('check_','build_')
            $state=Get-Content -Raw -LiteralPath (Join-Path $roundPath ($build+'/out/BUILT.json'))|ConvertFrom-Json
            $requested=@((Get-Content -Raw -LiteralPath (Join-Path $roundPath 'SITES.json')|ConvertFrom-Json).sites)
            $verified=@(Get-ChildItem -Path (Join-Path $roundPath 'check_r*/out/CHECK.json')|ForEach-Object {
                $entry=Get-Content -Raw -LiteralPath $_.FullName|ConvertFrom-Json
                if($entry.variant -eq $check.variant){$entry.sites.island}
            }|Sort-Object -Unique)
            if($state.remaining -eq 0 -and $check.status -eq 'CHECKED' -and @($requested|Where-Object {$_ -notin $verified}).Count -eq 0){
                Write-Output 'Island valley refinement census exhausted'
                break
            }
        }
        $built=@(Get-ChildItem -LiteralPath $roundPath -Directory | Where-Object {$_.Name -match '^build_r[0-9]+$'} | ForEach-Object {[int]($_.Name -replace '^build_r','')})
        $number=if($built.Count){1+($built|Measure-Object -Maximum).Maximum}else{1}
        & $launcher -Round iv35 -Job ('build_r'+$number) -Worker 'ChatGPT/world_model/evidence/iv35/repair.py' -Wall 590 -Python $python
        if($LASTEXITCODE -ne 0){throw ('Island construction stopped at '+$number)}
        & $launcher -Round iv35 -Job ('check_r'+$number) -Worker 'ChatGPT/world_model/evidence/iv35/check.py' -Wall 550 -Python $python
        if($LASTEXITCODE -ne 0){throw ('Island readback stopped at '+$number)}
        $result=Get-Content -Raw -LiteralPath (Join-Path $roundPath ('check_r'+$number+'/out/CHECK.json'))|ConvertFrom-Json
        $result.sites|ForEach-Object {Write-Output ($_.island+' '+$_.status+' '+($_.holds -join ', '))}
    }
} finally {$lock.ReleaseMutex();$lock.Dispose()}
