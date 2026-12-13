"""Install the independently addressable paired hills and stamp 133 GIS surface."""

import os
from pathlib import Path
import tempfile

import numpy as np
import rasterio
from rasterio.transform import Affine

from world_model.evidence.hh35.export import areas
from world_model.evidence.nr34.export import NAMES, SR, vrt
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json


HERE = Path(__file__).resolve().parent


def main(args):
    root=Path(os.environ['CEAROI_ROOT']); declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(POLICY); store=Path(policy['destination'])
    grades={'export_r1':'route_r1','export_r2':'repair_r2','export_r3':'selective_r1','export_r4':'partial_r2'}
    proof=load_json(HERE/grades[args.out.parent.name]/'out/TERRAIN.json')
    geo=load_json(HERE/'bind_r1/out/SURVEY.json')
    restart=store/proof['restart']; assert file_identity(restart)==proof['identity']
    with np.load(restart) as f:
        p=f['coords']; signed=f['signed']; stamp=f['stamp']; z=f['height']; tid=int(f['terminal_index']); box=f['bbox']
        h,w=map(int,f['subdivision']); lat,lon,dy,dx=map(float,f['chart']); terminals=f['terminal_rc']
    declared.require_inside('lp',box.tolist(),root=root)
    new=np.ones(len(p),bool); new[tid]=False
    lo=p[new].min(axis=0); hi=p[new].max(axis=0)+1
    div=np.array([h,w]); size=(hi-lo)*div
    affine=Affine(dx,0,lon+(lo[1]-.5)*w*dx,0,-dy,lat-(lo[0]-.5)*h*dy)
    physical=areas(p,new,h,w,lat,dy,dx)
    hills=areas(p,signed!=0,h,w,lat,dy,dx)
    mountain=areas(p,stamp,h,w,lat,dy,dx)
    partial=not np.any(stamp)
    base=f'hill-country/19-58-and-19-59-{proof["source_key"]}'
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        tmp=Path(folder); files={}; tiles=[]
        def add(name,file):
            files[name]=(file,file_identity(file)); return name
        for group in np.unique(p[new]//18,axis=0):
            ix=np.flatnonzero(new & ((p//18)==group).all(axis=1))
            top=p[ix].min(axis=0); bottom=p[ix].max(axis=0)+1
            tile_shape=(bottom-top)*div; off=(top-lo)*div
            data=np.full((2,*tile_shape),np.nan)
            for j in ix:
                y,x=(p[j]-top)*div
                data[0,y:y+h,x:x+w]=z[j]
            tile=tmp/f'ground-{group[0]}-{group[1]}.tif'
            with rasterio.open(tile,'w',driver='GTiff',count=2,height=tile_shape[0],width=tile_shape[1],
                 dtype='float64',transform=affine*Affine.translation(*off[::-1]),crs=SR,nodata=np.nan,
                 tiled=True,blockxsize=128,blockysize=128,compress='deflate',predictor=3) as ds:
                ds.write(data)
                ds.update_tags(vertical_datum='Cearoi mean sea level',native_district='LP-E025')
                if not partial:ds.update_tags(source_stamp='133')
                for i,label in enumerate(NAMES,1):
                    ds.set_band_description(i,label); ds.set_band_unit(i,'m')
            add(f'terrain/{base}/{tile.name}',tile)
            tiles.append(dict(name=tile.name,offset=off.tolist(),shape=tile_shape.tolist(),native_top=top.tolist(),native_bottom=bottom.tolist()))
        mosaic=tmp/('paired-signed-hills-and-ordinary-drainage-50m.vrt' if partial else 'paired-hills-and-stamp-133-50m.vrt')
        vrt(mosaic,affine,size,tiles)
        view=add(f'terrain/{base}/{mosaic.name}',mosaic)
        record=dict(terrain=view,restart=proof['restart'],restart_identity=proof['identity'],curved_controls=proof['curved_control'],
                    tile_count=len(tiles),dry_samples=sum(x['samples'] for x in physical.values()),
                    dry_area_km2=sum(x['area_km2'] for x in physical.values()),physical_blocks=physical,
                    signed_blocks=hills,stamp_blocks=mountain,downstream=geo['downstream_receiver'],ordinary_only_partial=partial,
                    max_pitch_m=proof['max_pitch_m'],registry=declared.record()['registry_sha256'])
        metrics=tmp/'tile-geometry.json'
        write(metrics,dict(**record, native_box=[*lo.tolist(),*hi.tolist()],subdivision=[h,w],tiles=tiles,
                           downstream_fine_rc=terminals.tolist()))
        add(f'restart/{base}/{metrics.name}',metrics)
        receipt=publish(store,f'lp-d111-paired-hills-{proof["source_key"]}-charts',files,record,policy,tmp)
        assert all(file_identity(store/name)==item for name,(_,item) in files.items())
    write(args.out/'PUBLISHED.json',dict(status='PASS',release=receipt,**record))


if __name__=='__main__':
    dispatch(main)
