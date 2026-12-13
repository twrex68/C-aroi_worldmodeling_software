param([switch]$WaitForActive)
$ErrorActionPreference='Stop'
$repo=(Resolve-Path (Join-Path $PSScriptRoot '../../../..')).Path
Push-Location -LiteralPath $repo
try {
    if (-not $env:CEAROI_ROOT) { $env:CEAROI_ROOT=(Resolve-Path '../../..').Path }
    $python=Join-Path $env:CEAROI_ROOT 'ChatGPT/world_model/.venv/Scripts/python.exe'
    $round='ChatGPT/world_model/evidence/lc34'
    $env:PYTHONPATH=(Join-Path $repo 'ChatGPT')+[IO.Path]::PathSeparator+(Join-Path $repo 'v3_new_world/modeling/scripts')
    & $python -B "ChatGPT/world_model/evidence/la33/rehydrate.py" --restore lc34
    if($LASTEXITCODE){throw 'Reviewed production inputs failed identity validation'}
    $policy=Get-Content -Raw ChatGPT/world_model/evidence/rg28/EXTERNAL_RETENTION.json|ConvertFrom-Json
    $releaseDir=Join-Path $policy.destination 'releases'
    $mutex=[Threading.Mutex]::new($false,'Local\Cearoi_plain_contact_repair')
    try {
        $acquired=if($WaitForActive){$mutex.WaitOne()}else{$mutex.WaitOne(0)}
    } catch [Threading.AbandonedMutexException] {$acquired=$true}
    if(-not $acquired){throw 'The checked plain-contact correction is already running'}
    function Run-Slice([string]$worker) {
        $seen=@(Get-ChildItem -LiteralPath $round -Directory -Filter "${worker}_r*" |
            ForEach-Object {if($_.Name -match '_r([0-9]+)$'){[int]$Matches[1]}})
        $next=1+[int](($seen|Measure-Object -Maximum).Maximum)
        $id="${worker}_r$next"
        & "$round/run_job.ps1" -Round lc34 -Job $id -Worker "$round/$worker.py" -Wall 590 -Python $python | Out-Host
        if($LASTEXITCODE){throw "$id exited $LASTEXITCODE. Open its retained diagnostic before resuming."}
        return $id
    }
    try {
        do {
            $results=@(Get-ChildItem -LiteralPath $round -Filter '*_owner.result.json')
            $starts=@(Get-ChildItem -LiteralPath $round -Filter '*_owner.start.json')
            $control=Get-Content "$round/CONTROL.json" -Raw | ConvertFrom-Json
            if($control.jobs.Count -gt $results.Count -or $starts.Count -gt $results.Count){
                Start-Sleep -Seconds 12
                continue
            }
            $batches=@(Get-ChildItem -LiteralPath $releaseDir -Filter 'plain-interior-v2-*.json'|
                Where-Object BaseName -Match '^plain-interior-v2-(la33|ln33)-[0-9]{3}$')
            $repairs=@(Get-ChildItem -LiteralPath $releaseDir -Filter 'plain-interior-v2-*-zrepair-*.json')
            $planned=0
            $outstanding=[Collections.Generic.HashSet[string]]::new()
            foreach($batch in $batches){
                $s=(Get-Content -Raw $batch.FullName|ConvertFrom-Json).summary
                $planned+=@($s.planned).Count
                foreach($r in $s.outcomes){if($r.status -in @('SIDE_JOIN_HELD','MORPHOLOGY_HELD')){[void]$outstanding.Add($r.id)}}
            }
            foreach($batch in $repairs){
                $s=(Get-Content -Raw $batch.FullName|ConvertFrom-Json).summary
                foreach($r in $s.outcomes){
                    $lastFit=$batch.BaseName -like '*-v3' -or ($batch.BaseName -like '*-v2' -and $r.status -eq 'MORPHOLOGY_HELD')
                    if($r.status -eq 'VERIFIED' -or $lastFit){[void]$outstanding.Remove($r.id)}
                }
            }
            if($outstanding.Count){[void](Run-Slice 'repair');continue}
            if($planned -eq 586){
                $id=Run-Slice 'verify'
                $check=Get-Content -Raw "$round/$id/out/VERIFIED.json"|ConvertFrom-Json
                if($check.processed -ne 586 -or $check.remaining -ne 0){throw 'Incomplete reviewed plain census'}
                $check|select installed,processed,remaining,dry_samples,dry_area_km2,index
                break
            }
            Start-Sleep -Seconds 45
        } while($true)
    } finally {$mutex.ReleaseMutex();$mutex.Dispose()}
} finally {Pop-Location}
