$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$json=(Resolve-Path ../../obligations/REGISTRY.json).Path
$csv=(Resolve-Path ../../obligations/REGISTRY.csv).Path
$raw=[IO.File]::ReadAllText($json)
$c=[IO.File]::ReadAllText($csv)
$old=$raw|ConvertFrom-Json -AsHashtable
$prior=($old.obligations|Where-Object obligation_id -eq OBL-D112-LP-MEGA-RIVERS).decision
$amend=$prior+' Amendment OBL-20261215-LP-R06-OUTLET replaces only ink-10-e01 with the December outlet via E065, E024, E015 and E031.'
if(!$prior -or !$c.Contains($prior) -or $raw.Contains('OBL-20261215-LP-R06-OUTLET')){throw 'check current rows'}
$base='ChatGPT/world_model/obligations/records/lp_r06_20261215'
$guide=Get-Content outlet_r1/out/OUTLET.json -Raw|ConvertFrom-Json -AsHashtable
$ob=[ordered]@{obligation_id='OBL-20261215-LP-R06-OUTLET';source_id='AUTHOR-20261215-LP-R06';date='2026-12-15';sheets=@('lp');place='LP E040 lake 4 outlet';decision='Replace D-112 ink-10-e01 with the December outlet from lake 4 via E065, E024, E015 and E031 to sea. Keep both inflows. Prevent a second outlet on the legacy channel.';values=@();source_file="$base/RULING.txt";source_line=3;author_verbatim='B';status='CURRENT';status_reason='Choice B resolves the R06 outlet. Shoreline ties and physical routing remain open.';carrier='STAGED_CONTROL';carrier_evidence="$base/OUTLET.json";locator=@{type='bboxes';yxyx_list=$guide.yxyx_list;note='Native LP search boxes for both outlet courses and shore contacts. No corridor width implied.'};named_artifacts=@("$base/RULING.txt","$base/OUTLET.json")}
$next=$raw.Replace($prior,$amend).Replace('"CURRENT": 429','"CURRENT": 430').Replace('"STAGED_CONTROL": 125','"STAGED_CONTROL": 126').Replace('"with_machine_locator": 220','"with_machine_locator": 221').Replace('"lp": 253','"lp": 254')
$i=$next.LastIndexOf(']')
$next=$next.Substring(0,$i).TrimEnd()+",`n  "+($ob|ConvertTo-Json -Depth 12 -Compress)+"`n ]`n}`n"
$rec=[ordered]@{}
foreach($field in ((Get-Content $csv -First 1).Split(','))){$rec[$field]=$ob[$field]}
$rec.has_locator='True'
$rec.values=''
$rec.sheets='lp'
$line=([pscustomobject]$rec|ConvertTo-Csv -UseQuotes AsNeeded)[1]
$body=$c.Replace($prior,$amend).TrimEnd()+"`n"+$line+"`n"
$parsed=$next|ConvertFrom-Json -AsHashtable
$rows=$body|ConvertFrom-Csv
if($parsed.obligations.Count -ne ($old.obligations.Count+1) -or $rows.Count -ne $parsed.obligations.Count -or $rows[-1].author_verbatim -ne 'B' -or $parsed.meta.counts.status.CURRENT -ne 430){throw "counts $($rows.Count) $($parsed.obligations.Count)"}
Copy-Item outlet_r1/out/OUTLET.json ../../obligations/records/lp_r06_20261215/
[IO.File]::WriteAllText($json,$next)
[IO.File]::WriteAllText($csv,$body)
$rows.Count
