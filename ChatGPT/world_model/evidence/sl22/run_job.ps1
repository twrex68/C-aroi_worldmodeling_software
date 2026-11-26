param([Parameter(Mandatory)][string]$Job,[Parameter(Mandatory)][int]$Wall,[Parameter(Mandatory)][long]$Bytes)
# D-78. Test the missing outlet stations before the wet-area and datum checks.
$ErrorActionPreference='Stop'
$root=(Get-Location).Path
$round=$PSScriptRoot
$control=Join-Path $round 'CONTROL.json'
$ctl=Get-Content -Raw -LiteralPath $control | ConvertFrom-Json
if ($Job -notmatch '^(stations|gaps|verify|readback|missing)_r[1-9][0-9]*$') {throw 'Unknown job'}
$workerRel='ChatGPT/world_model/evidence/sl22/'+($Job.Split('_')[0])+'.py'
$worker=Join-Path $root $workerRel
$jobDir=Join-Path $round $Job
if ((Test-Path -LiteralPath $jobDir) -or (Test-Path -LiteralPath (Join-Path $round 'checkpoint/CHECKPOINT.json'))) {throw 'Fresh job in open round required'}
$spent=0.0
foreach ($prior in $ctl.jobs) {
    $receipt=Get-Content -Raw -LiteralPath (Join-Path $round ($prior.id+'_owner.result.json')) | ConvertFrom-Json
    if ($receipt.accounting.active_processes -ne 0) {throw 'Previous owner active'}
    $spent+=$receipt.elapsed_seconds
}
$stored=(Get-ChildItem -LiteralPath $round -File -Recurse | Measure-Object Length -Sum).Sum
if ($Wall -le 0 -or $Bytes -le 0 -or $Wall+$spent -gt $ctl.wall_seconds -or $Bytes+$stored+1500000 -gt $ctl.storage_bytes) {throw 'Round cap'}
if ($ctl.layouts_started -ne 0 -or $ctl.attempts_started -ne 0) {throw 'Reference only'}
if ($Job -like 'gaps*') {
    $stationPath=Get-ChildItem -Path (Join-Path $round 'stations_r*/out/STATIONS.json') -ErrorAction Stop
    if (@($stationPath).Count -ne 1 -or !(Get-Content -Raw -LiteralPath $stationPath.FullName|ConvertFrom-Json).all_supported) {throw 'Station gate is closed'}
}
New-Item -ItemType Directory -Path $jobDir -ErrorAction Stop | Out-Null
$ctl.jobs+=@{id=$Job;worker=$workerRel;sha256=(Get-FileHash -LiteralPath $worker -Algorithm SHA256).Hash.ToLower();wall_seconds=$Wall;output_bytes=$Bytes;memory_bytes=4294967296}
$ctl | ConvertTo-Json -Depth 30 | Set-Content -LiteralPath $control -Encoding utf8
$env:PYTHONPATH=Join-Path $root 'ChatGPT'
$env:PYTHONDONTWRITEBYTECODE='1'
$env:OPENBLAS_NUM_THREADS=$env:OMP_NUM_THREADS=$env:MKL_NUM_THREADS=$env:NUMBA_NUM_THREADS='1'
$owner=Join-Path $root 'ChatGPT/world_model/.venv/Scripts/python.exe'
$gis=Join-Path $root 'ChatGPT/gis_conversion_pilot_20261002_v1/.venv/Scripts/python.exe'
# The same GIS runtime decoded the retained Blue Hill Bay surveys.
& $owner -B -m world_model.owned_process_v3 --project $root --cwd $root --work (Join-Path $jobDir 'w') --out (Join-Path $jobDir 'out') --report (Join-Path $round ($Job+'_owner')) --memory-bytes 4294967296 --output-bytes $Bytes --min-free-bytes 68719476736 --wall-seconds $Wall --cpu-count 4 -- $gis -B $worker --root $root --work (Join-Path $jobDir 'w') --out (Join-Path $jobDir 'out')
exit $LASTEXITCODE
