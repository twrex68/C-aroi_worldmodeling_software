$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
$taskEvidence='ChatGPT/world_model/evidence/'
$taskProfiles='ChatGPT/world_model/profiles/'
$taskTools='ChatGPT/model_update_review_20261009/tools/'
function Read-TaskJson([string]$Rel){return ([IO.File]::ReadAllText((Join-Path $taskRoot $Rel))|ConvertFrom-Json -AsHashtable -DateKind String)}
function Task-Ref([string]$Rel){$p=Join-Path $taskRoot $Rel;$f=Get-Item -LiteralPath $p;return [ordered]@{path=$Rel;bytes=$f.Length;sha256=(Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.ToLowerInvariant()}}
function Write-TaskJson([string]$Rel,$Value){$s=[IO.File]::Open((Join-Path $taskRoot $Rel),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None);$w=[IO.StreamWriter]::new($s,[Text.UTF8Encoding]::new($false));try{$w.Write(($Value|ConvertTo-Json -Depth 100));$w.Write("`n")}finally{$w.Dispose()}}
$taskFresh=@(& git -C $taskRoot -c core.quotepath=false ls-files --others --exclude-standard)
$taskFiles=[Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
$taskRelevantPrefixes=@($taskTools,$taskProfiles,$taskEvidence,'ChatGPT/world_model/__inputs__/')
foreach($p in $taskFresh){
    if($p -match '_(stdout|stderr)\.log$'){continue}
    if(@($taskRelevantPrefixes|Where-Object{$p.StartsWith($_,[StringComparison]::Ordinal)}).Count -gt 0){[void]$taskFiles.Add($p)}
}
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md','RUN_CONTROL.md','SARAL_INTEGRATION_AUDIT_2026-10-11.md')){[void]$taskFiles.Add('ChatGPT/world_model/'+$name)}
$taskRows=@()
foreach($p in @($taskFiles|Sort-Object)){
    if([IO.Path]::GetExtension($p).ToLowerInvariant() -in @('.npz','.npy','.bin','.png','.jpg','.jpeg')){throw 'Unexpected ordinary array asset in metadata inventory'}
    $taskRows+=Task-Ref $p
}
$taskInventory=$taskEvidence+'carrand_metadata_inventory_v2.json'
Write-TaskJson $taskInventory ([ordered]@{schema='carrand-metadata-inventory-v1';written_utc=[DateTime]::UtcNow.ToString('o');files=$taskRows;count=$taskRows.Count;scope='Current uncommitted Carrand tools/profiles/evidence/input snapshots plus six maintained documents. Mutable logs and unrelated source-index/consultation files excluded.'})
$taskCfg=Read-TaskJson ($taskProfiles+'carrand_small_region_007_full_c050_v2.json')
$taskDependencies=Read-TaskJson $taskCfg.inputs.provenance_dependencies.path
$taskSources=@{}
foreach($r in $taskDependencies.sources){$taskSources[$r.path]=$r}
foreach($name in @('diagnose_carrand_metadata_runtime_v1.py','prepare_carrand_metadata_diagnostic_v1.ps1','publish_carrand_small_growth_v2.py','prepare_carrand_metadata_delivery_v1.ps1','record_carrand_metadata_recovery_v1.ps1','run_carrand_small_growth_chain_v1.py','run_carrand_region121_growth_chain_v1.py','run_carrand_northern_growth_chain_v2.py')){$r=Task-Ref ($taskTools+$name);$taskSources[$r.path]=$r}
$taskDependencies.sources=@($taskSources.Keys|Sort-Object|ForEach-Object{$taskSources[$_]})
$taskStem='carrand_small_growth_delivery_v2'
Write-TaskJson ($taskProfiles+$taskStem+'_dependencies.json') $taskDependencies
$taskCfg.worker_module='publish_carrand_small_growth_v2';$taskCfg.worker_source=Task-Ref ($taskTools+'diagnose_carrand_metadata_runtime_v1.py')
$taskRuntimeProbe=$taskCfg.inputs.runtime_probe
$taskCfg.inputs=[ordered]@{runtime_probe=$taskRuntimeProbe;provenance_dependencies=(Task-Ref ($taskProfiles+$taskStem+'_dependencies.json'));incident=(Task-Ref ($taskEvidence+'carrand_small_delivery_native_fault_v1.json'));preservation=(Task-Ref ($taskEvidence+'carrand_data_preservation_v50.json'));metadata_inventory=(Task-Ref $taskInventory);held_contract=(Task-Ref ($taskProfiles+'carrand_system_contract_v101.json'))}
$taskCfg.inputs.current_contract=Task-Ref ($taskProfiles+'carrand_system_contract_v102.json')
$taskPriorReceipt=Read-TaskJson ($taskEvidence+'carrand_metadata_runtime_diagnostic_v1.json')
if(!$taskPriorReceipt.passed -or $taskPriorReceipt.accounting.active_processes -ne 0 -or $taskPriorReceipt.changed.Count){throw 'Prior diagnostic not passing and terminal'}
$taskCfg.inputs.prior_diagnostic=$taskPriorReceipt.result.control
$taskCfg.inputs.prior_diagnostic_receipt=Task-Ref ($taskEvidence+'carrand_metadata_runtime_diagnostic_v1.json')
$taskCfg.inputs.controller_start=Task-Ref ($taskEvidence+'carrand_small_growth_chain_v1/START.json')
$taskCfg.worker_source=Task-Ref ($taskTools+'publish_carrand_small_growth_v2.py')
$taskCfg.execution.phase='policy-check'
$taskCfg.execution.prerequisites=@([ordered]@{stage='metadata_runtime_diagnostic';receipt=$taskCfg.inputs.prior_diagnostic_receipt;control=$taskCfg.inputs.prior_diagnostic})
Write-TaskJson ($taskProfiles+$taskStem+'.json') $taskCfg
[ordered]@{profile=$taskProfiles+$taskStem+'.json';metadata_files=$taskRows.Count;diagnostic_only=$true;numerical_controllers_remain_held=$true}|ConvertTo-Json
