# Resume only the opposing eastern faces excluded from the disjoint whole-sheet census.
param([switch]$WaitForActive)
$ErrorActionPreference='Stop'
$repo=(Resolve-Path (Join-Path $PSScriptRoot '../../../..')).Path
Push-Location -LiteralPath $repo
try {
    if(-not $env:CEAROI_ROOT){$env:CEAROI_ROOT=(Resolve-Path '../../..').Path}
    $python=Join-Path $env:CEAROI_ROOT 'ChatGPT/world_model/.venv/Scripts/python.exe'
    $round='ChatGPT/world_model/evidence/le34'
    $policy=Get-Content -Raw 'ChatGPT/world_model/evidence/rg28/EXTERNAL_RETENTION.json'|ConvertFrom-Json
    $releases=Join-Path $policy.destination 'releases'
    $plan=Get-Content -Raw "$round/geometry_r1/out/PLAN.json"|ConvertFrom-Json
    $mutex=New-Object System.Threading.Mutex($false,'Local\CearoiEasternFaceCorrectionsV1')
    if($WaitForActive){[void]$mutex.WaitOne()}elseif(-not $mutex.WaitOne(0)){throw 'Eastern face recovery is already active'}
    try {
        while(@(Get-ChildItem -LiteralPath $releases -Filter 'eastern-contact-refit-v1-*.json').Count -lt $plan.corrections){
            $owners=@(Get-ChildItem -LiteralPath $round -Filter '*_owner.result.json')
            $ctl=Get-Content -LiteralPath "$round/CONTROL.json" -Raw|ConvertFrom-Json
            if($ctl.jobs.Count -gt $owners.Count){Start-Sleep -Seconds 10;continue}
            $seen=@(Get-ChildItem -LiteralPath $round -Directory|Where-Object Name -match '^refit_r([0-9]+)$'|ForEach-Object {[int]($_.Name.Split('r')[-1])})
            $next=1+[int](($seen|Measure-Object -Maximum).Maximum)
            & "$round/run_job.ps1" -Round le34 -Job "refit_r$next" -Worker "$round/edge_install.py" -Wall 590 -Python $python | Out-Host
            if($LASTEXITCODE){throw "Eastern geographic recovery stopped at refit_r$next. Read the retained physical diagnostic."}
        }
        $existing=@(Get-ChildItem -Path "$round/audit_r*/out/VERIFIED.json" -ErrorAction SilentlyContinue)
        if(-not $existing.Count){
            $seen=@(Get-ChildItem -LiteralPath $round -Directory|Where-Object Name -match '^audit_r([0-9]+)$'|ForEach-Object {[int]($_.Name.Split('r')[-1])})
            $next=1+[int](($seen|Measure-Object -Maximum).Maximum)
            & "$round/run_job.ps1" -Round le34 -Job "audit_r$next" -Worker "$round/edge_verify.py" -Wall 590 -Python $python | Out-Host
            if($LASTEXITCODE){throw "The independent terrain audit stopped at audit_r$next. Corrections remain excluded from the whole-sheet catalogue."}
        }
        Get-ChildItem -LiteralPath $releases -Filter 'eastern-contact-refit-v1-*.json'|ForEach-Object {(Get-Content -Raw -LiteralPath $_.FullName|ConvertFrom-Json).summary}|Group-Object status|Select-Object Name,Count
    } finally {$mutex.ReleaseMutex();$mutex.Dispose()}
} finally {Pop-Location}
