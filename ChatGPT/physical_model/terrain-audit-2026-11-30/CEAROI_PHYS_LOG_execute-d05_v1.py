"""Execute the approved D05 exact duplicate removal, with fresh identity checks."""
import ctypes
import hashlib
import json
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity


def main(a):
    assert declared.record()['declaration']['no_world_region']
    audit=a.root/'ChatGPT/physical_model/terrain-audit-2026-11-30'
    authority=audit/'CEAROI_PHYS_REF_cleanup-architecture-direction_v1.txt'
    assert '1. Remove and retire what you identified, incoporate the rest' in authority.read_text(encoding='utf-8')
    proposal_path=audit/'CEAROI_PHYS_LOG_terrain-removal-proposal-d05_v1.json'
    proposal=json.loads(proposal_path.read_bytes())
    assert proposal['id']=='D05' and len(proposal['files'])==len(proposal['retain'])==1
    row=proposal['files'][0];keep=proposal['retain'][0]
    target=Path(row['path']);retained=Path(keep['path'])
    expected={k:row[k] for k in ('sha256','bytes')}
    boundary=(a.root.parents[2]/'ChatGPT/world_model/evidence/il14/candidate_r1/out/journal/staging').resolve()
    assert target.resolve().is_relative_to(boundary) and not target.is_symlink()
    assert file_identity(target)==file_identity(retained)==expected
    owner=json.loads((boundary.parents[3]/'candidate_r1_owner.result.json').read_bytes())
    assert owner['accounting']['active_processes']==0
    kernel=ctypes.WinDLL('kernel32',use_last_error=True)
    kernel.CreateFileW.argtypes=[ctypes.c_wchar_p,ctypes.c_uint32,ctypes.c_uint32,ctypes.c_void_p,ctypes.c_uint32,ctypes.c_uint32,ctypes.c_void_p]
    kernel.CreateFileW.restype=ctypes.c_void_p;kernel.CloseHandle.argtypes=[ctypes.c_void_p]
    handle=kernel.CreateFileW(str(target),0x80000000,0,None,3,0,None)
    if handle in (None,ctypes.c_void_p(-1).value):raise OSError(ctypes.get_last_error(),'Active-use preflight refused',str(target))
    assert kernel.CloseHandle(handle)
    receipt=dict(status='PREFLIGHT_PASSED',authority=file_identity(authority),proposal=file_identity(proposal_path),
        removed=row,retained=keep,logical_bytes_removed=0,physical_reclamation='NOT_ATTRIBUTED')
    out=a.out/'D05-REMOVAL.json';out.write_text(json.dumps(receipt,indent=2)+'\n')
    assert file_identity(target)==expected
    target.unlink()
    assert not target.exists() and file_identity(retained)==expected
    receipt.update(status='COMPLETE',logical_bytes_removed=row['bytes'])
    out.write_text(json.dumps(receipt,indent=2)+'\n')
    print('Approved D05 complete:',row['bytes'],'logical bytes; identical retained blob verified.')


if __name__=='__main__':dispatch(main)
