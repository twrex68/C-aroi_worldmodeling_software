$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
$taskE='ChatGPT/world_model/evidence/';$taskP='ChatGPT/world_model/profiles/';$taskT='ChatGPT/model_update_review_20261009/tools/'
function Read-TaskJson([string]$Rel){return ([IO.File]::ReadAllText((Join-Path $taskRoot $Rel))|ConvertFrom-Json -AsHashtable -DateKind String)}
function Task-Ref([string]$Rel){$p=Join-Path $taskRoot $Rel;$f=Get-Item -LiteralPath $p;return [ordered]@{path=$Rel;bytes=$f.Length;sha256=(Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.ToLowerInvariant()}}
function Write-TaskJson([string]$Rel,$Value){$s=[IO.File]::Open((Join-Path $taskRoot $Rel),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None);$w=[IO.StreamWriter]::new($s,[Text.UTF8Encoding]::new($false));try{$w.Write(($Value|ConvertTo-Json -Depth 100));$w.Write("`n")}finally{$w.Dispose()}}
$taskFiles=[Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
foreach($p in @(& git -C $taskRoot -c core.quotepath=false ls-files --others --exclude-standard)){
    if($p -match '_(stdout|stderr)\.log$'){continue}
    if($p.StartsWith($taskT) -or $p.StartsWith($taskP) -or $p.StartsWith($taskE)){[void]$taskFiles.Add($p)}
}
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md','RUN_CONTROL.md','SARAL_INTEGRATION_AUDIT_2026-10-11.md')){[void]$taskFiles.Add('ChatGPT/world_model/'+$name)}
$taskRows=@($taskFiles|Sort-Object|ForEach-Object{Task-Ref $_})
$taskInventory=$taskE+'carrand_membership_metadata_inventory_v1.json'
Write-TaskJson $taskInventory ([ordered]@{schema='carrand-metadata-inventory-v1';written_utc=[DateTime]::UtcNow.ToString('o');files=$taskRows;count=$taskRows.Count;scope='Fresh Carrand files and six maintained documents at the held Region16 boundary; excludes unrelated files and mutable logs.'})
$taskCfg=Read-TaskJson ($taskP+'carrand_prepared_fit_membership_verified_v1.json')
$taskDependencies=Read-TaskJson $taskCfg.inputs.provenance_dependencies.path;$taskSources=@{}
foreach($r in $taskDependencies.sources){$taskSources[$r.path]=$r}
foreach($name in @('publish_carrand_prepared_membership_v1.py','prepare_carrand_membership_delivery_v1.ps1','record_carrand_prepared_membership_v1.ps1','diagnose_carrand_metadata_runtime_v1.py','run_carrand_small_growth_chain_v1.py','run_carrand_region121_growth_chain_v1.py','run_carrand_northern_growth_chain_v2.py')){$r=Task-Ref ($taskT+$name);$taskSources[$r.path]=$r}
$taskDependencies.sources=@($taskSources.Keys|Sort-Object|ForEach-Object{$taskSources[$_]})
$taskStem='carrand_prepared_membership_delivery_v1'
Write-TaskJson ($taskP+$taskStem+'_dependencies.json') $taskDependencies
$taskCfg.worker_module='publish_carrand_prepared_membership_v1';$taskCfg.worker_source=Task-Ref ($taskT+'publish_carrand_prepared_membership_v1.py')
$taskProof=Read-TaskJson ($taskE+'carrand_prepared_fit_membership_verified_v1.json')
$taskCfg.inputs=[ordered]@{runtime_probe=$taskCfg.inputs.runtime_probe;provenance_dependencies=(Task-Ref ($taskP+$taskStem+'_dependencies.json'));preservation=(Task-Ref ($taskE+'carrand_data_preservation_v51.json'));metadata_inventory=(Task-Ref $taskInventory);held_contract=(Task-Ref ($taskP+'carrand_system_contract_v101.json'));current_contract=(Task-Ref ($taskP+'carrand_system_contract_v103.json'));verification=$taskProof.result.control;boundary_hold=(Task-Ref ($taskE+'carrand_small_growth_chain_v1/HOLD_carrand_prepared_membership_v1.json'));boundary_ack=(Task-Ref ($taskE+'carrand_small_growth_chain_v1/ACK_carrand_prepared_membership_v1.json'))}
$taskCfg.execution.phase='policy-check';$taskCfg.execution.prerequisites=@()
Write-TaskJson ($taskP+$taskStem+'.json') $taskCfg
[ordered]@{profile=$taskP+$taskStem+'.json';metadata_files=$taskRows.Count;child_held_at_region=16}|ConvertTo-Json
