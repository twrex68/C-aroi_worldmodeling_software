$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$base='ChatGPT/world_model/obligations/records/lp_mountains_20261215'
$dir=Resolve-Path ../../obligations/records/lp_mountains_20261215
$quote=(Get-Content "$dir/RULING.txt")[2]
$guide=Get-Content plates_r2/out/range-check.json -Raw|ConvertFrom-Json -AsHashtable
$types=[ordered]@{
M01=@('Andean with Alpine valleys','Shieldwall Mountains • High ranges separated by broad fertile valleys. Combine Andean scale with Alpine valley forms.')
M02=@('Slightly eroded Alpine','Ristvan Mountains • Slight erosion softens the Alpine relief.')
M03=@('Extreme Alpine','Dragontail Mountains • Sharp summits, dramatic valleys and strong relief.')
M06=@('Huangshan, China','Mask Mountains • Use Huangshan as the visual reference for steep, clustered rock peaks. Retain the western front.')
M10=@('Volcanic island','Volcanic island terrain takes precedence over free composition within this footprint. Vary the island interior.')
M13=@('Coastal Andean','Place Andean mountain relief along the coast. Front bearing remains open.')
}
$guide.erosion='Generally keep mountain relief less worn than the Appalachians. The planet is about 2.7 billion years old. No numerical erosion rate is implied.'
$guide.source_file="$base/RULING.txt"
$json=(Resolve-Path ../../obligations/REGISTRY.json).Path
$csv=(Resolve-Path ../../obligations/REGISTRY.csv).Path
$raw=[IO.File]::ReadAllText($json)
$c=[IO.File]::ReadAllText($csv)
$old=$raw|ConvertFrom-Json -AsHashtable
if($raw.Contains('OBL-20261215-LP-M01')){throw 'Already registered'}
$add=foreach($id in (@($types.Keys)+@('EROSION'))){
 $globalRule=$id -eq 'EROSION'
 $loc=$null
 $sheets=@('lp')
 $place='World mountain erosion'
 $decision=$guide.erosion
 $carrier='STANDING_RULE'
 $reason='General visual guidance. Review earlier Ela Tarem Appalachian comparisons for degree of wear.'
 if(!$globalRule){
  $n=[int]$id.Substring(1)
  $r=$guide.records|Where-Object id -eq $id
  if($r.atlas_id -ne "LP-R$($id.Substring(1))" -or $n -notin $guide.raw_ids){throw $id}
  $r.previous_type=$r.type
  $r.previous_source=$r.source
  $r.type,$r.proposal=$types[$id]
  $r.provisional=$false
  $r.source="$base/RULING.txt"
  $place="$id / $($r.atlas_id)"
  $decision="$($r.type). $($r.proposal)"
  $carrier='STAGED_CONTROL'
  $reason='Authored mountain character. Retain existing footprints, front bearings and drainage obligations.'
  $loc=[ordered]@{type='npz_label';path='v3_new_world/modeling/intermediates/rf1/ranges_20260918_v3/lp_ranges.npz';key='range_id';values=@($n)}
 }else{$sheets=@('world','lp')}
 $key=if($globalRule){'WORLD-EROSION'}else{"LP-$id"}
 [ordered]@{obligation_id="OBL-20261215-$key";source_id="AUTHOR-20261215-$key";date='2026-12-15';sheets=$sheets;place=$place;decision=$decision;values=@();source_file="$base/RULING.txt";source_line=3;author_verbatim=$quote;status='CURRENT';status_reason=$reason;carrier=$carrier;carrier_evidence="$base/range-check.json";locator=$loc;named_artifacts=@("$base/RULING.txt","$base/range-check.json")}
}
$next=$raw.Replace('"CURRENT": 430','"CURRENT": 437').Replace('"STAGED_CONTROL": 126','"STAGED_CONTROL": 132').Replace('"STANDING_RULE": 97','"STANDING_RULE": 98').Replace('"with_machine_locator": 221','"with_machine_locator": 227').Replace('"lp": 254','"lp": 261').Replace('"world": 42','"world": 43')
$next=$next.Substring(0,$next.LastIndexOf(']')).TrimEnd()
$body=$c.TrimEnd()
foreach($ob in $add){
 $next+=",`n  "+($ob|ConvertTo-Json -Depth 12 -Compress)
 $rec=[ordered]@{}
 foreach($field in ((Get-Content $csv -First 1).Split(','))){$rec[$field]=$ob[$field]}
 $rec.has_locator=[bool]$ob.locator
 $rec.values=''
 $rec.sheets=$ob.sheets -join ' '
 $body+="`n"+([pscustomobject]$rec|ConvertTo-Csv -UseQuotes AsNeeded)[1]
}
$next+="`n ]`n}`n"
$p=$next|ConvertFrom-Json -AsHashtable
$rows=$body|ConvertFrom-Csv
if($rows.Count -ne 488 -or $p.obligations.Count -ne 488 -or $p.meta.counts.status.CURRENT -ne 437 -or $rows[-1].author_verbatim -ne $quote){throw 'invalid append'}
$guide|ConvertTo-Json -Depth 12|Set-Content "$dir/range-check.json" -Encoding utf8NoBOM
[IO.File]::WriteAllText($json,$next)
[IO.File]::WriteAllText($csv,$body+"`n")
$guide.records|Where-Object proposal|Select-Object id,type,front_bearing_deg
