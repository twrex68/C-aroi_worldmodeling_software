"""Reopen completed height and water rasters, independently bind native ownership and trace every raw route."""
import argparse
from collections import Counter
import hashlib
import json
import math
import os
from pathlib import Path
import traceback
import numpy as np
from scipy import ndimage
import cearoi_metric_v1 as planet
from cearoi_native_geom_v1 import NativeTransform
from world_model.district_descriptors_v5 import generated_metric_summary
from world_model.lp_district_window import INPUTS
from world_model.lp_level_plain_bindings import MASKS
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
from terrain import HERE,PLAN,profile,TRANSFORM,TRANSFORM_SHA,checked_sha

def check_one(tile,build,root,tr,mask,marine,classes,ranges):
    box=tile['native_bbox'];declared.require_inside('lp',box,root=root)
    blob=build/(tile['id']+'.npz');assert file_identity(blob)==tile['blob']
    with np.load(blob) as src:
        land,water,stored,lat,lon=[src[k] for k in ('land_height_m','water_surface_m','receiver','latitude','longitude')]
    dry=np.isfinite(land);wet=np.isfinite(water)
    assert (dry^wet).all() and (water[wet]==0).all() and (land[dry]>0).all() and (stored[wet]==-1).all()
    h,w=land.shape;f=tile['frame'];assert [h,w]==tile['shape'] and (h,w)==(f['H'],f['W'])
    lat0,lon0=tr.latlon(box[0],box[1]);lat1,lon1=tr.latlon(box[0]+1,box[1]+1)
    ny=np.floor((lat-lat0)/(lat1-lat0)+box[0]+.5).astype(int)
    nx=np.floor((lon-lon0)/(lon1-lon0)+box[1]+.5).astype(int)
    b=tuple(map(int,tile['block'].split('/'))); ar=mask[b]
    # Signed native blocks have 96 rows/columns and block keys are zero-based.
    from world_model.lp_level_plain_bindings import AcceptedPlains
    top,left,bottom,right=check_one.block_bounds[b]
    assert [int(ny.min()),int(nx.min()),int(ny.max()+1),int(nx.max()+1)]==box
    assert (ar[(ny-top)[:,None],(nx-left)[None,:]][dry]==1).all()
    golden=classes[ny[:,None],nx[None,:]]
    assert (golden[dry]==12).all() and marine[ny[:,None],nx[None,:]][wet].all()
    assert list(np.unique(ny))==list(range(box[0],box[2])) and list(np.unique(nx))==list(range(box[1],box[3]))
    np.testing.assert_allclose(lat,f['lat_n']-(np.arange(h)+.5)*f['dlat_deg'],atol=2e-11,rtol=0)
    np.testing.assert_allclose(lon,f['lon_w']+(np.arange(w)+.5)*f['dlon_deg'],atol=2e-11,rtol=0)
    dy=planet.KM_PER_DEG*1000*f['dlat_deg'];dx=planet.KM_PER_DEG*1000*f['dlon_deg']*np.cos(np.radians(lat))
    assert .0<dy<=50.0000001 and np.all((dx>0)&(dx<=50.0000001))
    z=np.where(dry,land,water)
    idx=np.arange(z.size).reshape(h,w);pad=np.pad(z,1,constant_values=np.nan)
    best=np.zeros_like(z);dest=idx.copy()
    for v,u in ((0,1),(1,0),(-1,0),(0,-1),(-1,-1),(1,1),(-1,1),(1,-1)):
        step=(z-pad[1+v:1+v+h,1+u:1+u+w])/np.hypot(v*dy,u*dx[:,None])
        use=(step>best)&dry;best[use]=step[use];dest[use]=idx[use]+v*w+u
    assert np.all(best[dry]>0) and np.all((stored[dry]>=0)&(stored[dry]<z.size))
    assert (z.ravel()[stored[dry]]<z[dry]).all()
    for links in (dest.ravel(),np.where(wet,idx,stored).ravel()):
        for _ in range(z.size.bit_length()):links=links[links]
        assert wet.ravel()[links].all()
    axis=1 if tile['shore'] in 'NS' else 0
    n=(h,w)[axis];cuts=np.rint(np.linspace(0,n-1,math.ceil((n-1)/240)+1)).astype(int)
    rows=np.flatnonzero(wet[:,0]) if axis==1 else None
    if axis==1:
        coast_row=int(rows[0]);baseline=np.maximum(abs(np.arange(h)-coast_row)-.5,0.)*dy*.00006
        for cut in cuts:np.testing.assert_allclose(z[:,cut],baseline*(.998+.004*cut/(w-1)),rtol=1e-7,atol=1e-8)
    else:
        coast_col=int(np.flatnonzero(wet[0])[0]);steps=np.maximum(abs(np.arange(w)-coast_col)-.5,0.)
        for cut in cuts:np.testing.assert_allclose(z[cut],steps*dx[cut]*.00006,rtol=1e-7,atol=1e-8)
    core=dry.copy();core[:21]=core[-21:]=False;core[:,:21]=core[:,-21:]=False
    met=generated_metric_summary(z,core,f)['metrics']
    assert all(met[k]==tile['measures'][k] and lo<=met[k]<=hi for k,(lo,hi) in ranges.items())
    area=float((dry*dx[:,None]).sum()*dy/1e6)
    assert abs(area-tile['dry_area_km2'])<1e-8 and int(dry.sum())==tile['dry_samples'] and int(wet.sum())==tile['marine_stage_samples']
    assert tile['seam_samples']==max(len(cuts)-2,0)*(h,w)[1-axis]
    return dict(tile,build=build.parent.name,independent_raw_routes=True,exact_panel_joins=True,verified_native_class=True)

