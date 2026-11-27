"""Export checked 50 m coastal tiles with geographic metadata and restartable native drainage."""
import argparse
import json
import os
from pathlib import Path
import tempfile

import numpy as np
import rasterio
from rasterio.crs import CRS
from rasterio.transform import Affine
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from publish import E,POLICY,save

ROOT=E.parents[2]
CRS_WKT='GEOGCS["Cearoi geographic",DATUM["Cearoi",SPHEROID["Cearoi sphere",10512070,0]],PRIMEM["Reference meridian",0],UNIT["degree",0.0174532925199433]]'
BANDS=('land_height_m','water_surface_m')

def geotiff(target,blob,item):
    f=item['frame']
    transform=Affine(f['dlon_deg'],0,f['lon_w'],0,-f['dlat_deg'],f['lat_n'])
    with np.load(blob,allow_pickle=False) as z:
        with rasterio.open(target,'w',driver='GTiff',height=f['H'],width=f['W'],count=2,
                crs=CRS.from_wkt(CRS_WKT),transform=transform,dtype=z[BANDS[0]].dtype,nodata=np.nan,
                compress='deflate',predictor=3) as dst:
            for n,name in enumerate(BANDS,1):
                dst.write(z[name],n)
                dst.set_band_description(n,name)
                dst.set_band_unit(n,'m')
            dst.update_tags(tile_id=item['id'],district=item['district'],block=item['block'],vertical_datum='Cearoi mean sea level')
        with rasterio.open(target) as src:
            assert src.descriptions==BANDS and src.units==('m','m') and '10512070' in src.crs.to_wkt()
            for n,name in enumerate(BANDS,1):
                assert np.array_equal(src.read(n),z[name],equal_nan=True)
            xs,ys=src.xy([0,f['H']-1],[0,f['W']-1])
            assert np.allclose(xs,z['longitude'][[0,-1]],atol=1e-10,rtol=0)
            assert np.allclose(ys,z['latitude'][[0,-1]],atol=1e-10,rtol=0)

def main(work,out):
    phase=os.environ['LP_CHECKED_COAST_PHASE']
    if phase not in {'1','2'}:
        raise ValueError('Unknown checked coastal phase')
    base=E/'co28'
    early=load_json(base/'check_r1/out/READY.json')
    roster=load_json(base/('check_r'+phase)/'out/READY.json')
    earlier={r['id']:r for r in early['tiles']} if phase=='2' else {}
    catalog={r['id']:r for r in roster['tiles']}
    assert len(catalog)==roster['summary']['independently_passed']
    assert all(all(catalog[key].get(k)==v for k,v in row.items()) for key,row in earlier.items())
    if earlier:
        assert all(catalog[key]['fresh_worker_resume'] for key in earlier)
    items=[catalog[k] for k in sorted(catalog.keys()-earlier.keys())]
    policy=load_json(POLICY)
    root=Path(policy['destination'])
    assert policy['cap_bytes']==10**12 and root==Path(r'F:\LP-terrain')
    data=Path(os.environ['CEAROI_ROOT'])
    work.mkdir(exist_ok=True,parents=True)
    receipts=[]
    for start in range(0,len(items),32):
        chunk=items[start:start+32]
        name=f'coastal-plain-{phase}-{start//32+1:03}'
        with tempfile.TemporaryDirectory(dir=work) as tmp:
            folder=Path(tmp)
            files={}
            tiles=[]
            for r in chunk:
                declared.require_inside('lp',r['native_bbox'],root=data)
                assert r['all_raw_and_saved_receivers_reach_zero_sea'] and r['exact_resume'] and not r['outside']
                ident=r['id']
                blob=ROOT/r['blob']
                commit=ROOT/r['journal']/'commit-000001.json'
                assert file_identity(blob)=={'sha256':r['blob_sha256'],'bytes':r['blob_bytes']}
                assert file_identity(commit)['sha256']==r['commit_sha256']
                rel_blob=load_json(commit)['blob']['path']
                assert (commit.parent/rel_blob).resolve()==blob.resolve()
                target=folder/(ident+'.tif')
                geotiff(target,blob,r)
                b=r['block'].replace('/','-')
                tif=f'terrain/{b}/{ident}-50m.tif'
                journal=f'restart/{b}/{ident}/journal/'
                files[tif]=(target,file_identity(target))
                files[journal+commit.name]=(commit,file_identity(commit))
                files[journal+rel_blob]=(blob,file_identity(blob))
                tiles.append(dict(tile=ident,terrain=tif,block=r['block'],district=r['district'],frame=r['frame'],
                            dry_samples=r['land_cells'],dry_area_km2=r['area_km2'],marine_stage_samples=r['marine_stage_cells']))
            metadata=folder/'tiles.json'
            metadata.write_text(json.dumps(tiles,indent=2)+'\n',encoding='utf-8')
            files[f'restart/coastal-batches/{name}.json']=(metadata,file_identity(metadata))
            summary=dict(verified_tiles=len(tiles),dry_samples=sum(r['dry_samples'] for r in tiles),
                         area_km2=sum(r['dry_area_km2'] for r in tiles),
                         marine_samples=sum(r['marine_stage_samples'] for r in tiles),class_name='coastal level plain',
                         catalog=f'restart/coastal-batches/{name}.json',shoreline='native marine faces; regional side and inland joins pending')
            receipts.append(publish(root,name,files,summary,policy,work))
    save(out,dict(status='PASS',phase=phase,verified_tiles=len(items),receipts=receipts))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for key in ('out','work'):
        p.add_argument('--'+key,type=Path,required=True)
    args,_=p.parse_known_args()
    try:
        main(args.work,args.out)
    except Exception:
        import traceback
        args.out.mkdir(exist_ok=True,parents=True)
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
