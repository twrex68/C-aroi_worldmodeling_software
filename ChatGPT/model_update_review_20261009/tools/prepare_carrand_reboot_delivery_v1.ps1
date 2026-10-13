$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$taskE='ChatGPT/world_model/evidence/';$taskP='ChatGPT/world_model/profiles/';$taskT='ChatGPT/model_update_review_20261009/tools/'
function Read-TaskJson([string]$Rel){return ([IO.File]::ReadAllText((Join-Path $taskRoot $Rel))|ConvertFrom-Json -AsHashtable -DateKind String)}
function Task-Ref([string]$Rel){$p=Join-Path $taskRoot $Rel;return [ordered]@{path=$Rel;bytes=(Get-Item -LiteralPath $p).Length;sha256=(Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant()}}
function Write-TaskText([string]$Rel,[string]$Value){$p=Join-Path $taskRoot $Rel;if(Test-Path -LiteralPath $p){throw 'Fresh path required'};$s=[IO.File]::Open($p+'.pending',[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None);$w=[IO.StreamWriter]::new($s,[Text.UTF8Encoding]::new($false));try{$w.Write($Value);$w.Flush();$s.Flush($true)}finally{$w.Dispose()};[IO.File]::Move($p+'.pending',$p)}
function Write-TaskJson([string]$Rel,$Value){Write-TaskText $Rel (($Value|ConvertTo-Json -Depth 100)+"`n")}
$taskOriginal=[IO.File]::ReadAllText((Join-Path $taskRoot ($taskT+'diagnose_carrand_metadata_runtime_v1.py')))
$taskNew=$taskOriginal.Replace("    rows=[];assets=0;py_count=0;json_count=0","    rows=[];assets=0;py_count=0;json_count=0;forensic_checked=0`n    incident=load_json(bound(cfg['inputs']['interruption']))`n    damaged={v['identity']['path']:v['identity'] for v in incident['zero_filled_files']}`n    assert len(damaged)==3")
$taskNew=$taskNew.Replace("            if path.suffix=='.json':","            if value['path'] in damaged:`n                assert value==damaged[value['path']] and raw and not any(raw)`n                event('retained_zero_filled_setup_verified_without_JSON_interpretation',value)`n                forensic_checked+=1`n            elif path.suffix=='.json':")
$taskNew=$taskNew.Replace('    checks.update(all_catalogued_assets_exact=',"    checks.update(all_forensic_setup_exact=forensic_checked==len(damaged),all_catalogued_assets_exact=")
$taskNew=$taskNew.Replace("'CARRAND_METADATA_RUNTIME_DIAGNOSTIC_v1.json'","'CARRAND_METADATA_RUNTIME_DIAGNOSTIC_v2.json'")
$taskNew=$taskNew.Replace('        metadata_files=len(rows),json_files=json_count,python_sources=py_count,','        metadata_files=len(rows),json_files=json_count,python_sources=py_count,retained_malformed_setup_count=forensic_checked,')
if($taskNew -ceq $taskOriginal){throw 'Diagnostic source transformation failed'}
Write-TaskText ($taskT+'diagnose_carrand_metadata_runtime_v2.py') $taskNew
$taskFiles=[Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
foreach($p in @(& git -C $taskRoot -c core.quotepath=false ls-files --others --exclude-standard)){
    if($p -match '_(stdout|stderr)\.log$'){continue}
    if($p.StartsWith($taskT) -or $p.StartsWith($taskP) -or $p.StartsWith($taskE)){[void]$taskFiles.Add($p)}
}
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md','RUN_CONTROL.md','SARAL_INTEGRATION_AUDIT_2026-10-11.md')){[void]$taskFiles.Add('ChatGPT/world_model/'+$name)}
$taskRows=@($taskFiles|Sort-Object|ForEach-Object{Task-Ref $_});$taskInventory=$taskE+'carrand_reboot_metadata_inventory_v1.json'
Write-TaskJson $taskInventory ([ordered]@{schema='carrand-metadata-inventory-v2';written_utc=[DateTime]::UtcNow.ToString('o');files=$taskRows;count=$taskRows.Count;scope='Fresh Carrand records and six maintained documents. Includes the three exactly identified zero-filled setup files as malformed forensic bytes; these are hashed and never parsed or promoted as valid JSON. Excludes unrelated files and mutable logs.'})
$taskCfg=Read-TaskJson ($taskP+'carrand_reboot_recovery_v1.json');$taskDeps=Read-TaskJson $taskCfg.inputs.provenance_dependencies.path;$taskSources=@{}
foreach($r in $taskDeps.sources){$taskSources[$r.path]=$r}
foreach($name in @('diagnose_carrand_metadata_runtime_v1.py','diagnose_carrand_metadata_runtime_v2.py','prepare_carrand_reboot_delivery_v1.ps1','record_carrand_reboot_recovery_v1.ps1')){$r=Task-Ref ($taskT+$name);$taskSources[$r.path]=$r}
$taskDeps.sources=@($taskSources.Keys|Sort-Object|ForEach-Object{$taskSources[$_]});$taskStem='carrand_reboot_delivery_v1'
Write-TaskJson ($taskP+$taskStem+'_dependencies.json') $taskDeps
$taskCfg.worker_module='diagnose_carrand_metadata_runtime_v2';$taskCfg.worker_source=Task-Ref ($taskT+'diagnose_carrand_metadata_runtime_v2.py')
$taskProof=Read-TaskJson ($taskE+'carrand_reboot_recovery_v1.json')
$taskCfg.inputs=[ordered]@{runtime_probe=$taskCfg.inputs.runtime_probe;provenance_dependencies=(Task-Ref ($taskP+$taskStem+'_dependencies.json'));preservation=(Task-Ref ($taskE+'carrand_data_preservation_v53.json'));metadata_inventory=(Task-Ref $taskInventory);held_contract=(Task-Ref ($taskP+'carrand_system_contract_v101.json'));current_contract=(Task-Ref ($taskP+'carrand_system_contract_v106.json'));verification=$taskProof.result.control;controller_start=(Task-Ref ($taskE+'carrand_continuation_chain_v2/START.json'));controller_launch=(Task-Ref ($taskE+'carrand_continuation_chain_v2_launch.json'));interruption=(Task-Ref ($taskE+'carrand_controller_interruption_v2.json'))}
Write-TaskJson ($taskP+$taskStem+'.json') $taskCfg
[ordered]@{profile=$taskP+$taskStem+'.json';metadata_files=$taskRows.Count;forensic_malformed_files=3}|ConvertTo-Json
