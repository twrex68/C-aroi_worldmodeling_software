"""Verify one large staging/blob pair; no array decoding or removal."""
import hashlib
import json
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


def main(a):
    assert declared.record()['declaration']['no_world_region']
    main_root=a.root.parents[2]
    base=main_root/'ChatGPT/world_model/evidence/il14'
    journal=base/'candidate_r1/out/journal'
    old=journal/'staging/terrain-_6dihmo0.npz'
    keep=journal/'blobs/bb1ff25121be01db0dc0f8e15cb7421dea383658278bcb5da8201093458816e3.bin'
    assert old.stat().st_size==keep.stat().st_size==1186423906
    before=[p.stat().st_mtime_ns for p in (old,keep)]
    digest=hashlib.sha256();size=0
    with old.open('rb') as left,keep.open('rb') as right:
        while True:
            x=left.read(1048576);y=right.read(1048576)
            assert x==y,'Not an exact duplicate'
            if not x:break
            digest.update(x);size+=len(x)
    assert before==[p.stat().st_mtime_ns for p in (old,keep)]
    sha=digest.hexdigest();assert sha==keep.stem
    owner=json.loads((base/'candidate_r1_owner.result.json').read_bytes())
    assert owner['accounting']['active_processes']==0
    result=dict(id='D05',approved=False,files=[dict(path=str(old),bytes=size,sha256=sha)],
        retain=[dict(path=str(keep),bytes=size,sha256=sha)],byte_for_byte_equal=True,
        reason='Abandoned staging file adds no unique bytes beyond the retained content-addressed blob.',
        checkpoint_state='No commit-*.json records observed in this journal. The blob is retained as an orphan witness; it is not described as a committed checkpoint.',
        compatibility='Keep source/owner/failure records and the identical blob. A historical consumer requiring the staging name can restore exact bytes by copy.',
        consumer_scope='Checkpoint recovery source and this exact candidate owner/journal only; no claim that every manual consumer is absent.',
        owner_state=owner['state'],bytes_proposed=size,condition='Author approval, fresh identity and active-use checks before removal.',
        arrays_decoded=False,removed_files=[])
    (a.out/'D05-PROPOSAL.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print('Verified exact large duplicate:',size,'bytes. No removal.')


if __name__=='__main__':dispatch(main)
