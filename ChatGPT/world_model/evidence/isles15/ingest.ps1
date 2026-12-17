$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$prefix='ChatGPT/world_model/obligations/records/lp_islands_20261215'
$folder=Resolve-Path ../../obligations/records/lp_islands_20261215
$book=Get-Content "$folder/annotations.json" -Raw|ConvertFrom-Json -AsHashtable
$cards=Get-Content "$folder/cards.json" -Raw|ConvertFrom-Json -AsHashtable
if($book.schema -ne 'LP-island-districts-v1' -or $book.islands.Count -ne 22 -or $cards.Count -ne 22){throw 'source'}
$doc=[ordered]@{schema='lp-island-guidance-v1';source_sha256=(Get-FileHash "$folder/annotations.json").Hash;islands=[ordered]@{}}
$rows=@()
foreach($t in $cards){
 $id=$t.id
 $v=$book.islands[$id]
 if(($v.native_bbox -join ',') -ne ($t.native_bbox -join ',') -or ($v.card_xywh -join ',') -ne ($t.card_xywh -join ',')){throw $id}
 $y,$x,$y1,$x1=$t.native_bbox
 $u,$w,$width,$height=$t.card_xywh
 $features=@()
 foreach($m in $v.marks){
  $role=if($m.kind -eq 'Boundary'){'boundary_guide'}elseif($m.text -match '^(volcanic )?mountains?$'){'main_range_region'}else{'transition_guide'}
  $points=[Collections.Generic.List[object]]::new()
  foreach($xy in $m.xy){
   $tx,$ty=$xy
   $ny=$y+($ty-$w)*($y1-$y)/$height
   $nx=$x+($tx-$u)*($x1-$x)/$width
   if([math]::Abs($u+($nx-$x)*$width/($x1-$x)-$tx) -gt 0.00001 -or [math]::Abs($w+($ny-$y)*$height/($y1-$y)-$ty) -gt 0.00001){throw 'round trip'}
   $points.Add(@($ny,$nx))
  }
  $features+=@{kind=$m.kind;role=$role;text=$m.text;native_edge_yx=$points}
 }
 $ranges=@($features|Where-Object role -eq 'main_range_region')
 $mode=if(!$features.Count){'free'}elseif($ranges.Count){'retain main range regions and guide transitions'}else{'guide transitions'}
 $doc.islands[$id]=[ordered]@{name=$t.name;area_km2=$t.km2;mode=$mode;prior_feature=$t.feature;marks=$features;notes=$v.notes}
 $rows+=[pscustomobject]@{id=$id;name=$t.name;mode=$mode;km2=$t.km2;range_labels=$ranges.Count;marks=$features.Count;prior=$t.feature}
}
$doc|ConvertTo-Json -Depth 16 -Compress|Set-Content "$folder/guidance.json" -Encoding utf8NoBOM
$rows|Export-Csv Island-summary.csv
$raw=Get-Content "$folder/annotations.json" -Raw
$html=(Get-Content Islands.html -Raw).Replace('let book={schema,islands:{}},dirty=false','let book='+$raw.Replace('<','\u003c')+',dirty=false').Replace('Island districts</strong>','Island districts • authored</strong>').Replace('Draw red boundaries, then select Label, enter text and click inside a region. Use purple for fixed features and blue for rivers. Leave undecided ground blank.','Keep the main ranges in their marked regions. Other markings guide transitions. Blank islands allow free terrain design. Larger islands should have greater regional variety.').Replace('Marked mountain chains retain 90–95% of their character. Other districts retain 75–90%. Local variation follows the neighbours.','The saved drawing is preloaded. Use Save all islands to export any further edits.')
$html|Set-Content Islands-authored.html -Encoding utf8NoBOM
$html.Split('<script>')[1].Split('</script>')[0]|node --check
if($LASTEXITCODE){throw 'viewer'}
$rows|Group-Object mode|Select-Object Name,Count
$rows|Measure-Object marks,range_labels -Sum|Select-Object Property,Sum
