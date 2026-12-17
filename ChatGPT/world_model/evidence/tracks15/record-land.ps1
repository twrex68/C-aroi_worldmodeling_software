$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$base='ChatGPT/world_model/obligations/records/landforms_20261215'
$json=(Resolve-Path ../../obligations/REGISTRY.json).Path
$csv=(Resolve-Path ../../obligations/REGISTRY.csv).Path
$raw=[IO.File]::ReadAllText($json)
$c=[IO.File]::ReadAllText($csv)
$ob=($raw|ConvertFrom-Json -AsHashtable).obligations[-1]
if($ob.obligation_id -ne 'OBL-20261215-WORLD-EROSION'){throw 'check registry'}
$ob.obligation_id='OBL-20261215-WORLD-LANDFORMS'
$ob.source_id='AUTHOR-20261215-WORLD-LANDFORMS'
$ob.place='District interiors, coasts and drainage'
$ob.decision='Mix distinctive local landforms with ordinary terrain where geography supports them. Keep district dominance, drainage, passes and authored geography. See the reference list for examples.'
$ob.status_reason='The diversity rule is authored. LP search areas are proposals. Moher is an unconfirmed interpretation.'
$ob.author_verbatim=(Get-Content ../../obligations/records/landforms_20261215/LANDFORMS.txt)[2..18] -join "`n"
$ob.author_verbatim=$ob.author_verbatim.TrimEnd()
if(!$ob.author_verbatim.EndsWith('interesting features.')){throw $ob.author_verbatim}
$ob.source_file="$base/LANDFORMS.txt"
$ob.carrier_evidence="$base/landforms.json"
$ob.named_artifacts=@($ob.source_file,$ob.carrier_evidence)
$next=$raw.Replace('"CURRENT": 437','"CURRENT": 438').Replace('"STANDING_RULE": 98','"STANDING_RULE": 99').Replace('"lp": 261','"lp": 262').Replace('"world": 43','"world": 44')
$next=$next.Substring(0,$next.LastIndexOf(']')).TrimEnd()+",`n  "+($ob|ConvertTo-Json -Depth 12 -Compress)+"`n ]`n}`n"
$rec=[ordered]@{}
foreach($field in ((Get-Content $csv -First 1).Split(','))){$rec[$field]=$ob[$field]}
$rec.has_locator=$false
$rec.values=''
$rec.sheets='world lp'
$body=$c.TrimEnd()+"`n"+([pscustomobject]$rec|ConvertTo-Csv -UseQuotes AsNeeded)[1]+"`n"
$p=$next|ConvertFrom-Json -AsHashtable
$rows=$body|ConvertFrom-Csv
if($rows.Count -ne 489 -or $p.obligations.Count -ne 489 -or $p.meta.counts.status.CURRENT -ne 438 -or $rows[-1].author_verbatim -ne $ob.author_verbatim){throw 'invalid append'}
[IO.File]::WriteAllText($json,$next)
[IO.File]::WriteAllText($csv,$body)
$rows[-1].obligation_id
