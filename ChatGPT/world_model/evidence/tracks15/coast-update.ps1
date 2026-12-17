$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$dir=Resolve-Path ../../obligations/records/landforms_20261215
$f=Get-Content "$dir/landforms.json" -Raw|ConvertFrom-Json -AsHashtable
$a=$f.features|Where-Object id -eq F10
$b=$f.features|Where-Object id -eq F11
$a.districts=@('LP-E017')
$b.districts=@('LP-E017','LP-E016','LP-E018')
$a.screen_note='E012 falls within the approved fjord district. E017 is an alternative for either Dover or Moher if the rock supports it. Never assume both on the same face.'
$b.screen_note='E049 and E050 are entirely within the approved fjord district along their mapped ocean shores. Keep their fjord relief. Compare E017 with E016 and E018 for ordinary cliff terrain. The E017 group follows an exact grid diagonal.'
$f|ConvertTo-Json -Depth 15|Set-Content "$dir/landforms.json" -Encoding utf8NoBOM
$s=Get-Content land-panel.in -Raw
$s=$s.Replace(' box.append(head,body)'," box.append(head,body)`n if(f.screen_note){let note=document.createElement('p');note.textContent=f.screen_note;box.append(note)}")
$s=$s.Replace('   else{selectRow(id);',((Get-Content cliff-view.in -Raw)+"`n   else{selectRow(id);"))
$s=$s.Replace("   p.textContent=id.slice", "   const coast=data.coast.districts[id]`n   if(coast)items.push(coast.fjord_district+' of '+coast.ocean+' shore pixels inside R122 fjord country')`n   if(f.screen_note)items.push('Review group at 48 steps · '+coast.review.n+' connected cells')`n   p.textContent=id.slice").Replace('Open water uses 24 uninterrupted grid steps along each of eight compass directions. Rock layers and wave exposure still need verification.','Counts use 24 uninterrupted grid steps in at least three of eight directions. Buttons center on the largest connected group still passing at 48 steps. These are search areas. Rock, wave climate and lake seals need verification.')
$s|Set-Content land-panel.in
(Get-Content current.ps1 -Raw).Replace('$data.contacts=',('$data.coast=Get-Content "coast_r2/out/coast.json" -Raw|ConvertFrom-Json -AsHashtable'+"`n"+'$data.contacts=')).Replace('LP-current.html,"land_r3','LP-current.html,"coast_r2/out/coast.json","COAST-CHECK.txt","land_r3')|Set-Content current.ps1
(Get-Content build-land.ps1 -Raw).Replace('District buttons show district centers. Only Carrand has a fixed review box here.','Cliff buttons show shoreline search areas. Other district buttons show district centers. Carrand has an approved review box.')|Set-Content build-land.ps1
(Get-Content check-land.in -Raw).Replace("!el('landDetail').textContent.includes('152 of 383')","!el('landDetail').textContent.includes('13 connected cells')||!el('landDetail').textContent.includes('E049 and E050')").Replace("btn.click();if(f.native_yx?", "btn.click();if(f.screen_note){const [y,x]=data.coast.districts[current].review.focus;if(parseFloat(el('ring').style.left)!==x/2-80||parseFloat(el('ring').style.top)!==y/2-80||el('ring').style.display!=='block')throw Error('coast focus')}if(f.native_yx?")|Set-Content check-land.in
