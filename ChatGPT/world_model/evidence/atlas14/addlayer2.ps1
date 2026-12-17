$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$html=Get-Content LP-review.html -Raw
$im=[Convert]::ToBase64String([IO.File]::ReadAllBytes("$PSScriptRoot/ink_r1/out/Authored.png"))
$hits=(Get-Content ink_r1/out/registration.json -Raw|ConvertFrom-Json).touch|ConvertTo-Json -Compress
$html=$html.Replace("const hit=idx", "images.Authored='$im';const touches=$hits;const hit=idx").Replace("'Borders','Rivers','Lakes'","'Borders','Rivers','Authored','Lakes'").Replace("!['Geology','Local','Structure'].includes(k)","!['Geology','Local','Structure','Rivers'].includes(k)").Replace("Rivers:'Dark blue","Authored:'15 Dec • Required story rivers, provisional ink trace. Gaps may be obscured. Enable Rivers for the earlier D-112 layer.',Rivers:'D-112 • Dark blue").Replace("Major branches · ","15 Dec ink · '+(touches[k]?'observed':'no sample')+'<br>D-112 branches · ").Replace("14 DEC 2026","15 DEC 2026").Replace('R numbers follow','The 15 December drawing requires every marked river for stories and cities. Additional tributaries remain open. District review is pending. R numbers follow').Replace('A blank river field','The ink trace is a screening layer. Its strokes do not define channel widths or confirm flow direction. A blank D-112 field')
if(!$html.Contains("Authored:'15 Dec") -or !$html.Contains("'Rivers','Authored','Lakes'")){throw 'merge'}
$html=$html.Replace('img,canvas{','img:nth-child(6){filter:hue-rotate(140deg)}img,canvas{').Replace('D-112 • Dark blue','D-112 • Rust').Replace('Rivers for the earlier','Rivers for the earlier')
$html|Set-Content LP-rivers.html -Encoding utf8NoBOM
$html.Split('<script>')[1].Split('</script>')[0]|node --check
if($LASTEXITCODE){throw 'syntax'}


