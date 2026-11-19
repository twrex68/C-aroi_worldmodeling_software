"""rl17: execute the one released real inland comparison through the existing adapter. No retry.

REUSE CHECK: il14/candidate.py. The adapter validates authority, code identities, inputs and the
execution scope again before the constructor; this worker adds the tested-input snapshot and host memory.
"""
import argparse,ctypes,hashlib,json,runpy,sys,time,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
read=lambda q:json.loads(q.read_text(encoding='utf-8-sig'))
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
try:
    snapshot=runpy.run_path(str(D.parent/'ri16/tests.py'))['snapshot']
    from world_model.district_carver import execute
    ok=read(D/'preflight_ok.json');preflight=read(a.root/ok['preflight']['path']);assert sha(a.root/ok['preflight']['path'])==ok['preflight']['sha256'] and preflight['passed']
    approval=read(D/'APPROVAL.json');request=read(a.root/approval['request']['path']);control=read(D/'CONTROL.json')
    profile=a.root/preflight['profile']['path'];assert sha(profile)==preflight['profile']['sha256']
    assert sha(a.root/approval['request']['path'])==approval['request']['sha256'] and approval['added_terrain_attempts']==1
    assert control['attempts_started']==1 and control['storage_released'] is True
    assert snapshot(a.root)==preflight['snapshot'],'Tested inputs changed since the whole-suite pass'
    class Memory(ctypes.Structure):
        _fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(k,ctypes.c_ulonglong) for k in
            ('total','available','page_total','page_available','virtual_total','virtual_available','extended')]
    mem=Memory();mem.length=ctypes.sizeof(mem)
    assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem)) and mem.available>=request['require_available_host_memory_bytes'],'Host memory below the required 24 GiB'
    (a.out/'ATTEMPT_STARTED.json').write_text(json.dumps(dict(attempt=23,profile=preflight['profile'],approval_sha256=sha(D/'APPROVAL.json'),
        seed=request['recipe']['seed'],available_physical_bytes=int(mem.available),automatic_retry=False),indent=2)+'\n',encoding='utf-8')
    start=time.perf_counter()
    def phase(name):
        with (a.out/'PUBLICATION_PROGRESS.jsonl').open('a',encoding='utf-8') as f:
            f.write(json.dumps(dict(phase=name,elapsed_seconds=time.perf_counter()-start))+'\n');f.flush()
    execute(profile,a.root,a.out,on_phase=phase)
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
