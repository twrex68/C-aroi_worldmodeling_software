"""Install the 50 m signed hills, adjoining alluvial ground, sea stages and restart on the authorized LP store."""
import os
import tempfile
from pathlib import Path

import numpy as np
import rasterio
from rasterio.transform import Affine
from world_model.evidence.nr34.export import NAMES,SR,vrt
from world_model.evidence.wa33.common import dispatch,write,POLICY
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
BASE='hill-country/19-63-v1'
BATCH='lp-hill-country-19-63-to-coast-v1'


def areas(coords,mask,h,w,lat,dy,dx):
    upper=np.deg2rad(lat-(coords[:,0]*h-h/2)*dy)
    lower=np.deg2rad(lat-(coords[:,0]*h+h/2)*dy)
    cell=10512.070**2*np.radians(dx)*w*(np.sin(upper)-np.sin(lower))
    blocks={}
    for by,bx in np.unique(coords[mask]//96,axis=0):
        q=mask&((coords//96)==[by,bx]).all(axis=1)
        blocks[f'{by}/{bx}']=dict(samples=int(q.sum()*h*w),area_km2=float(cell[q].sum()))
    return blocks


def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(POLICY);store=Path(policy['destination'])
    global BASE,BATCH
    refinements=sorted(HERE.glob('refine_r*/out/TERRAIN.json'),key=lambda p:int(p.parents[1].name.split('_r')[-1]))
    source=refinements[-1] if refinements else HERE/'carve_r1/out/TERRAIN.json'
    if refinements:
        version=int(source.parents[1].name.split('_r')[-1])+1
        BASE=f'hill-country/19-63-v{version}';BATCH=f'lp-hill-country-19-63-to-coast-v{version}'
    state=load_json(source)
    packet=source.with_name('TERRAIN.npz')
    if not packet.exists() or (store/f'releases/{BATCH}.json').exists():
        packet=store/f'restart/{BASE}/terrain-and-drainage.npz'
    assert state['packed']==file_identity(packet)
    with np.load(packet) as f:
        p=f['coords'];marine=f['marine'];signed=f['ruled'];z=f['height'];codes=f['codes']
        h,w=map(int,f['subdivision']);lat,lon,dy,dx=map(float,(f['lat'],f['lon'],f['dy'],f['dx']))
    lo=p.min(axis=0);hi=p.max(axis=0)+1
    declared.require_inside('lp',[*lo.tolist(),*hi.tolist()],root=root)
    div=np.array([h,w]);size=(hi-lo)*div
    affine=Affine(dx,0,lon+(lo[1]*w-w*.5)*dx,0,-dy,lat-(lo[0]*h-h*.5)*dy)
    blocks=areas(p,~marine,h,w,lat,dy,dx)
    signed_blocks=areas(p,signed,h,w,lat,dy,dx)
    assert list(signed_blocks)==['19/63'] and np.all(z[marine]==0.)
    with tempfile.TemporaryDirectory(dir=args.work) as directory:
        tmp=Path(directory);tiles=[];files={}
        for group in np.unique(p//18,axis=0):
            ids=np.flatnonzero(((p//18)==group).all(axis=1))
            top=p[ids].min(axis=0);bottom=p[ids].max(axis=0)+1
            shape=(bottom-top)*div;off=(top-lo)*div
            img=np.full((2,*shape),np.nan)
            for i in ids:
                row,col=(p[i]-top)*div
                img[1 if marine[i] else 0,row:row+h,col:col+w]=z[i]
            name=f'ground-{group[0]}-{group[1]}.tif'
            tif=tmp/name
            with rasterio.open(tif,'w',driver='GTiff',count=2,height=shape[0],width=shape[1],dtype='float64',
                    transform=affine*Affine.translation(off[1],off[0]),crs=SR,nodata=np.nan,tiled=True,
                    blockxsize=128,blockysize=128,compress='deflate',predictor=3) as ds:
                ds.write(img);ds.update_tags(vertical_datum='Cearoi mean sea level',native_block='19/63')
                for j,label in enumerate(NAMES,1):
                    ds.set_band_description(j,label);ds.set_band_unit(j,'m')
            tiles.append(dict(name=name,offset=off.tolist(),shape=shape.tolist(),native_top=top.tolist(),native_bottom=bottom.tolist()))
            files[f'terrain/{BASE}/{name}']=(tif,file_identity(tif))
        mosaic=tmp/'hill-country-and-coastal-plain-50m.vrt'
        vrt(mosaic,affine,size,tiles)
        dest=f'terrain/{BASE}/{mosaic.name}'
        files[dest]=(mosaic,file_identity(mosaic))
        moves=np.array([[0,0],[-1,0],[1,0],[0,-1],[0,1],[-1,-1],[-1,1],[1,-1],[1,1]],np.int8)
        flow=tmp/'receivers.npz';np.savez_compressed(flow,coords=p,codes=codes,marine=marine,moves=moves)
        files[f'drainage/{BASE}/receivers.npz']=(flow,file_identity(flow))
        files[f'restart/{BASE}/terrain-and-drainage.npz']=(packet,file_identity(packet))
        geo=HERE/'survey_r1/out/GEOGRAPHY.npz'
        files[f'restart/{BASE}/geography.npz']=(geo,file_identity(geo))
        control_sources=sorted(HERE.glob('controls_r*/out/NETWORK.json'))
        if control_sources and set(state['saddle_treatment'][0]).intersection({'terrain_guided_tributaries','area_scaled_tributaries'}):
            binding=load_json(control_sources[-1]);lines=control_sources[-1].with_name('TRIBUTARIES.npz')
            if not lines.exists():lines=store/f'drainage/{BASE}/curved-tributary-bed-grades.npz'
            assert binding['terrain']==file_identity(source) and binding['controls']==file_identity(lines)
            files[f'drainage/{BASE}/curved-tributary-bed-grades.npz']=(lines,file_identity(lines))
        summary=dict(vrt=dest,physical_blocks=blocks,ruled_block='19/63',native_ruled=int(signed.sum()),
                  signed_fine_samples=signed_blocks['19/63']['samples'],signed_area_km2=signed_blocks['19/63']['area_km2'],
                  dry_samples=sum(row['samples'] for row in blocks.values()),dry_area_km2=sum(row['area_km2'] for row in blocks.values()),
                  marine_fine_samples=int(marine.sum()*h*w),native_marine=p[marine].tolist(),tiles=len(tiles),registered_grade='R19 with D-111',registry=declared.record()['registry_sha256'])
        geometry=tmp/'tile-geometry.json';write(geometry,dict(**summary,tiles_info=tiles,geography_source=state['geography'],
                 bounds=[*lo.tolist(),*hi.tolist()],pitch_m=state['max_cell_m'],carve=file_identity(source)))
        files[f'restart/{BASE}/tile-geometry.json']=(geometry,file_identity(geometry))
        receipt=publish(store,BATCH,files,summary,policy,tmp)
        assert all(file_identity(store/path)==identity for path,(_,identity) in files.items())
    write(args.out/'PUBLISHED.json',dict(status='PASS',release=receipt,**summary))
if __name__=='__main__':dispatch(main)
