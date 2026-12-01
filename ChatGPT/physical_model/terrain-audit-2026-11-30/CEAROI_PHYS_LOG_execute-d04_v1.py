"""Execute only the six explicitly approved D04 duplicate removals."""
import ctypes
import hashlib
import json
import stat
import subprocess
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity


def main(a):
    assert declared.record()['declaration']['no_world_region']
    relative='ChatGPT/physical_model/terrain-audit-2026-11-30/CEAROI_PHYS_LOG_terrain-removal-proposal-d04_v1.json'
    raw=(a.root/relative).read_bytes()
    assert raw==subprocess.check_output(['git','show','HEAD:'+relative],cwd=a.root)
    proposal=json.loads(raw)
    approval=a.root/'ChatGPT/physical_model/terrain-audit-2026-11-30/CEAROI_PHYS_REF_final-audit-direction_v1.txt'
    assert approval.read_text(encoding='utf-8').splitlines()[2].startswith('removal approved, continue with focused and bounded audit, complete audit')
    boundary=Path('F:/LP-terrain/ChatGPT/world_model/evidence/tf111/export_r1/out').resolve()
    assert proposal['id']=='D04' and len(proposal['files'])==6
    kernel=ctypes.WinDLL('kernel32',use_last_error=True)
    kernel.CreateFileW.argtypes=[ctypes.c_wchar_p,ctypes.c_uint32,ctypes.c_uint32,ctypes.c_void_p,ctypes.c_uint32,ctypes.c_uint32,ctypes.c_void_p]
    kernel.CreateFileW.restype=ctypes.c_void_p
    kernel.CloseHandle.argtypes=[ctypes.c_void_p]
    for row in proposal['files']:
        target=Path(row['path'])
        assert target.resolve().is_relative_to(boundary) and not target.is_symlink()
        assert stat.S_ISREG(target.stat().st_mode)
        expected={k:row[k] for k in ('sha256','bytes')}
        assert file_identity(target)==expected
        kept=row['retained_identical_copy']
        assert file_identity(Path(kept['path']))==expected
        handle=kernel.CreateFileW(str(target),0x80000000,0,None,3,0,None)
        if handle in (None,ctypes.c_void_p(-1).value):
            raise OSError(ctypes.get_last_error(),'Exclusive read preflight refused; no removal started',str(target))
        assert kernel.CloseHandle(handle)
    for job in ('export_r1','export_r2'):
        owner=json.loads((boundary.parents[1]/(job+'_owner.result.json')).read_bytes())
        assert owner['accounting']['active_processes']==0
    result=dict(status='PREFLIGHT_PASSED',proposal_sha256=hashlib.sha256(raw).hexdigest(),
        approval=file_identity(approval),files=[],logical_bytes_removed=0,physical_reclamation='NOT_ATTRIBUTED')
    receipt=a.out/'D04-REMOVAL.json'
    for row in proposal['files']:
        assert file_identity(Path(row['path']))=={k:row[k] for k in ('sha256','bytes')}
        Path(row['path']).unlink()
        assert not Path(row['path']).exists()
        result['files'].append(row)
        result['logical_bytes_removed']+=row['bytes']
        receipt.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    result['status']='COMPLETE'
    receipt.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print('D04 complete:',result['logical_bytes_removed'],'logical bytes; six retained copies verified.')


if __name__=='__main__':dispatch(main)
