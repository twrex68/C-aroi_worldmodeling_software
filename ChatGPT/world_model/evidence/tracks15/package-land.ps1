$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$a=Resolve-Path ../atlas14
$d=Resolve-Path plates_r2/out
$b="$a/build_r2/out"
$data=Get-Content "$b/Review.json" -Raw|ConvertFrom-Json -AsHashtable
$e=$data.districts|Where-Object district -eq "LP-E011"
$e.terrain="Ristvan Riftlands • depressed basin of trapped oceanic crust"
$e.earth="Earlier D07 family superseded here. The geological rift lies in western Lishan."
$data.classes.D07.title="Geological rift • western Lishan only"
$data.classes.D07.form="The legacy D07 colour on E011 marks trapped oceanic crust. The western rift lies in the red markup."
$data.ranges=(Get-Content "../../obligations/records/lp_mountains_20261215/range-check.json" -Raw|ConvertFrom-Json).records
$data.proposals=Get-Content "$d/proposals.json" -Raw|ConvertFrom-Json
$data.gaps=@(Import-Csv screen_r1/out/Edges.csv|Sort-Object {[double]$_.max_px} -Descending|ForEach-Object {[ordered]@{id=$_.system;area=$_.edge;x=([double]$_.max_x/2);y=([double]$_.max_y/2)}})
$now=Resolve-Path outlet_r1/out
$row=$data.edges|Where-Object edge -eq 'ink-10-e01'
if(!$row){throw 'old edge missing'}
$row.edge='R06-dec15'
$row.upstream='E040 lake 4'
$row.downstream='sea via E031'
$row.district_land='LP-E040 LP-E065 LP-E024 LP-E015 LP-E031'
$row.author_revision='B replaces the southern outlet'
foreach($t in $data.districts|Where-Object district -in LP-E015,LP-E031){$t.rivers=("$($t.rivers) R06").Trim()}
$data.gaps=@([ordered]@{id='R06';area='December outlet';x=2212;y=2091})+@($data.gaps|Where-Object area -ne 'ink-10-e01')
if($data.gaps.Count -ne 19){throw 'jump count'}

$data.contacts=Get-Content "land_r3/out/contacts.json" -Raw|ConvertFrom-Json -AsHashtable
foreach($r in $data.ranges){
 $m=$data.contacts.markers[$r.id]
 if(!$m.on_dry){
  if(!$m.near_yx){throw "No dry target on $($r.id)"}
  $r.x=$m.near_yx[1]/2
  $r.y=$m.near_yx[0]/2
  $r.proposal+=" Review centered on dry land within the range. The original label lies over water."
 }
}

$data.landforms=Get-Content "C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\.claude\worktrees\obligations-registry\ChatGPT\world_model\obligations\records\landforms_20261215/landforms.json" -Raw|ConvertFrom-Json -AsHashtable
$images=@{}
foreach($k in 'Base','Geology','Local','Structure','Borders','Ranges','Earlier','Rivers','Lakes','IDs','Basins','Markup','Pins','Index'){
 $f=if($k -eq 'Rivers'){"$a/ink_r1/out/Authored.png"}elseif(Test-Path "$d/$k.png"){"$d/$k.png"}else{"$b/$k.png"}
 if($k -in "Earlier","Rivers"){$f="$now/$k.png"}
 $images[$k]=[Convert]::ToBase64String([IO.File]::ReadAllBytes($f))
}
$html=(Get-Content land-view.in -Raw).Replace('__DATA__',($data|ConvertTo-Json -Depth 12 -Compress)).Replace('__IMAGES__',($images|ConvertTo-Json -Compress))
$html|Set-Content LP-current.html -Encoding utf8NoBOM
$html.Split('<script>')[1].Split('</script>')[0]|node --check
if($LASTEXITCODE){throw 'syntax'}
Compress-Archive -Path LP-current.html,"$d/01-Mountains-map.png","../../obligations/records/lp_mountains_20261215/RULING.txt","$now/02-Rivers*.png","$now/R06.png","$now/OUTLET.json","$d/03-Mainland*.png","$d/proposals.json","../../obligations/records/lp_mountains_20261215/range-check.json","C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\.claude\worktrees\obligations-registry\ChatGPT\world_model\obligations\records\landforms_20261215/landforms.json","C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\.claude\worktrees\obligations-registry\ChatGPT\world_model\obligations\records\landforms_20261215/LANDFORMS.txt" -DestinationPath LP-current.zip -Force





