param([int]$Start=0)
$ErrorActionPreference='Stop'
$env:CEAROI_ROOT=(Resolve-Path '../../..').Path
$roundPath='ChatGPT/world_model/evidence/nc29'
if ($Start -eq 0) {
    $previous=@(Get-ChildItem -Directory $roundPath -Filter 'build_r*' | Where-Object {$_.Name -match '^build_r[0-9]+$'} | Sort-Object {[int]($_.Name -replace '^build_r','')})
    $Start=1
    foreach ($worker in $previous) {
        $number=[int]($worker.Name -replace '^build_r','')
        $Start=[math]::Max($Start,$number+1)
        $receipt=Join-Path $worker.FullName 'out/BUILD.json'
        if (Test-Path $receipt) {
            $done=Get-Content -Raw $receipt|ConvertFrom-Json
            $retained=@(Get-ChildItem -LiteralPath 'F:/LP-terrain/releases' -Filter "fjord-atlas-$($done.atlas)-*.json").Count
            if ($retained -eq $done.total_regions) {return}
        }
    }
}
while ((Test-Path "$roundPath/suite_r1") -and -not (Test-Path "$roundPath/suite_r1_owner.result.json")) {Start-Sleep -Seconds 4}
for ($jobIndex=$Start;;$jobIndex++) {
    $label="build_r$jobIndex"
    & "$roundPath/run_job.ps1" -Round nc29 -Job $label -Worker "$roundPath/build.py" -Wall 555 -Python '../../../ChatGPT/world_model/.venv/Scripts/python.exe'
    if($LASTEXITCODE -ne 0){throw "Construction worker $label failed"}
    $done=Get-Content -Raw "$roundPath/$label/out/BUILD.json"|ConvertFrom-Json
    $committed=@(Get-ChildItem -LiteralPath 'F:/LP-terrain/releases' -Filter "fjord-atlas-$($done.atlas)-*.json").Count
    if($committed -eq $done.total_regions){break}
    if($done.completed.Count -eq 0 -or $committed -gt $done.total_regions){throw 'Unexpected resume count'}
}
