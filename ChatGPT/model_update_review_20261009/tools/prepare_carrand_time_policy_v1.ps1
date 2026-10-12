$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
$encoding=[Text.UTF8Encoding]::new($false)
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json -AsHashtable}
function Write-New($p,$v){$s=[IO.File]::Open((Join-Path $taskRoot $p),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,$encoding);try{$w.Write(($v|ConvertTo-Json -Depth 100))}finally{$w.Dispose()}}
function Write-TextNew($p,$v){$s=[IO.File]::Open((Join-Path $taskRoot $p),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,$encoding);try{$w.Write($v)}finally{$w.Dispose()}}
$p='ChatGPT/world_model/profiles/';$t='ChatGPT/model_update_review_20261009/tools/'
$old=Read-Json ($p+'carrand_northern_execution_policy_v2.json')
$limits=$old.limits.Clone();$limits.wall_seconds=600;$limits.output_bytes=268435456
$approval=@{
 schema='carrand-northern-execution-approval-v3';date='2026-10-12';approved=$true;scope_id=$old.scope_id
 author_reply='update time limit'
 responds_to_proposal=(Ref ($p+'carrand_northern_step_time_proposal_v1.json'))
 previous_scoped_policy=(Ref ($p+'carrand_northern_execution_policy_v2.json'))
 resource_ceiling_approval=(Ref ($p+'carrand_northern_execution_approval_v2.json'))
 delayed_output_approval=@{
  question_item_id='["request_user_input_async","call_f2fa43f1b2084d59b6a22b81e7cc2d05",0]'
  answer='Approve 8 GiB / 256 MiB pilots (Recommended)'
  proposal=(Ref ($p+'carrand_northern_resampled_policy_proposal_v1.json'))
  interpretation='Delayed answer to the older proposal supplies 256 MiB output permission. Preserve the separately stated maximum of four cores and 12 decimal GB. The subsequent update time limit instruction approves the concrete 600-second proposal.'
 }
 approved_limits=$limits;scope=$old.scope;ordinary_policy_unchanged=$true;geography_approval=$false;world_rollout_authorized=$false
}
Write-New ($p+'carrand_northern_execution_approval_v3.json') $approval
$policy=$old.Clone();$policy.schema='bounded-host-scoped-policy-v3';$policy.approval=Ref ($p+'carrand_northern_execution_approval_v3.json');$policy.limits=$limits
Write-New ($p+'carrand_northern_execution_policy_v3.json') $policy
$source=[IO.File]::ReadAllText((Join-Path $taskRoot ($t+'launch_carrand_scoped_worker_v3.py')))
$source=$source.Replace('Author''s four-core / 12 GB northern pilot ceiling; immutable policy binding.','Author-approved ten-minute, four-core / 12 GB / 256 MiB northern pilots.')
$source=$source.Replace("AUTHOR_REPLY = 'Max memory allocation can be as high as 4 cores and 12 gb mem'","AUTHOR_REPLY = 'update time limit'")
$start=$source.IndexOf('    expected = dict(original[')
$end=$source.IndexOf('    if policy[''limits''] != expected',$start)
if($start -lt 0 -or $end -lt 0){throw 'Launcher replacement anchor missing'}
$replacement=@'
    ceiling_path = bound(approval['resource_ceiling_approval'])
    ceiling = load_json(ceiling_path)
    output = approval['delayed_output_approval']
    output_proposal_path = bound(output['proposal'])
    if ceiling['author_reply'] != 'Max memory allocation can be as high as 4 cores and 12 gb mem':
        raise ValueError('CPU/RAM ceiling direction differs')
    if output['answer'] != 'Approve 8 GiB / 256 MiB pilots (Recommended)':
        raise ValueError('Output approval differs')
    proposal = load_json(proposal_path)
    if proposal['requested_limits']['wall_seconds'] != 600:
        raise ValueError('Time proposal differs')
    expected = dict(original['limits'], memory_bytes=12_000_000_000,
                    cpu_count=4, output_bytes=268435456, wall_seconds=600)
    if previous['limits'] != dict(expected, output_bytes=134217728, wall_seconds=120):
        raise ValueError('Previous policy differs')
'@
$source=$source.Substring(0,$start)+$replacement+"`n"+$source.Substring($end)
$source=$source.Replace('extra = [approval_path, original_path, previous_path, proposal_path]','extra = [approval_path, original_path, previous_path, proposal_path, ceiling_path, output_proposal_path]')
Write-TextNew ($t+'launch_carrand_scoped_worker_v4.py') $source
$cfg=Read-Json ($p+'carrand_northern_growth_step_v1.json')
$cfg.execution.policy=Ref ($p+'carrand_northern_execution_policy_v3.json')
# Reuse exactly the original worker, signature and input dependencies. Only execution limits change.
Write-New ($p+'carrand_northern_growth_step_v2.json') $cfg
Write-Output 'Recorded author approval; fresh ten-minute pilot configured with unchanged numerical inputs and worker.'
