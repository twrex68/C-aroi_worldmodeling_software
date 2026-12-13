"""Restore the public inland terrain producer from the verified F-volume journal."""
import argparse
import json
import os
from pathlib import Path
import shutil
import tempfile
import traceback
from world_model.lp_inland_bank import execute
from world_model.safe_io import load_json,file_identity
from world_model.obligations import declared

HERE=Path(__file__).resolve().parent

def verify(work,out):
    out.mkdir(parents=True,exist_ok=True)
    work.mkdir(parents=True,exist_ok=True)
    root=Path(os.environ['CEAROI_ROOT'])
    checked=load_json(HERE/'disk_r1/out/DISK.json')
    assert checked['status']=='PASS' and checked['external_restart_bytes_exact']
    production=Path(load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json')['destination'])
    receipt=production/'releases/24-74-inland-bank-001.json'
    assert file_identity(receipt)['sha256']==checked['release_sha256']
    journal=production/'restart/24-74/inland-bank/journal'
    doc=load_json(journal/'commit-000001.json')
    declared.require_inside('lp',doc['state']['native_bbox'],root=root)
    with tempfile.TemporaryDirectory(dir=work) as temp:
        scratch=Path(temp)
        shutil.copytree(journal,scratch/'journal')
        state=execute(root,scratch,resume=True)
        assert state==doc['state'] and file_identity(scratch/'journal/commit-000001.json')==file_identity(journal/'commit-000001.json')
        assert file_identity(scratch/'journal'/doc['blob']['path'])==file_identity(journal/doc['blob']['path'])
    report=dict(status='PASS',release_sha256=checked['release_sha256'],source_checkpoint_sha256=file_identity(journal/'commit-000001.json')['sha256'],
                blob_sha256=doc['blob']['sha256'],public_restore_from_external_journal_exact=True)
    (out/'RESTART.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True);p.add_argument('--work',type=Path,required=True);a,_=p.parse_known_args()
    try:verify(a.work,a.out)
    except Exception:
        a.out.mkdir(parents=True,exist_ok=True)
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
