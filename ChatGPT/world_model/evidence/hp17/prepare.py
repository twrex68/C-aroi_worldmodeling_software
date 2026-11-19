"""Prepare a concrete unreleased attempt-23 package using existing interfaces.

README step 3. Reuse ri16 request/profile/control custody and no-generation
preflight checks. No approval is inferred or fabricated. The draft explicitly
fails the real execution authority gate. Expected 10-40 s, cap 600 s, 4 GiB.
"""
import argparse
import copy
import ctypes
import hashlib
import json
from pathlib import Path
import runpy
import shutil
import traceback
import numpy as np

p=argparse.ArgumentParser()
for k in ('root','work','out'):
    p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();d=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
item=lambda p:dict(path=p.relative_to(a.root).as_posix(),sha256=sha(p))
def save(p,v):
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,indent=2,allow_nan=False);f.write('\n')
try:
    from world_model.district_carver import REAL_NETWORK_FORM_CODE_PATHS,network_stage_budget,condition_targets,validate_real_arrays,execute
    from world_model.contracts import ContractError
    snapshot=runpy.run_path(str(d.parent/'ri16/tests.py'))['snapshot']
    tests=read(d/'tests_r2/out/TESTS.json')
    assert tests['passed'] and tests['skipped']==0 and snapshot(a.root)==tests['snapshot_after']==tests['snapshot_before']
    assert read(d/'fixture_r1/out/REPORT.json')['passed']
    old=read(d.parent/'ri16/REQUEST.json');request=copy.deepcopy(old)
    for key in ('profile','controls','interface_verification','terrain','support'):
        assert sha(a.root/old[key]['path'])==old[key]['sha256'],key
    assert read(d/'refresh_r1/out/REPORT.json')['registered_ranges_unchanged']
    request['scalar_measurements']=item(d/'refresh_r1/out/DESCRIPTORS.json')
    request['measurement_verification']=item(d/'refresh_r1/out/verification/REPORT.json')
    request['recipe']['connectivity']['form']='plains_feathered_graded_follow_level_v1'
    request['scope']='One unreleased attempt-23 inland comparison of the existing v151 level-channel form; not the full LP plate or accepted terrain.'
    request['recipe_notes'][-1]='Named form fixed in producer v151 under D-31; no terrain settings changed in hp17.'
    request['known_before_launch'] += [
        'Attempt 22 raised the high block substantially; the plains form does not supply its proper district module.',
        'Historical filled-source floor ranges and 0.65/1.5 calibration remain unvalidated.',
        'Local hypsometry is now report-only; it establishes neither valley spacing nor terrain acceptance.',
        'The registered relief target reflects tilted reference plains; the nearly level inland plain remains an open class decision.']
    request['pass_conditions']=[
        'Exact fixed heights, registered anchor, baseline and masks on independent saved readback.',
        'Every cell reaches a registered port by strict descent on raw saved heights; no construction-forest descent claim.',
        'Saved raise/lower limits obeyed and within the unchanged approved envelope.',
        'The four unchanged referee ranges reported on whole measurement support and plain/high-block subsets separately.',
        'Hypsometric curves and support counts reported on the plain beside the five retained references; no new threshold.',
        'One like-for-like review layout for author judgement; no automatic scientific acceptance.']
    request['requested_release']=dict(added_terrain_attempts=1,added_review_layouts=1,added_output_bytes=700000000,
        generation_memory_bytes=17179869184,generation_wall_ceiling_seconds=900,
        automatic_retries=0,expected_generation_seconds=[120,180])
    request['execution_authorized']=False
    assert network_stage_budget([4179,2839])=={k:request[k] for k in network_stage_budget([4179,2839])}
    request_path=a.out/'REQUEST.json';save(request_path,request)
    release_path=a.out/'RELEASE_REQUIRED.json'
    save(release_path,dict(schema='inland-50m-author-approval-v1',execution_authorized=False,
        added_terrain_attempts=0,author_verbatim=None,request=item(request_path),
        reason='README step 3 requires a specific real-attempt/layout/storage release; none has been given for attempt 23.'))
    prior=read(a.root/'ChatGPT/world_model/evidence/LP_R04_20261025/lp5012/prepare_r1/out/PROFILE.json')
    profile=dict(schema='district-carver-real-unit-v3',generation_id='level-channel-inland-attempt23-pending',world_id='cearoi',
        inputs=dict(terrain=request['terrain'],measurements=request['scalar_measurements'],verification=request['measurement_verification']),
        code={rel:sha(a.root/rel) for rel in REAL_NETWORK_FORM_CODE_PATHS},spacing_m=50.,height_datum=prior['height_datum'],
        metric_frame=request['metric_frame'],control_role='qualified_real_unit_controls',required_connections=[],
        authority=dict(request=item(request_path),approval=item(release_path)),**request['recipe'])
    profile_path=a.out/'DRAFT_PROFILE.json';save(profile_path,profile)
    # Establish the real guard's refusal, with no constructor or output directory.
    try:
        execute(profile_path,a.root,a.out/'must_not_generate')
    except ContractError as error:
        assert 'Explicit one-attempt author authority required' in str(error)
        refusal=str(error)
    else:
        raise AssertionError('Unreleased draft executed')
    assert not (a.out/'must_not_generate').exists()
    interface=read(a.root/request['profile']['path'])
    with np.load(a.root/request['terrain']['path'],allow_pickle=False) as f:arrays={k:f[k] for k in f.files}
    validate_real_arrays(arrays,a.root,request,interface)
    z=arrays['height_m'];fixed=arrays['authored_fixed']|arrays['context_fixed'];ports=arrays['outlets']
    assert z.shape==(4179,2839) and int(fixed.sum())==292993 and int(ports.sum())==4436
    assert float(z[1573,1156])==308.0863342285156
    targets,mixture=condition_targets(read(a.root/request['scalar_measurements']['path']),profile['seed'])
    frozen=read(d.parent/'bf14/baseline_r1/out/CONFIG.json')
    assert targets==frozen['targets'] and mixture['comparison_ranges']==frozen['ranges']
    class Memory(ctypes.Structure):
        _fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(k,ctypes.c_ulonglong) for k in
            ('total','available','page_total','page_available','virtual_total','virtual_available','extended')]
    mem=Memory();mem.length=ctypes.sizeof(mem);assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem))
    save(a.out/'PREFLIGHT.json',dict(passed=True,technical_preparation_only=True,execution_authorized=False,
        request=item(request_path),draft_profile=item(profile_path),tests=item(d/'tests_r2/out/TESTS.json'),tested_snapshot=tests['snapshot_after'],
        cells=int(z.size),fixed_cells=int(fixed.sum()),ports=int(ports.sum()),anchor_height_m=float(z[1573,1156]),
        targets=targets,registered_ranges=mixture['comparison_ranges'],registered_ranges_unchanged=True,
        host_available_bytes=int(mem.available),host_memory_sufficient=mem.available>=request['require_available_host_memory_bytes'],
        free_disk_bytes=shutil.disk_usage(a.root).free,authority_refusal_verified=refusal,
        real_constructor_called=False,terrain_attempts_used=22,terrain_attempts_allowed=22,
        review_layouts_used=198,review_layouts_allowed=158,
        remaining_actions=['Specific author release of one attempt, one review layout and 0.7 GB',
            'Bind that approval in fresh execution profile/control and recheck tested hashes and host resources before launch',
            'Execute once through existing adapter/owner, independently verify saved fields and render the one review layout']))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
