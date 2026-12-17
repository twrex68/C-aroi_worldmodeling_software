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
$data.ranges=(Get-Content "$d/range-check.json" -Raw|ConvertFrom-Json).records
$data.proposals=Get-Content "$d/proposals.json" -Raw|ConvertFrom-Json
$data.gaps=@(Import-Csv screen_r1/out/Edges.csv|Sort-Object {[double]$_.max_px} -Descending|ForEach-Object {[ordered]@{id=$_.system;area=$_.edge;x=([double]$_.max_x/2);y=([double]$_.max_y/2)}})
$images=@{}
foreach($k in 'Base','Geology','Local','Structure','Borders','Ranges','Earlier','Rivers','Lakes','IDs','Basins','Markup','Pins','Index'){
 $f=if($k -eq 'Rivers'){"$a/ink_r1/out/Authored.png"}elseif(Test-Path "$d/$k.png"){"$d/$k.png"}else{"$b/$k.png"}
 $images[$k]=[Convert]::ToBase64String([IO.File]::ReadAllBytes($f))
}
$html=(Get-Content viewer.in -Raw).Replace('__DATA__',($data|ConvertTo-Json -Depth 12 -Compress)).Replace('__IMAGES__',($images|ConvertTo-Json -Compress))
$html|Set-Content LP-author.html -Encoding utf8NoBOM
$html.Split('<script>')[1].Split('</script>')[0]|node --check
if($LASTEXITCODE){throw 'syntax'}
Compress-Archive -Path LP-author.html,"$d/01-Mountains.png","$d/02-Rivers.png","$d/03-Mainland.png","$d/*-map.png","$d/proposals.json","$d/range-check.json","screen_r1/out/Edges.csv" -DestinationPath LP-author.zip -Force


