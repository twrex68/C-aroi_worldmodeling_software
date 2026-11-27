"""Read every committed external file, including checkpoint-relative terrain blobs."""
import argparse
import csv
import os
from pathlib import Path

from world_model.lp_production_store import checked_path, occupied, store_lock
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json
from publish import POLICY, save

def check(out):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    policy=load_json(POLICY)
    root=Path(policy['destination'])
    with store_lock(root/'.lp-writer.lock'):
        verify(out,policy,root)

def verify(out,policy,root):
    receipts={}
    named=set()
    for release in sorted((root/'releases').glob('*.json')):
        manifest=load_json(release)
        assert release.stem==manifest['batch'] and manifest['whole_lp_complete'] is False
        for name,expected in manifest['files'].items():
            path=checked_path(root,name)
            assert file_identity(path)==expected,name
            named.add(name)
            if path.name.startswith('commit-') and path.suffix=='.json':
                data=load_json(path)['blob']
                assert file_identity(path.parent/data['path'])=={k:data[k] for k in ('bytes','sha256')}
        receipts[manifest['batch']]=dict(files=len(manifest['files']),manifest=file_identity(release),summary=manifest['summary'])
    with (root/'water/24-74/channel-levels.csv').open(newline='') as stream:
        rows=list(csv.DictReader(stream))
    assert len(rows)==55 and len({(r['native_row'],r['native_col']) for r in rows})==55
    assert all(0<float(r['lake_head_fraction'])<1 for r in rows)
    assert receipts['24-74-coast-001']['summary']['dry_samples']==33940
    actual={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
    expected=named|{f'releases/{key}.json' for key in receipts}|{'.lp-writer.lock'}
    assert actual==expected,actual^expected
    size=occupied(root)
    assert size<=policy['cap_bytes']
    save(out,dict(status='PASS',destination=str(root),retained_bytes=size,cap_bytes=policy['cap_bytes'],
                  source_channel_cells=len(rows),unique_product_files=len(named),release_receipts=receipts))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',required=True,type=Path)
    args,_=p.parse_known_args()
    check(args.out)