def run(out):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    from world_model.lp_level_plain_bindings import AcceptedPlains
    check_one.block_bounds={key:rec['bbox_yx'] for key,rec in AcceptedPlains().blocks.items()}
    checked_sha(root/TRANSFORM,TRANSFORM_SHA);tr=NativeTransform.from_json(root/TRANSFORM)
    ranges=profile()['referee_ranges'];path=root/INPUTS['partition'][0];checked_sha(path,INPUTS['partition'][1])
    with np.load(path) as src:classes=src['cls'];ids=src['lake_id']
    mp=HERE.parents[1]/MASKS[0];checked_sha(mp,MASKS[1])
    with np.load(mp) as src:masks=dict(zip(map(tuple,src['block_yx']),src['cells'],strict=True))
    plan=load_json(PLAN);ocean=(classes==0)&(ids==0);del ids
    # The entire D120 overlay lies north of the reserved strip and cannot alter any of these tiles.
    anchor=tuple(plan['marine_anchor']);labels,_=ndimage.label(ocean);marine=labels==labels[anchor];del labels,ocean
    chunks=[(HERE/j/'out') for j in os.environ['LP_DL_BUILD'].split(',')]
    ready=dict(tiles=[],rejected=[],failures=[],builds=[])
    for folder in chunks:
        built=load_json(folder/'BUILD.json');assert built['plan']==file_identity(PLAN)
        ready['builds'].append(dict(owner=folder.parent.name,source=file_identity(folder/'BUILD.json'),planned=built['total']))
        ready['rejected'].extend(built['held']);ready['failures'].extend(built['failures'])
        for row in built['built']:
            ready['tiles'].append(check_one(row,folder,root,tr,masks,marine,classes,ranges))
    assert ready['tiles'] and len({t['id'] for t in ready['tiles']})==len(ready['tiles'])
    ready['status']='PASS'
    (out/'READY.json').write_text(json.dumps(ready,allow_nan=False)+'\n',encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True)
    a,_=p.parse_known_args();a.out.mkdir(exist_ok=True,parents=True)
    try:run(a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
