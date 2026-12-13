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

def verify(out,policy,root,display_statistics=None):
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
    for audit in (root/'audits').glob('retention-*.json'):
        record=load_json(audit)
        assert record['interval_bytes']==policy['audit_interval_bytes'] and record['interval_number']>0
        expected.add(audit.relative_to(root).as_posix())
    for name,identity in (display_statistics or {}).items():
        assert name.endswith('.tif.aux.xml') and name[:-8] in named,name
        assert file_identity(checked_path(root,name))==identity,name
        expected.add(name)
    assert actual==expected,actual^expected
    for key,release in receipts.items():
        if not key.startswith('build-catalog-'):
            continue
        header=release['summary']
        index=load_json(root/header['build_index'])
        assert set(index['active_r13_openings'])=={'1','2'}
        for mouth in index['active_r13_openings'].values():
            assert mouth['authority']==['D-119','D-120']
            assert set(mouth['current_products'].values())<=named
            assert mouth['prior_geometry'] in named
        assert index['current_fjord_network'] in named
        assert index['fjord_shoreline_source'] in named
        assert index['current_fjord_terrain_release'] in expected
        with (root/index['land_coverage_table']).open(newline='',encoding='utf-8') as fp:
            blocks=list(csv.DictReader(fp))
        assert len({r['block'] for r in blocks})==len(blocks)==index['source_native_dry_windows']
        totals=index['fine_land_coverage']
        assert totals['verified_50m_dry_samples']==sum(int(r['distinct_50m_dry_samples']) for r in blocks)
        assert abs(totals['fine_dry_area_km2']-sum(float(r['retained_dry_area_km2']) for r in blocks))<1.e-6
        for label,entry in index['releases'].items():
            assert receipts[label]['manifest']=={k:entry[k] for k in ('sha256','bytes')}
    size=occupied(root)
    assert size<=policy['cap_bytes']
    save(out,dict(status='PASS',destination=str(root),retained_bytes=size,cap_bytes=policy['cap_bytes'],
                  source_channel_cells=len(rows),unique_product_files=len(named),release_receipts=receipts))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',required=True,type=Path)
    args,_=p.parse_known_args()
    check(args.out)
