"""Freeze the approved real profile and recheck retained controls without generation.

REUSE CHECK: rr14/preflight, prior real-unit profile and validate_real_authority/
validate_real_arrays. Reuse the all-cell feasibility evidence, with exact input
hashes; do not select a real field before the single authorized candidate.
"""
import argparse,ctypes,hashlib,json,runpy,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).parent
try:
    import numpy as np
    from world_model.district_carver import REAL_L2_BOUNDED_CODE_PATHS,validate_real_authority,validate_real_arrays,condition_targets
    read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
    def sha(path):
        h=hashlib.sha256()
        with path.open('rb') as f:
            for block in iter(lambda:f.read(4*1024**2),b''):h.update(block)
        return h.hexdigest()
    def item(path):return dict(path=path.relative_to(a.root).as_posix(),sha256=sha(path))
    approval=read(D/'APPROVAL.json');request_path=a.root/approval['request']['path'];request=read(request_path)
    assert sha(request_path)==approval['request']['sha256'] and approval['added_terrain_attempts']==1
    tests=read(D.parent/'ib14/checks_r1/out/TESTS.json');test_owner=read(D.parent/'ib14/checks_r1_owner.result.json')
    assert tests['passed'] and not tests['skipped'] and test_owner['exit_code']==0 and test_owner['accounting']['active_processes']==0
    runpy.run_path(str(D/'check_test_scope.py'))
    for rel,digest in request['expected_code'].items():assert sha(a.root/rel)==digest,rel
    for key in ('current_local_attestation','source_snapshot'):
        item0=request[key];assert sha(a.root/item0['path'])==item0['sha256']
    prior=read(a.root/'ChatGPT/world_model/evidence/LP_R04_20261025/lp5012/prepare_r1/out/PROFILE.json')
    profile=dict(schema='district-carver-real-unit-v2',generation_id='bounded-l2-inland-20261114-r1',world_id='cearoi',
        inputs=dict(terrain=request['terrain'],measurements=request['scalar_measurements'],verification=request['measurement_verification']),
        code={rel:sha(a.root/rel) for rel in REAL_L2_BOUNDED_CODE_PATHS},spacing_m=50.,height_datum=prior['height_datum'],
        metric_frame=request['metric_frame'],control_role='qualified_real_unit_controls',required_connections=[],
        authority=dict(request=approval['request'],approval=item(D/'APPROVAL.json')),**request['recipe'])
    assert profile['code']==request['expected_code']
    for row in profile['inputs'].values():assert sha(a.root/row['path'])==row['sha256']
    req,interface,scope=validate_real_authority(profile,a.root)
    measurements=read(a.root/request['scalar_measurements']['path'])
    for row in measurements['code']+[measurements['manifest'],measurements['profile']]:assert sha(a.root/row['path'])==row['sha256']
    targets,mixture=condition_targets(measurements,profile['seed'])
    with np.load(a.root/request['terrain']['path'],allow_pickle=False) as f:arrays={k:f[k] for k in f.files}
    validate_real_arrays(arrays,a.root,req,interface)
    z=arrays['height_m'];fixed=arrays['authored_fixed']|arrays['context_fixed'];ports=arrays['outlets']
    assert z.shape==(4179,2839) and z.dtype==np.float32 and int(fixed.sum())==292993 and int(ports.sum())==4436
    assert float(z[1573,1156])==308.0863342285156
    proof=read(a.root/'ChatGPT/world_model/evidence/fp13/graded_controls_r2/out/REPORT.json')
    assert proof['passed'] and proof['cells']==z.size and proof['baseline_raw_reachability_complete']
    assert all(row['nonempty_intervals']==z.size for row in proof['rows'])
    class Memory(ctypes.Structure):
        _fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(k,ctypes.c_ulonglong) for k in
            ('total','available','page_total','page_available','virtual_total','virtual_available','extended')]
    mem=Memory();mem.length=ctypes.sizeof(mem)
    assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem)) and mem.available>=request['require_available_host_memory_bytes']
    path=a.out/'PROFILE.json';path.write_text(json.dumps(profile,indent=2)+'\n',encoding='utf-8')
    report=dict(passed=True,profile=item(path),scope=scope,cells=z.size,fixed_cells=int(fixed.sum()),ports=int(ports.sum()),
        targets=targets,anchor_height_m=float(z[1573,1156]),available_physical_bytes=mem.available,
        fresh_tests_passed=tests['tests_run'],test_report=item(D.parent/'ib14/checks_r1/out/TESTS.json'),source_snapshot=item(D.parent/'ib14/TEST_INPUTS.json'),
        all_input_hashes_match=True,all_control_arrays_match=True,real_constructor_called=False,full_suite_rerun=False,
        full_lp_authorized=False,novelty_qualified=False,complete_sea_connection=False,
        unavailable_author_fields=interface['unavailable_author_fields'])
    (a.out/'PREFLIGHT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'ERROR.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
