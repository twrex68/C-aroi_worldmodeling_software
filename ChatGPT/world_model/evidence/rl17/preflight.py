"""Bind released request to the already-passing current source set; no solve."""
import argparse,ctypes,hashlib,json,runpy,shutil,traceback
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
item=lambda p:dict(path=p.relative_to(a.root).as_posix(),sha256=sha(p))
try:
    from world_model.district_carver import validate_real_authority,validate_real_arrays
    hp=D.parent/'hp17';prepared=read(hp/'prepare_r1/out/PREFLIGHT.json')
    tests=read(hp/'tests_r2/out/TESTS.json');owner=read(hp/'tests_r2_owner.result.json')
    snapshot=runpy.run_path(str(D.parent/'ri16/tests.py'))['snapshot']
    assert tests['passed'] and tests['skipped']==0 and owner['exit_code']==0 and owner['accounting']['active_processes']==0
    assert snapshot(a.root)==prepared['tested_snapshot']==tests['snapshot_after']==tests['snapshot_before']
    approval=read(D/'APPROVAL.json');assert approval['execution_authorized'] and approval['attempt_number']==23
    assert sha(a.root/approval['request']['path'])==approval['request']['sha256']==prepared['request']['sha256']
    profile=read(hp/'prepare_r1/out/DRAFT_PROFILE.json')
    for rel,value in profile['code'].items():assert sha(a.root/rel)==value,rel
    profile['generation_id']='level-channel-inland-attempt23-20261117'
    profile['authority']=dict(request=approval['request'],approval=item(D/'APPROVAL.json'))
    request,interface,scope=validate_real_authority(profile,a.root)
    for value in profile['inputs'].values():assert sha(a.root/value['path'])==value['sha256']
    refs=read(a.root/profile['inputs']['measurements']['path'])
    for value in refs['code']+[refs['manifest'],refs['profile']]:assert sha(a.root/value['path'])==value['sha256']
    with np.load(a.root/request['terrain']['path'],allow_pickle=False) as f:arrays={k:f[k] for k in f.files}
    validate_real_arrays(arrays,a.root,request,interface)
    assert arrays['height_m'].size==11864181 and float(arrays['height_m'][1573,1156])==308.0863342285156
    class Memory(ctypes.Structure):
        _fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(k,ctypes.c_ulonglong) for k in
            ('total','available','page_total','page_available','virtual_total','virtual_available','extended')]
    mem=Memory();mem.length=ctypes.sizeof(mem);assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem))
    assert mem.available>=request['require_available_host_memory_bytes']
    assert shutil.disk_usage(a.root).free>=request['min_free_disk_bytes']
    (a.out/'PROFILE.json').write_text(json.dumps(profile,indent=2)+'\n',encoding='utf-8')
    report=dict(passed=True,profile=item(a.out/'PROFILE.json'),scope=scope,tests=item(hp/'tests_r2/out/TESTS.json'),
        snapshot=tests['snapshot_after'],available_physical_bytes=int(mem.available),real_constructor_called=False)
    (a.out/'PREFLIGHT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
