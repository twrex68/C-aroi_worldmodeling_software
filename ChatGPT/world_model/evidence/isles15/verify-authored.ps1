$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$testFile=Join-Path $PSScriptRoot 'test-authored.html'
((Get-Content Islands-authored.html -Raw)+(Get-Content check-authored.in -Raw))|Set-Content $testFile -Encoding utf8NoBOM
$profile=Join-Path $env:TEMP ('LP-check-'+[guid]::NewGuid())
$uri=[uri]::new($testFile).AbsoluteUri
$edge='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'
$process=Start-Process -FilePath $edge -ArgumentList @('--headless','--disable-gpu','--disable-background-networking','--no-first-run',("--user-data-dir="+$profile),'--virtual-time-budget=8000','--dump-dom',$uri) -WindowStyle Hidden -PassThru -Wait -RedirectStandardOutput "$profile.txt" -RedirectStandardError "$profile.log"
$dom=Get-Content "$profile.txt" -Raw
if($dom -match 'data-qa="([^"]+)"'){$Matches[1]}else{Get-Content "$profile.log" -Tail 2; if($dom){$dom.Substring(0,160)}}


