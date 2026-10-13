"""Record a setup-only fatal incident and stage one explicit diagnostic."""
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import shutil

ROOT=Path(__file__).resolve().parents[3]


def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def ref(p):
    p=Path(p);q=p if p.is_absolute() else ROOT/p
    return dict(path=str(p).replace('\\','/'),bytes=q.stat().st_size,sha256=hashlib.file_digest(q.open('rb'),'sha256').hexdigest())
def save(p,value):
    with (ROOT/p).open('x',encoding='utf-8') as f:json.dump(value,f,ensure_ascii=False,indent=2)


def main():
    p='ChatGPT/world_model/profiles/';e='ChatGPT/world_model/evidence/';t='ChatGPT/model_update_review_20261009/tools/'
    partials=list((ROOT/p).glob('carrand_fit_region_143_context_part_*'))
    assert len(partials)==1 and partials[0].name=='carrand_fit_region_143_context_part_01_v1_dependencies.json' and partials[0].stat().st_size==0
    assert not list((ROOT/e).glob('carrand_fit_region_143_context_part_*'))
    last=read(e+'carrand_northern_segment_023_v1.json');assert last['passed'] and last['accounting']['active_processes']==0
    hold=read(e+'carrand_chain_hold_region143_preparation_v1.json');assert hold['applied'] and not (ROOT/(e+'carrand_chain_hold_region143_preparation_v1_resumed.json')).exists()
    incident=e+'carrand_region143_profile_setup_native_fault_v1.json'
    save(incident,dict(schema='carrand-powershell-profile-setup-native-fault-v1',written_utc=datetime.now(timezone.utc).isoformat(),
        observed_exit_code=-1073741819,exception='0xC0000005',tool_chunk='554f77',
        trace_excerpt=['System.Reflection.Emit.DynamicMethod.CreateDelegate(System.Type, System.Object)',
                       'System.Linq.Expressions.Expression`1.Compile()',
                       'System.Runtime.CompilerServices.CallSiteBinder.BindCore',
                       'System.Dynamic.UpdateDelegates.UpdateAndExecute2',
                       'System.Management.Automation.Interpreter.DynamicInstruction`3.Run'],
        trace_standing='Selected frames transcribed from the fatal tool output; not a complete crash dump. Read-only recent Windows Application event query found no matching entry.',
        phase='PowerShell copied a fresh context runner and created an empty dependency manifest before aborting. No runnable context profile or worker was created.',
        script_created=ref(t+'run_carrand_fit_region143_context_exports_v1.ps1'),
        profile_preparer=ref(t+'prepare_carrand_fit_region_context_part_v2.ps1'),
        latest_numeric_receipt=ref(e+'carrand_northern_segment_023_v1.json'),
        support_receipt=ref(e+'carrand_fit_region_143_preparation_support_v2.json'),
        held_controller=ref(e+'carrand_chain_hold_region143_preparation_v1.json'),
        empty_dependency_manifest=ref(partials[0].relative_to(ROOT)),runnable_context_profiles_created=0,context_workers_started=0,active_carrand_numerical_processes_observed=0,
        observation_correction='Initial mixed-format PowerShell listing obscured the empty dependency file. The first incident-preparer guard refused that assumption before writing anything; a fresh explicit listing identified the zero-byte manifest. Both the file and refused helper are retained.',
        root_cause_established=False,automatic_retry=False,
        scope='Numerical launches stopped after the setup-shell access violation. Preserve all saved outputs. Assess one explicit bounded PowerShell fixture, then use a versioned stdlib-only Python profile builder; installed runtimes, numerical workers and limits remain unchanged.'))
    cfg=read(p+'carrand_fit_region_143_preparation_support_v2.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
    module='diagnose_carrand_profile_setup_v1';name='carrand_region143_setup_diagnostic_v1'
    deps['sources'].append(ref(t+module+'.py'));deps['sources']=list({r['path']:r for r in deps['sources']}.values())
    save(p+name+'_dependencies.json',deps)
    cfg['worker_module']=module;cfg['worker_source']=ref(t+module+'.py');cfg['execution']['phase']='policy-check'
    cfg['inputs'].update(incident=ref(incident),setup_probe=ref(t+'probe_carrand_profile_setup_v1.ps1'),
        powershell_runtime=ref(shutil.which('pwsh')),provenance_dependencies=ref(p+name+'_dependencies.json'))
    save(p+name+'.json',cfg)
    print(json.dumps(dict(incident=incident,diagnostic_profile=p+name+'.json',numerical_batch_launched=False)))


if __name__=='__main__':main()
