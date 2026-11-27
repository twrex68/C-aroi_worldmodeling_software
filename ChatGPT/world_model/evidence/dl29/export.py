"""Publish independently measured contiguous terrain and drainage using immutable, restartable batches."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import sys
import tempfile
import traceback
import numpy as np
import rasterio
from world_model.obligations import declared
from world_model.lp_production_store import publish
from world_model.safe_io import load_json,file_identity
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'st28'))
from more import geotiff,BANDS
from publish import POLICY

def run(work,out):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(POLICY);store=Path(policy['destination'])
    assert store==Path(r'F:\LP-terrain') and policy['cap_bytes']==10**12
    checked=HERE/os.environ['LP_DL_CHECK']/'out/READY.json';check=load_json(checked)
    assert check['status']=='PASS'
    published=[]
    work.mkdir(exist_ok=True,parents=True)
    for group in check['builds']:
        source=HERE/group['owner']/'out';build_json=source/'BUILD.json';build=load_json(build_json)
        assert file_identity(build_json)==group['source']
        name='coastal-plain-frontage-'+str(build['batch']+1).zfill(3)
        items=[r for r in check['tiles'] if r['build']==group['owner']]
        assert items and len(items)==len(build['built'])
        area=Counter();samples=Counter()
        entries=[];files={}
        with tempfile.TemporaryDirectory(dir=work) as tmp:
            small=Path(tmp)
            for row in items:
                ident=row['id'];block=row['block'];b=block.replace('/','-')
                declared.require_inside('lp',row['native_bbox'],root=root)
                assert row['independent_raw_routes'] and row['exact_panel_joins'] and row['verified_native_class']
                blob=source/(ident+'.npz');assert file_identity(blob)==row['blob']
                tif=small/(ident+'.tif');geotiff(tif,blob,row)
                tname=f'terrain/{b}/{ident}-50m.tif'
                rname=f'restart/{b}/{ident}/surface-and-drainage.npz'
                files[tname]=(tif,file_identity(tif));files[rname]=(blob,row['blob'])
                entries.append(dict(tile=ident,block=block,district=row['district'],frame=row['frame'],terrain=tname,
                    receiver_and_restart=rname,native_bbox=row['native_bbox'],shore=row['shore'],
                    dry_area_km2=row['dry_area_km2'],dry_samples=row['dry_samples'],marine_stage_samples=row['marine_stage_samples'],
                    panels=row['panels'],seam_samples=row['seam_samples'],subdivision_yx=row['subdivision_yx'],
                    measured=row['measures'],independently_verified_raw_outlets=row['raw_sea_outlets']))
                area[block]+=row['dry_area_km2'];samples[block]+=row['dry_samples']
            cat='restart/coastal-batches/'+name+'.json';metadata=small/'catalog.json'
            metadata.write_text(json.dumps(entries,allow_nan=False,indent=2)+'\n',encoding='utf-8')
            files[cat]=(metadata,file_identity(metadata))
            controls='restart/coastal-batches/'+name+'-controls.json';ctl=small/'controls.json'
            declared_id=declared.record()['registry_sha256']
            record=dict(registry_sha256=declared_id,census_sha256=build['plan']['sha256'],independent_readback=group,
                grade_m_per_km=.060,sea_level_m=0.,native_mask='D-115 ordinary coastal plain',
                form='D-113 seven-site registered ranges',terrain_code=file_identity(
                    HERE/('terrain.py' if build['batch']==build['chunk_count'] else 'terrain_first_pass.py')),
                check_code=file_identity(HERE/'check.py'),tiles=items)
            if build['batch']==build['chunk_count']:
                record['residual_fit_code']=file_identity(HERE/'residual.py')
            ctl.write_text(json.dumps(record,allow_nan=False)+'\n',encoding='utf-8')
            files[controls]=(ctl,file_identity(ctl))
            summary=dict(verified_tiles=len(entries),area_km2=sum(area.values()),dry_samples=sum(samples.values()),
                dry_samples_by_block=samples,dry_area_by_block_km2=area,marine_samples=sum(r['marine_stage_samples'] for r in entries),
                panels=sum(r['panels'] for r in entries),exact_shared_panel_samples=sum(r['seam_samples'] for r in entries),
                catalog=cat,controls=controls,class_name='coastal level plain',
                shoreline='full native straight frontages to 0 m open ocean with D-113 level inland texture')
            receipt=publish(store,name,files,summary,policy,work)
            manifest=store/receipt['manifest']
            assert file_identity(manifest)['sha256']==receipt['sha256']
            for key,identity in load_json(manifest)['files'].items():assert file_identity(store/key)==identity
            for r in entries:
                with rasterio.open(store/r['terrain']) as ds,np.load(store/r['receiver_and_restart']) as a:
                    assert ds.descriptions==BANDS and ds.units==('m','m')
                    assert all(np.array_equal(ds.read(i),a[k],equal_nan=True) for i,k in enumerate(BANDS,1))
                    assert int(np.isfinite(ds.read(1)).sum())==r['dry_samples']
            published.append(dict(receipt=receipt,summary=summary))
            (out/'PUBLISHED.json').write_text(json.dumps(dict(status='PASS',readback_from_F=True,batches=published),indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--work',type=Path,required=True)
    a,_=p.parse_known_args();a.out.mkdir(exist_ok=True,parents=True)
    try:run(a.work,a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
