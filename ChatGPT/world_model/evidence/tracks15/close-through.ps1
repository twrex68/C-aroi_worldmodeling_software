$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$job=Get-Content network_r2_owner.result.json -Raw|ConvertFrom-Json
if($job.exit_code -ne 0 -or $job.accounting.active_processes -ne 0){throw 'incomplete'}
$i=Get-Content network_r2/out/index.json -Raw|ConvertFrom-Json
$j=Get-Content network_r2/out/join.json -Raw|ConvertFrom-Json
if($i.crossing_links.Count -ne 89 -or $i.join_sources -ne $j.local_total){throw 'link mismatch'}
$s=Get-Content through-report.in -Raw
$s+="`n## Saved network`n`n[Regional graph](network_r2/out/regional.npz) · [Index](network_r2/out/index.json) · [Confluence](network_r2/out/join.json)`n`nThe extraction contains $($i.closure) native cells, including $($i.upstream) unique cells in or draining into the panel. The common downstream path contains $($i.downstream_cells) samples including the junction and ocean endpoint. The junction receives $($j.local_total) cells from the extracted graph including itself. Its regional total is $($j.regional_total). Counts are inclusive. Downstream tributaries that never enter this panel are outside the extraction.`n`nEach row of native_yx is a zero-based LP row and column. receiver_index points to a row in the same archive. Only the ocean terminal points to itself. ground_m is the C2 source height. regional_count includes upstream contributions in the larger C2 crop. inside denotes the panel, upstream includes the panel and all upstream contributors, and main_inlet_upstream isolates the principal inlet catchment. Branch codes 1, 2 and 3 identify the main in-panel path, the branch carrying the retained river and their common downstream path. Other cells use 0. Each crossing_links entry corresponds in order to crossings.json, with zero-based successor crossing indices. Boxes use exclusive upper bounds.`n`nThe first extraction failed a confluence accounting assertion that omitted the junction cell. The corrected run checks all immediate donors plus the cell itself, compares the extracted upstream counts with the regional graph, and reads every saved coordinate, elevation, receiver and crossing back against the source."
$s|Set-Content REGIONAL-CONTINUITY.md -Encoding utf8NoBOM
./receipts15.ps1
Get-FileHash network_r2/out/regional.npz|Select-Object -ExpandProperty Hash
