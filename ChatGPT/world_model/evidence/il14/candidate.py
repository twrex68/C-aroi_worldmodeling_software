"""Execute the sole approved full-frame candidate through the existing adapter."""
import argparse,ctypes,hashlib,json,runpy,time,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
try:
    from world_model.district_carver import execute
    runpy.run_path(str(D/'check_test_scope.py'))
    approval=read(D/'APPROVAL.json');preflight=read(D/'preflight_r1/out/PREFLIGHT.json')
    profile=a.root/preflight['profile']['path'];request=read(a.root/approval['request']['path'])
    assert preflight['passed'] and sha(profile)==preflight['profile']['sha256'] and approval['added_terrain_attempts']==1
    assert sha(a.root/approval['request']['path'])==approval['request']['sha256']
    for key in ('test_report','source_snapshot'):
        assert sha(a.root/preflight[key]['path'])==preflight[key]['sha256']
    class Memory(ctypes.Structure):
        _fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(k,ctypes.c_ulonglong) for k in
            ('total','available','page_total','page_available','virtual_total','virtual_available','extended')]
    mem=Memory();mem.length=ctypes.sizeof(mem)
    assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem)) and mem.available>=request['require_available_host_memory_bytes']
    claim=dict(attempt=20,profile=preflight['profile'],approval_sha256=sha(D/'APPROVAL.json'),seed=request['recipe']['seed'],
        available_physical_bytes=mem.available,automatic_retry=False)
    (a.out/'ATTEMPT_STARTED.json').write_text(json.dumps(claim,indent=2)+'\n',encoding='utf-8')
    start=time.perf_counter()
    def phase(name):
        with (a.out/'PUBLICATION_PROGRESS.jsonl').open('a',encoding='utf-8') as f:
            f.write(json.dumps(dict(phase=name,elapsed_seconds=time.perf_counter()-start))+'\n');f.flush()
    execute(profile,a.root,a.out,on_phase=phase)
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
