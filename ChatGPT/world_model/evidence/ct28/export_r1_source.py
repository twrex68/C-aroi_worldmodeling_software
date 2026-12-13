"""Publish and independently reopen the seven verified coastal GeoTIFFs and restart payloads."""
import argparse
import json
import os
from pathlib import Path
import sys
import tempfile
import traceback

import numpy as np
import rasterio
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.path.insert(0,str(HERE.parent/'st28'))
from more import geotiff,BANDS
from publish import POLICY

BATCH='coastal-plain-relief-fit-7'


def publish_verified(out,work):
    ready=HERE/'check_r2/out/READY.json'
    source=load_json(ready)
    assert source['status']=='PASS' and source['summary']['tile_count']==7
    policy=load_json(POLICY)
    target=Path(policy['destination'])
    assert target==Path(r'F:\LP-terrain') and policy['cap_bytes']==10**12
    data=Path(os.environ['CEAROI_ROOT'])
    work.mkdir(exist_ok=True,parents=True)
    products={}
    entries=[]
    with tempfile.TemporaryDirectory(dir=work) as temp:
        tmp=Path(temp)
        for row in source['tiles']:
            declared.require_inside('lp',row['native_bbox'],root=data)
            journal=ROOT/row['journal']
            commit=journal/'commit-000001.json'
            doc=load_json(commit)
            blob=journal/doc['blob']['path']
            assert file_identity(commit)==row['commit'] and file_identity(blob)==row['blob']
            tiff=tmp/(row['id']+'.tif')
            geotiff(tiff,blob,row)
            path='terrain/'+row['block'].replace('/','-')+'/'+row['id']+'-50m.tif'
            restart='restart/'+row['block'].replace('/','-')+'/'+row['id']+'/journal/'
            products[path]=(tiff,file_identity(tiff))
            products[restart+commit.name]=(commit,row['commit'])
            products[restart+doc['blob']['path']]=(blob,row['blob'])
            entries.append(dict(tile=row['id'],block=row['block'],district=row['district'],terrain=path,
                journal=restart+commit.name,receiver_and_restart=restart+doc['blob']['path'],frame=row['frame'],
                dry_area_km2=row['area_km2'],dry_samples=row['land_cells'],marine_stage_samples=row['marine_stage_cells']))
        metadata=tmp/'tiles.json'
        metadata.write_text(json.dumps(entries,indent=2)+'\n',encoding='utf-8')
        catalog='restart/coastal-batches/'+BATCH+'.json'
        products[catalog]=(metadata,file_identity(metadata))
        summary=dict(verified_tiles=len(entries),dry_samples=source['summary']['dry_samples'],
                     area_km2=source['summary']['dry_area_km2'],marine_samples=source['summary']['fixed_marine_samples'],
                     catalog=catalog,shoreline='native marine faces; grade and all perimeter heights preserved')
        rec=publish(target,BATCH,products,summary,policy,work)
        for row in entries:
            with rasterio.open(target/row['terrain']) as ds,np.load(target/row['receiver_and_restart'],allow_pickle=False) as payload:
                assert ds.descriptions==BANDS and ds.units==('m','m')
                for band,key in enumerate(BANDS,1):
                    assert np.array_equal(ds.read(band),payload[key],equal_nan=True)
                assert payload['receiver'].shape==ds.shape and np.isfinite(ds.read(1)).sum()==row['dry_samples']
            document=load_json(target/row['journal'])
            assert (target/row['journal']).parent/document['blob']['path']==target/row['receiver_and_restart']
        manifest=target/rec['manifest']
        assert file_identity(manifest)['sha256']==rec['sha256']
        for key,expected in load_json(manifest)['files'].items():
            assert file_identity(target/key)==expected
    result=dict(status='PASS',batch=BATCH,source_roster=file_identity(ready),summary=source['summary'],
                receipt=rec,destination=str(target),terrain_tiles=entries,
                independent_F_band_and_receiver_readbacks=len(entries))
    (out/'PUBLISHED.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for key in ('root','work','out'): p.add_argument('--'+key,type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        publish_verified(args.out,args.work)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise

