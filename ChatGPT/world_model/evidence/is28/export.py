"""Write whole watersheds, their native footprints and signed restart payloads to the production volume."""
import argparse
import json
import os
from pathlib import Path
import sys
import tempfile
import traceback

import numpy as np
import rasterio

from world_model.checkpoint import CheckpointStore
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.path.insert(0,str(HERE.parent/'st28'))
from more import geotiff,BANDS
from publish import POLICY

def export(out,work):
    ready=HERE/os.environ['LP_VERIFIED_CATCHMENTS']/'out/READY.json'
    source=load_json(ready)
    assert source['status']=='PASS' and source['accepted']
    earlier=os.environ.get('LP_PRIOR_CATCHMENT_RELEASE')
    published={r['tile'] for r in load_json(HERE/earlier/'out/PUBLISHED.json')['tiles']} if earlier else set()
    batch='coastal-catchments-24-74-002' if earlier else 'coastal-catchments-24-74-001'
    rows=[r for r in source['accepted'] if r['tile'] not in published]
    assert rows and published<={r['tile'] for r in source['accepted']}
    area=sum(r['fine_area_km2'] for r in rows)
    samples=sum(r['dry_samples'] for r in rows)
    summary=dict(verified_whole_catchments=len(rows),dry_area_km2=area,dry_samples=samples,
        marine_samples=sum(r['marine_samples'] for r in rows),dry_samples_by_block={'24/74':samples},dry_area_by_block_km2={'24/74':area})
    work.mkdir(exist_ok=True,parents=True)
    policy=load_json(POLICY)
    target=Path(policy['destination'])
    assert target==Path(r'F:\LP-terrain') and policy['cap_bytes']==10**12
    data=Path(os.environ['CEAROI_ROOT'])
    prior=load_json(HERE.parent/'co28/plan_r1/out/TILES.json')
    districts={r['district'] for r in prior['tiles'] if r['block']=='24/74'}
    assert len(districts)==1
    district=districts.pop()
    natives={tuple(r['outlet_yx']):r for r in load_json(HERE/'census_r2/out/CENSUS.json')['candidates']}
    entries=[]
    products={}
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        tmp=Path(tmp)
        for row in rows:
            declared.require_inside('lp',row['native_bbox'],root=data)
            ident=row['tile']
            j=ROOT/row['journal']
            cp=j/'commit-000001.json'
            doc=load_json(cp)
            blob=j/doc['blob']['path']
            assert file_identity(cp)==row['commit']
            blobid=file_identity(blob)
            assert blobid=={k:row['blob'][k] for k in ('sha256','bytes')}
            packet=natives[tuple(row['outlet_yx'])]
            geo=HERE/'census_r2/out'/packet['packet']
            assert file_identity(geo)==packet['identity'] and doc['state']['native']==packet['identity']
            tiff=tmp/(ident+'.tif')
            geotiff(tiff,blob,dict(id=ident,frame=row['frame'],district=district,block='24/74'))
            prefix='restart/24-74/'+ident+'/'
            rpath=prefix+'journal/'
            tif='terrain/24-74/'+ident+'-50m.tif'
            products[tif]=(tiff,file_identity(tiff))
            products[rpath+doc['blob']['path']]=(blob,blobid)
            products[rpath+cp.name]=(cp,file_identity(cp))
            products[prefix+packet['packet']]=(geo,packet['identity'])
            entries.append(dict(tile=ident,block='24/74',district=district,terrain=tif,journal=rpath+cp.name,
                receiver_and_restart=rpath+doc['blob']['path'],native_footprint=prefix+packet['packet'],
                dry_samples=row['dry_samples'],dry_area_km2=row['fine_area_km2'],marine_stage_samples=row['marine_samples'],
                complete_native_fraction=1.,frame=row['frame'],native_bbox=row['native_bbox'],
                outlet_yx=row['outlet_yx'],native_marine_contacts=row['native_marine_contacts']))
        meta=tmp/'tiles.json'
        meta.write_text(json.dumps(entries,indent=2)+'\n',encoding='utf-8')
        catalog='restart/coastal-batches/'+batch+'.json'
        products[catalog]=(meta,file_identity(meta))
        checked='restart/coastal-batches/'+batch+'-checks.json'
        products[checked]=(ready,file_identity(ready))
        summary=dict(**summary,verified_tiles=len(entries),area_km2=summary['dry_area_km2'],catalog=catalog,
                     geographic_validation=checked,shoreline='authored native marine faces with 0 m water',
                     scope='complete native-footprint D115 mainland drainage catchments in block 24/74')
        receipt=publish(target,batch,products,summary,policy,work)
        for row in entries:
            j=(target/row['journal']).parent
            cp=load_json(target/row['journal'])
            assert CheckpointStore(j,cp['signature'],max_blob_bytes=6500000,max_entries=1).recover()==[cp]
            with rasterio.open(target/row['terrain']) as ds,np.load(target/row['receiver_and_restart']) as a,np.load(target/row['native_footprint']) as orig:
                assert ds.units==('m','m') and ds.descriptions==BANDS
                assert all(np.array_equal(ds.read(i),a[k],equal_nan=True) for i,k in enumerate(BANDS,1))
                valid=np.isfinite(a['land_height_m'])
                assert valid.sum()==row['dry_samples'] and orig['native_yx'].shape[0]*45*28==valid.sum()
                native=np.stack((a['native_y'][valid],a['native_x'][valid]),axis=1)
                assert np.array_equal(np.unique(native,axis=0),np.unique(orig['native_yx'],axis=0))
                rr=a['receiver'][valid]
                heights=np.where(valid,a['land_height_m'],a['water_surface_m'])
                assert (rr>=0).all() and np.all(heights.ravel()[rr]<heights[valid])
        manifest=target/receipt['manifest']
        assert file_identity(manifest)['sha256']==receipt['sha256']
        for key,expected in load_json(manifest)['files'].items():
            assert file_identity(target/key)==expected
    result=dict(status='PASS',receipt=receipt,summary=summary,tiles=entries,readback_from_F=len(entries))
    (out/'PUBLISHED.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    a.out.mkdir(exist_ok=True,parents=True)
    try:export(a.out,a.work)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
