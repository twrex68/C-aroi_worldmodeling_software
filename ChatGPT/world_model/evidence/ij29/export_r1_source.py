"""Publish the unique inland cells and pair their drainage links with the installed coastal receiver."""
import argparse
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
from world_model.safe_io import file_identity,load_json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'st28'))
from more import geotiff,BANDS
from publish import POLICY

def run(work,out):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(POLICY);store=Path(policy['destination'])
    ready=HERE/'check_r1/out/READY.json';v=load_json(ready);assert v['status']=='PASS'
    build=HERE/'build_r1/out';record=build/'BUILD.json';b=load_json(record)
    declared.require_inside('lp',b['owner_box'],root=root);assert v['build']==file_identity(record)
    blob=build/'INLAND.npz';assert file_identity(blob)==b['packet']==v['packet']
    src=b['source'];old=store/src['receiver_and_restart'];assert file_identity(old)==src['packet_identity']
    key=b['id'];directory='restart/42-19/'+key+'/'
    rname=directory+'terrain-and-drainage.npz';tname='terrain/42-19/'+key+'-50m.tif'
    work.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        tif=Path(tmp)/(key+'.tif')
        geotiff(tif,blob,dict(id=key,block=b['block'],district=b['district'],frame=b['frame']))
        product=dict(tile=key,block=b['block'],district=b['district'],terrain=tname,receiver_and_restart=rname,
            native_bbox=b['owner_box'],frame=b['frame'],source_tile=src['tile'],source_receiver=src['receiver_and_restart'],
            source_release='releases/'+src['release'],receiver_coordinate_basis=b['joined_frame'],
            geographic_check=directory+'verify.json',construction=directory+'build.json',
            dry_samples=b['new_dry_samples'],dry_area_km2=b['area_km2'],marine_stage_samples=0)
        cat=directory+'catalog.json';cp=Path(tmp)/'catalog.json'
        cp.write_text(json.dumps([product],indent=2,allow_nan=False)+'\n',encoding='utf-8')
        files={tname:(tif,file_identity(tif)),rname:(blob,b['packet']),cat:(cp,file_identity(cp)),
            product['geographic_check']:(ready,file_identity(ready)),product['construction']:(record,v['build'])}
        summary=dict(verified_tiles=1,dry_samples=product['dry_samples'],dry_area_km2=product['dry_area_km2'],
            dry_samples_by_block={b['block']:product['dry_samples']},dry_area_by_block_km2={b['block']:product['dry_area_km2']},
            catalog=cat,marine_samples=0,inherited_edge_samples=v['interface_samples'],original_receiver_samples=v['exact_retained_receiver_samples'],
            new_raw_drainage_to_sea=True,adjoining_source=src['tile'],shoreline='continues through the formerly installed western 42/19 frontage')
        receipt=publish(store,'inland-plain-42-19-001',files,summary,policy,work)
        manifest=store/receipt['manifest'];assert file_identity(manifest)['sha256']==receipt['sha256']
        for name,ident in load_json(manifest)['files'].items():assert file_identity(store/name)==ident
        with rasterio.open(store/tname) as ds,rasterio.open(store/src['terrain']) as coast,np.load(store/rname) as z,np.load(old) as o:
            assert ds.units==('m','m') and ds.descriptions==BANDS
            assert all(np.array_equal(ds.read(i),z[k],equal_nan=True) for i,k in enumerate(BANDS,1))
            assert np.array_equal(o['land_height_m'][:,-1],z['inherited_edge_m'])
            np.testing.assert_allclose(coast.bounds.right,ds.bounds.left,rtol=0,atol=1e-12)
            np.testing.assert_allclose([coast.bounds.top,coast.bounds.bottom],[ds.bounds.top,ds.bounds.bottom],rtol=0,atol=1e-12)
            old_z=np.where(np.isfinite(o['land_height_m']),o['land_height_m'],o['water_surface_m'])
            joined=np.column_stack([old_z,z['land_height_m']])
            assert (joined.ravel()[z['receiver_in_join']]<z['land_height_m']).all()
            assert (o['water_surface_m'].ravel()[z['marine_destination_in_coast']]==0.).all()
            assert np.isfinite(ds.read(1)).sum()==summary['dry_samples']
    (out/'PUBLISHED.json').write_text(json.dumps(dict(status='PASS',receipt=receipt,summary=summary,product=product,readback_from_F=True),
        indent=2,allow_nan=False)+'\n',encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--work',type=Path,required=True)
    a,_=p.parse_known_args();a.out.mkdir(exist_ok=True,parents=True)
    try:run(a.work,a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
