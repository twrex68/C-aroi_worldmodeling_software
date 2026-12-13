# Read-only text-source quote/citation check; no numerical world data.
$ErrorActionPreference='Stop'
$notesProject='C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding'
$notesWorktree=Join-Path $notesProject '.claude/worktrees/obligations-registry'
$notesOut=Join-Path $notesWorktree 'ChatGPT/physical_model/terrain-audit-2026-11-30'
$notesMergedPath=Join-Path $notesProject 'ChatGPT/terrain_progress_audit_20261123/full_history/MERGED.json'
$notesMerged=Get-Content -LiteralPath $notesMergedPath -Raw|ConvertFrom-Json
$notesRegistryPath=Join-Path $notesWorktree 'ChatGPT/world_model/obligations/REGISTRY.csv'
$notesRegistry=Import-Csv -LiteralPath $notesRegistryPath
$notesCache=@{}
$notesChecks=[Collections.Generic.List[object]]::new()
$notesSourceErrors=[Collections.Generic.List[object]]::new()
function Normalize-NotesText([string]$notesText){
 [regex]::Replace(([regex]::Replace($notesText,'(?m)^[ \t]*>[ \t]?','')).Replace('*',''),'\s+',' ').Trim()
}
foreach($notesRow in $notesMerged.rows){
 $notesRelative=[string]$notesRow.source_file
 $notesPath=if([IO.Path]::IsPathRooted($notesRelative)){$notesRelative}else{Join-Path $notesProject $notesRelative}
 if(-not(Test-Path -LiteralPath $notesPath -PathType Leaf)){
  $notesAlternative=Join-Path $notesWorktree $notesRelative
  if(Test-Path -LiteralPath $notesAlternative -PathType Leaf){$notesPath=$notesAlternative}
 }
 if(-not $notesCache.ContainsKey($notesPath)){
  try{
   $notesRaw=[IO.File]::ReadAllText($notesPath)
   $notesCache[$notesPath]=@{raw=$notesRaw;normal=(Normalize-NotesText $notesRaw);sha256=(Get-FileHash -LiteralPath $notesPath -Algorithm SHA256).Hash}
  }catch{
   $notesCache[$notesPath]=@{error=$_.Exception.Message}
   $notesSourceErrors.Add(@{path=$notesPath;error=$_.Exception.Message})
  }
 }
 if(-not $notesRow.author_verbatim){continue}
 $notesQuote=$notesRow.author_verbatim
 $notesSource=$notesCache[$notesPath]
 $notesCheck=[ordered]@{id=$notesRow.id;kind=$notesRow.kind;date=$notesRow.date;source=$notesPath;source_line_claim=$notesRow.source_line;quote=$notesQuote}
 if($notesSource.error){$notesCheck.status='SOURCE_UNREADABLE';$notesCheck.error=$notesSource.error}
 elseif($notesQuote -isnot [string]){$notesCheck.status='NONSTRING_QUOTE'}
 else{
  $notesExact=$notesSource.raw.IndexOf($notesQuote,[StringComparison]::Ordinal)
  if($notesExact -ge 0){
   $notesCheck.status='EXACT_SUBSTRING'
   $notesCheck.actual_first_line=($notesSource.raw.Substring(0,$notesExact) -split '`n').Count
  }elseif($notesSource.normal.Contains((Normalize-NotesText $notesQuote))){$notesCheck.status='MARKUP_WHITESPACE_NORMALIZED_ONLY'}
  else{$notesCheck.status='NO_LITERAL_MATCH'}
  $notesCheck.source_sha256=$notesSource.sha256
 }
 $notesChecks.Add([pscustomobject]$notesCheck)
}
$notesIds=@{}
foreach($notesReg in $notesRegistry){$notesIds[[string]$notesReg.source_id]=$true}
$notesMissing=@($notesMerged.rows|Where-Object {-not $notesIds.ContainsKey([string]$_.id)})
$notesOverlap=@($notesMerged.rows|Where-Object {$notesIds.ContainsKey([string]$_.id)}).Count
$notesSummary=[ordered]@{
 merged_identity=@{path=$notesMergedPath;sha256=(Get-FileHash -LiteralPath $notesMergedPath -Algorithm SHA256).Hash}
 registry_identity=@{path=$notesRegistryPath;sha256=(Get-FileHash -LiteralPath $notesRegistryPath -Algorithm SHA256).Hash}
 merged_rows=$notesMerged.rows.Count
 merged_unique_ids=@($notesMerged.rows.id|Select-Object -Unique).Count
 merged_kind_counts=@($notesMerged.rows|Group-Object kind|Select-Object Name,Count)
 quoted_rows=$notesChecks.Count
 source_files=$notesCache.Count
 quote_status_counts=@($notesChecks|Group-Object status|Select-Object Name,Count)
 registry_rows=$notesRegistry.Count
 registry_unique_source_ids=$notesIds.Count
 exact_id_overlap=$notesOverlap
 merged_missing_exact_source_id_by_kind=@($notesMissing|Group-Object kind|Select-Object Name,Count)
 source_errors=$notesSourceErrors
 quote_checks=$notesChecks
 nonmatched_rows=@($notesMissing|Select-Object id,kind,date,source_file,source_line,decision,superseded_by_stated,open_question)
 limits='Literal matches verify quotations only. Exact ID overlap is not semantic registry coverage. No source-currentness or exhaustiveness is implied.'
}
$notesSummary|ConvertTo-Json -Depth 20|Set-Content -LiteralPath (Join-Path $notesOut 'CEAROI_PHYS_LOG_notes-decision-check_v1.json') -Encoding utf8
[pscustomobject]$notesSummary|Select-Object merged_rows,merged_unique_ids,quoted_rows,source_files,quote_status_counts,registry_rows,registry_unique_source_ids,exact_id_overlap,source_errors|ConvertTo-Json -Depth 6 -Compress

