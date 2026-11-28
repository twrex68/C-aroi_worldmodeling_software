param([Parameter(Mandatory=$true)][ValidateSet('la33','ln33','le34')][string]$Round,
      [switch]$WaitForActive,
      [ValidateSet('lw34','ls34')][string]$EvidenceRound)
# Run from the obligations-registry checkout. Each owner handles one bounded slice.
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '../../../..')).Path
Push-Location -LiteralPath $repo
try {
    if (-not $env:CEAROI_ROOT) { $env:CEAROI_ROOT = (Resolve-Path '../../..').Path }
    $python = Join-Path $env:CEAROI_ROOT 'ChatGPT/world_model/.venv/Scripts/python.exe'
    $base = "ChatGPT/world_model/evidence/$Round"
    $record = $base
    $ownerRound = $Round
    if ($EvidenceRound) {
        if ($Round -eq 'le34') { throw 'The eastern source uses its own production evidence round' }
        if ((($Round -eq 'la33') -ne ($EvidenceRound -eq 'lw34'))) { throw 'Mismatched source and owner rounds' }
        $record = "ChatGPT/world_model/evidence/$EvidenceRound"
        $ownerRound = $EvidenceRound
    }
    $env:PYTHONPATH=(Join-Path $repo 'ChatGPT')+[IO.Path]::PathSeparator+(Join-Path $repo 'v3_new_world/modeling/scripts')
    & $python -B "ChatGPT/world_model/evidence/la33/rehydrate.py" --restore $ownerRound
    if ($LASTEXITCODE) { throw 'Immutable reviewed production inputs failed their identity check' }
    $expected = @( (Get-Content -Raw "$base/survey_r1/out/CONTACTS.json" | ConvertFrom-Json).contacts ).Count
    $indexPattern = if ($Round -eq 'le34') { 'restart/whole-LP/plain-interior-east-index-*' } else { "restart/whole-LP/plain-interior-v2-$Round-index-*" }
    $mutex = [Threading.Mutex]::new($false, "Local\Cearoi_lake_plain_$Round")
    try {
        $acquired = if ($WaitForActive) { $mutex.WaitOne() } else { $mutex.WaitOne(0) }
    } catch [Threading.AbandonedMutexException] { $acquired = $true }
    if (-not $acquired) { throw "A $Round dispatcher is already active" }
    function Run-Slice([string]$worker) {
        $ids = @(Get-ChildItem -LiteralPath $record -Directory -Filter "${worker}_r*" |
            ForEach-Object { if ($_.Name -match '_r([0-9]+)$') { [int]$Matches[1] } })
        $next = 1 + [int](($ids | Measure-Object -Maximum).Maximum)
        $job = "${worker}_r$next"
        & "$record/run_job.ps1" -Round $ownerRound -Job $job -Worker "$base/$worker.py" -Wall 590 -Python $python | Out-Host
        if ($LASTEXITCODE) { throw "$job exited $LASTEXITCODE. Its receipt is retained. Correct the reported fault before resuming." }
        return $job
    }
    try {
        $existing = @(Get-ChildItem -Path "$base/verify_r*/out/VERIFIED.json","$record/verify_r*/out/VERIFIED.json" -ErrorAction SilentlyContinue |
            ForEach-Object { Get-Content $_.FullName -Raw | ConvertFrom-Json } |
            Where-Object { $_.index -like $indexPattern -and $_.processed -eq $expected -and $_.remaining -eq 0 })
        if ($existing.Count) {
            $existing[-1] | Select-Object processed,installed,blocks,dry_samples,dry_area_km2,index
            return
        }
        do {
            $carve = @(Run-Slice 'carve')[-1]
            $release = Get-Content -LiteralPath "$record/$carve/out/PUBLISHED.json" -Raw | ConvertFrom-Json
            $last = @($release.batches)[-1]
            $complete = $release.all_groups_present -or ($last -and $last.batch -match '-([0-9]+)$' -and [int]$Matches[1] -eq $release.group_count)
        } until ($complete)
        $verify = @(Run-Slice 'verify')[-1]
        $result = Get-Content -LiteralPath "$record/$verify/out/VERIFIED.json" -Raw | ConvertFrom-Json
        if ($result.processed -ne $expected -or $result.remaining -ne 0) { throw "$Round census mismatch" }
        $result | Select-Object processed,installed,blocks,dry_samples,dry_area_km2,index
    } finally {
        $mutex.ReleaseMutex()
        $mutex.Dispose()
    }
} finally { Pop-Location }
