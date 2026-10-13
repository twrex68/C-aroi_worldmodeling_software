param(
    [Parameter(Mandatory=$true)][string]$Stem,
    [Parameter(Mandatory=$true)][string]$BaseProfile,
    [Parameter(Mandatory=$true)][int]$ContractVersion,
    [Parameter(Mandatory=$true)][int]$CatalogueVersion,
    [Parameter(Mandatory=$true)][string]$VerificationStem,
    [Parameter(Mandatory=$true)][string]$HoldName
)
$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$taskE='ChatGPT/world_model/evidence/';$taskP='ChatGPT/world_model/profiles/';$taskT='ChatGPT/model_update_review_20261009/tools/'
foreach($value in @($Stem,$VerificationStem,$HoldName)){if($value -notmatch '^[a-z0-9_]+$'){throw 'Invalid record name'}}
function Read-TaskJson([string]$Rel){return ([IO.File]::ReadAllText((Join-Path $taskRoot $Rel))|ConvertFrom-Json -AsHashtable -DateKind String)}
function Task-Ref([string]$Rel){$p=Join-Path $taskRoot $Rel;return [ordered]@{path=$Rel;bytes=(Get-Item -LiteralPath $p).Length;sha256=(Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant()}}
function Write-TaskJson([string]$Rel,$Value){$p=Join-Path $taskRoot $Rel;if(Test-Path -LiteralPath $p){throw 'Fresh path required'};$s=[IO.File]::Open($p+'.pending',[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None);$w=[IO.StreamWriter]::new($s,[Text.UTF8Encoding]::new($false));try{$w.Write(($Value|ConvertTo-Json -Depth 100));$w.Write("`n");$w.Flush();$s.Flush($true)}finally{$w.Dispose()};[IO.File]::Move($p+'.pending',$p)}
$taskChain=$taskE+'carrand_continuation_chain_v2/'
$taskLaunch=Read-TaskJson ($taskE+'carrand_continuation_chain_v2_launch.json');$taskAck=Read-TaskJson ($taskChain+'ACK_'+$HoldName+'.json')
if((Get-Process -Id $taskLaunch.controller_pid).StartTime.ToUniversalTime().ToFileTimeUtc() -ne $taskLaunch.creation_filetime -or $taskAck.worker_active -or $taskAck.controller_pid -ne $taskLaunch.controller_pid){throw 'Expected live held controller'}
if(Test-Path -LiteralPath (Join-Path $taskRoot ($taskChain+'RELEASE_'+$HoldName+'.json'))){throw 'Hold already released'}
$taskFiles=[Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
foreach($p in @(& git -C $taskRoot -c core.quotepath=false ls-files --others --exclude-standard)){
    if($p -match '_(stdout|stderr)\.log$'){continue}
    if($p.StartsWith($taskT) -or $p.StartsWith($taskP) -or $p.StartsWith($taskE)){[void]$taskFiles.Add($p)}
}
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md','RUN_CONTROL.md','SARAL_INTEGRATION_AUDIT_2026-10-11.md')){[void]$taskFiles.Add('ChatGPT/world_model/'+$name)}
# Known malformed setup remains hashed even after its forensic record was committed.
$taskIncident=Read-TaskJson ($taskE+'carrand_controller_interruption_v2.json')
foreach($r in $taskIncident.zero_filled_files){[void]$taskFiles.Add($r.identity.path)}
$taskRows=@($taskFiles|Sort-Object|ForEach-Object{Task-Ref $_});$taskInventory=$taskE+$Stem+'_inventory.json'
Write-TaskJson $taskInventory ([ordered]@{schema='carrand-held-delivery-inventory-v1';written_utc=[DateTime]::UtcNow.ToString('o');files=$taskRows;count=$taskRows.Count;scope='Fresh Carrand records and six maintained documents at the acknowledged boundary. Three known malformed setup files remain forensic bytes, never valid JSON. Unrelated files and mutable logs excluded.'})
$taskCfg=Read-TaskJson $BaseProfile;$taskDeps=Read-TaskJson $taskCfg.inputs.provenance_dependencies.path;$taskSources=@{}
foreach($r in $taskDeps.sources){$taskSources[$r.path]=$r}
foreach($p in @($taskT+'diagnose_carrand_metadata_runtime_v1.py';$taskT+'diagnose_carrand_metadata_runtime_v2.py';$taskT+'prepare_carrand_held_delivery_v1.ps1')){$r=Task-Ref $p;$taskSources[$r.path]=$r}
$taskDeps.sources=@($taskSources.Keys|Sort-Object|ForEach-Object{$taskSources[$_]});Write-TaskJson ($taskP+$Stem+'_dependencies.json') $taskDeps
$taskProof=Read-TaskJson ($taskE+$VerificationStem+'.json')
if(!$taskProof.passed -or $taskProof.changed.Count -or $taskProof.accounting.active_processes -ne 0){throw 'Verification not passed and terminal'}
$taskCfg.worker_module='diagnose_carrand_metadata_runtime_v2';$taskCfg.worker_source=Task-Ref ($taskT+'diagnose_carrand_metadata_runtime_v2.py')
$taskCfg.inputs=[ordered]@{runtime_probe=$taskCfg.inputs.runtime_probe;provenance_dependencies=(Task-Ref ($taskP+$Stem+'_dependencies.json'));preservation=(Task-Ref ($taskE+'carrand_data_preservation_v'+$CatalogueVersion+'.json'));metadata_inventory=(Task-Ref $taskInventory);held_contract=(Task-Ref ($taskP+'carrand_system_contract_v101.json'));current_contract=(Task-Ref ($taskP+'carrand_system_contract_v'+$ContractVersion+'.json'));verification=$taskProof.result.control;boundary_ack=(Task-Ref ($taskChain+'ACK_'+$HoldName+'.json'));boundary_hold=(Task-Ref ($taskChain+'HOLD_'+$HoldName+'.json'));controller_start=(Task-Ref ($taskChain+'START.json'));controller_launch=(Task-Ref ($taskE+'carrand_continuation_chain_v2_launch.json'));interruption=(Task-Ref ($taskE+'carrand_controller_interruption_v2.json'))}
$taskCfg.execution.phase='policy-check';$taskCfg.execution.prerequisites=@()
Write-TaskJson ($taskP+$Stem+'.json') $taskCfg
[ordered]@{profile=$taskP+$Stem+'.json';metadata_files=$taskRows.Count;held_before=$taskAck.next_task}|ConvertTo-Json -Depth 6
