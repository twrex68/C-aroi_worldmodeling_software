"""Remove only approved D03 after exact retained-state and source checks."""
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
    relative='ChatGPT/physical_model/terrain-audit-2026-11-30/CEAROI_PHYS_LOG_terrain-removal-proposal-d03_v1.json'
    raw=(a.root/relative).read_bytes()
    assert raw==subprocess.check_output(['git','show','HEAD:'+relative],cwd=a.root)
    proposal=json.loads(raw)
    registry=json.loads((a.root/'ChatGPT/world_model/obligations/REGISTRY.json').read_bytes())
    approval=next(r for r in registry['obligations'] if r['obligation_id']=='OBL-20261130-APPROVED-D03-REGISTRY-FIX')
    assert approval['approved_sets']==['D03'] and approval['status']=='CURRENT'
    assert approval['approved_manifest_sha256']==hashlib.sha256(raw).hexdigest()
    assert (a.root/approval['source_file']).read_text(encoding='utf-8').splitlines()[1]==approval['author_verbatim']
    target=Path('F:/LP-terrain/ChatGPT/world_model/evidence/nh119/canyon_r5/out/phase-2.npz')
    assert len(proposal['files'])==1 and Path(proposal['files'][0]['path'])==target
    assert target.resolve()==target and not target.is_symlink()
    assert stat.S_ISREG(target.stat().st_mode)
    expected={k:proposal['files'][0][k] for k in ('sha256','bytes')}
    assert file_identity(target)==expected
    retained=proposal['retain'][0]
    restart=Path(retained['path'])
    assert restart==target.with_name('restart.npz') and file_identity(restart)=={k:retained[k] for k in ('sha256','bytes')}
    build=json.loads(target.with_name('BUILD.json').read_bytes())
    assert target.with_name('HISTORY.json').is_file()
    for name,identity in build['sources'].items():
        assert file_identity(target.parent/'SOURCE'/Path(name).name)==identity
    for name in ('phase-0.npz','phase-1.npz'):
        assert target.with_name(name).is_file()
    owner=json.loads((target.parents[2]/'canyon_r5_owner.result.json').read_bytes())
    assert owner['accounting']['active_processes']==0
    receipt=dict(approval_id=approval['obligation_id'],proposal_sha256=hashlib.sha256(raw).hexdigest(),
        target=proposal['files'][0],retained_restart=retained,status='PREFLIGHT_PASSED',
        discarded_state=proposal['lost_if_removed'],metadata_changes=proposal['metadata_changes'],
        logical_bytes_removed=0,physical_reclamation='NOT_ATTRIBUTED')
    output=a.out/'D03-REMOVAL.json'
    output.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    assert file_identity(target)==expected
    target.unlink()  # One validated regular file, no directory or recursive removal.
    assert not target.exists() and restart.is_file()
    receipt.update(status='COMPLETE',logical_bytes_removed=expected['bytes'])
    output.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(status='COMPLETE',logical_bytes_removed=expected['bytes'],retained_restart_verified=True)))


if __name__=='__main__':
    dispatch(main)
