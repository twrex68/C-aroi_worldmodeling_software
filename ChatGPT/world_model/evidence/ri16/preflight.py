"""ri16 preflight: freeze the approved real profile and recheck the retained controls. No constructor call.

REUSE CHECK: il14/preflight.py (authority, array custody, host memory), with the real-unit v3 schema.
Read-only facts about the controls that bear on the constructor are reported, none is changed.
"""
import argparse,ctypes,hashlib,json,sys,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
try:
    import numpy as np
    from tests import snapshot
    from world_model.district_carver import REAL_NETWORK_FORM_CODE_PATHS,validate_real_authority,validate_real_arrays,condition_targets
    read=lambda q:json.loads(q.read_text(encoding='utf-8-sig'))
    def sha(path):
        with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
    item=lambda path:dict(path=path.relative_to(a.root).as_posix(),sha256=sha(path))
    approval=read(D/'APPROVAL_2.json');request_path=a.root/approval['request']['path'];request=read(request_path)
    assert sha(request_path)==approval['request']['sha256'] and approval['added_terrain_attempts']==1 and approval['execution_authorized'] is True
    tests=read(D/'tests_r2/out/TESTS.json');owner=read(D/'tests_r2_owner.result.json')
    assert tests['passed'] and tests['whole_suite'] and tests['skipped']==0 and owner['exit_code']==0 and owner['accounting']['active_processes']==0
    now=snapshot(a.root);assert now==tests['snapshot_after'],'Tested inputs changed since the whole-suite pass'
    prior=read(a.root/'ChatGPT/world_model/evidence/LP_R04_20261025/lp5012/prepare_r1/out/PROFILE.json')
    profile=dict(schema='district-carver-real-unit-v3',generation_id='plains-follow-inland-20261116-r2',world_id='cearoi',
        inputs=dict(terrain=request['terrain'],measurements=request['scalar_measurements'],verification=request['measurement_verification']),
        code={rel:sha(a.root/rel) for rel in REAL_NETWORK_FORM_CODE_PATHS},spacing_m=50.,height_datum=prior['height_datum'],
        metric_frame=request['metric_frame'],control_role='qualified_real_unit_controls',required_connections=[],
        authority=dict(request=approval['request'],approval=item(D/'APPROVAL_2.json')),**request['recipe'])
    for row in profile['inputs'].values():assert sha(a.root/row['path'])==row['sha256']
    req,interface,scope=validate_real_authority(profile,a.root)
    measurements=read(a.root/request['scalar_measurements']['path'])
    for row in measurements['code']+[measurements['manifest'],measurements['profile']]:assert sha(a.root/row['path'])==row['sha256']
    targets,mixture=condition_targets(measurements,profile['seed'])
    assert abs(profile['connectivity']['max_lower_m']-1.55*targets['relief_1km_mw_m'])<1e-9,'Lower limit is not 1.55 times the conditioned relief target'
    with np.load(a.root/request['terrain']['path'],allow_pickle=False) as f:arrays={k:f[k] for k in f.files}
    validate_real_arrays(arrays,a.root,req,interface)
    z=arrays['height_m'];authored=arrays['authored_fixed'];context=arrays['context_fixed'];fixed=authored|context;ports=arrays['outlets']
    assert z.shape==(4179,2839) and z.dtype==np.float32 and int(fixed.sum())==292993 and int(ports.sum())==4436
    assert float(z[1573,1156])==308.0863342285156 and np.isfinite(z).all()
    only=authored&~context;cells=np.argwhere(only);anchor=float(z[1573,1156])
    boundary=np.zeros(z.shape,bool);boundary[[0,-1],:]=True;boundary[:,[0,-1]]=True
    facts=dict(authored_cells=int(authored.sum()),authored_not_context=int(only.sum()),authored_not_context_cells=cells[:8].tolist(),
        anchor_is_authored=bool(authored[1573,1156]),context_cells=int(context.sum()),boundary_all_fixed=bool(fixed[boundary].all()),
        ports_on_boundary=bool(not (ports&~boundary).any()),ports_fixed=bool(fixed[ports].all()),
        fixed_cells_below_anchor=int((fixed&(z<anchor)).sum()),lowest_fixed_m=float(z[fixed].min()),highest_fixed_m=float(z[fixed].max()),
        coarse_min_m=float(z.min()),coarse_max_m=float(z.max()),coarse_step_p99_m=float(np.quantile(np.abs(np.diff(z.astype(float),axis=0)),.99)),
        coarse_step_max_m=float(max(np.abs(np.diff(z.astype(float),axis=0)).max(),np.abs(np.diff(z.astype(float),axis=1)).max())))
    assert facts['boundary_all_fixed'] and facts['ports_on_boundary'] and facts['ports_fixed'] and facts['fixed_cells_below_anchor']>0
    class Memory(ctypes.Structure):
        _fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(k,ctypes.c_ulonglong) for k in
            ('total','available','page_total','page_available','virtual_total','virtual_available','extended')]
    mem=Memory();mem.length=ctypes.sizeof(mem);assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem))
    path=a.out/'PROFILE.json';path.write_text(json.dumps(profile,indent=2)+'\n',encoding='utf-8')
    report=dict(passed=True,profile=item(path),scope=scope,cells=int(z.size),fixed_cells=int(fixed.sum()),ports=int(ports.sum()),targets=targets,
        raise_limit_m=profile['connectivity']['raise_relief_factor']*targets['relief_1km_mw_m'],lower_limit_m=profile['connectivity']['max_lower_m'],
        anchor_height_m=anchor,control_facts=facts,available_physical_bytes=int(mem.available),host_memory_sufficient=bool(mem.available>=request['require_available_host_memory_bytes']),
        tests=dict(passed=tests['tests'],skipped=tests['skipped'],report=item(D/'tests_r2/out/TESTS.json'),snapshot=now),
        real_constructor_called=False,unavailable_author_fields=interface['unavailable_author_fields'],complete_sea_connection=False,scientific_acceptance=False)
    (a.out/'PREFLIGHT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
