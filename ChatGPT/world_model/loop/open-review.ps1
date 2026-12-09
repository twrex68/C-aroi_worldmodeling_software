$ErrorActionPreference = 'Stop'
$url = 'http://127.0.0.1:8765/'
function Test-TerrainReviewService {
    try { $s = Invoke-RestMethod -Uri ($url + 'api') -TimeoutSec 2; return ($s.workspace -eq $PSScriptRoot) } catch { return $false }
}
if (-not (Test-TerrainReviewService)) {
    $gitDir = git -C $PSScriptRoot rev-parse --path-format=absolute --git-common-dir
    $python = Join-Path (Split-Path $gitDir) 'ChatGPT/world_model/.venv/Scripts/python.exe'
    if (-not (Test-Path -LiteralPath $python)) { $python = (Get-Command python.exe -ErrorAction Stop).Source }
    $process = Start-Process -WindowStyle Hidden -WorkingDirectory $PSScriptRoot -FilePath $python -ArgumentList '-B browser.py' -PassThru
    for ($n = 0; $n -lt 30 -and -not (Test-TerrainReviewService); $n++) {
        if ($process.HasExited) { break }
        Start-Sleep -Milliseconds 200
    }
    if (-not (Test-TerrainReviewService)) { throw 'Could not start terrain review on local port 8765. Check whether another service uses this port.' }
}
Start-Process $url
