"""Construct and independently reopen the southeastern glacial trough and a two-dimensional local shelf edge."""
import argparse
import json
import os
from pathlib import Path
import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.transform import from_origin
from rasterio.windows import Window
from scipy.ndimage import map_coordinates
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from shelf import Shelf,project,inverse
from survey import HERE,EV,NATIVE,TRANSFORM

NODATA=-9999.
GRID='terrain/fjords/r13-2/southeastern-trough-and-shelf-edge-250m.tif'
INDEX='restart/fjords/r13-2/southeastern-trough-and-shelf-edge.json'
GUIDE='drainage/fjords/r13-2/outer-shelf-centreline-and-face.npz'

def save(path,obj):
    path.write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n',encoding='utf-8')

def inputs():
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    policy=load_json(EV/'rg28/EXTERNAL_RETENTION.json')
    store=Path(policy['destination'])
    meta=load_json(store/'restart/fjords/r13-2/revised-grid.json')
    manifest=load_json(store/'releases/r13-revised-shore-and-trough-2.json')
    assert file_identity(store/meta['products']['shelf'])==manifest['files'][meta['products']['shelf']]
    tf=NativeTransform.from_json(data/TRANSFORM)
    with np.load(store/meta['products']['shelf']) as f,np.load(HERE/'route_r1/out/OCEAN_ROUTE.npz') as r,np.load(HERE/'region_r2/out/REGION.npz') as g:
        old={k:f[k] for k in ('along_m','across_m','bed_m','axis')}
        model=Shelf(tf,meta,old,r,g)
    return data,policy,store,meta,model

def marine_mask(data,store):
    with np.load(data/NATIVE) as f:
        sea=(f['cls']<=1)&(f['lake_id']==0)
    for body in (1,2):
        info=load_json(store/f'restart/fjords/r13-{body}/revised-grid.json')
        with np.load(store/info['products']['native']) as f:
            y,x=f['origin_yx'];h,w=f['wet'].shape
            sea[y:y+h,x:x+w]=f['wet']
    return sea

def sampled(ds,pts):
    return np.array(list(ds.sample(pts,indexes=[1,2,3])))

def verify(ds,model):
    vals=sampled(ds,model.xy)
    wet=vals[:,0]!=NODATA
    # The retained R13 data occupy the joining face in the original chart.
    k=(model.arc>=1500)&(model.arc<model.arc[-1]-1000)
    gaps=np.flatnonzero(k&~wet)
    if len(gaps):raise ValueError(f'Axis lacks independently readable terrain at {len(gaps)} stations from {model.arc[gaps[0]]} to {model.arc[gaps[-1]]} m')
    assert np.all(vals[k,1]==0) and np.all(vals[k,0]<-190)
    j=int(np.argmin(abs(model.arc-model.br)))
    assert vals[j,2]-vals[j,0]>100.
    edges=[]
    for offset in (-38000.,0.,38000.):
        p=model.xy+offset*model.normal
        centre=model.br+12000*np.sin(offset/33000)+.1*offset
        pick=[np.argmin(abs(model.arc-centre-d)) for d in [-10000.,-5000.,5000.,10000.]]
        z=sampled(ds,p[pick])[:,2];assert np.all(z!=NODATA),(offset,z)
        g1=float((z[0]-z[1])/5);g2=float((z[2]-z[3])/5)
        assert abs(g1)<3. and g2>7.,(offset,g1,g2)
        edges.append(dict(cross_m=offset,inner_shelf_fall_m_per_km=g1,outer_slope_fall_m_per_km=g2))
    lat,lon=inverse(*model.xy[j])
    return dict(validated_axis_stations=int(k.sum()),axis_gaps=0,stage_m=0,
                local_break_lat=float(lat),local_break_lon=float(lon),axis_to_local_break_km=float(model.arc[j]/1000),
                axial_bed_at_break_m=float(vals[j,0]),surrounding_shelf_at_axis_m=float(vals[j,2]),
                measured_incision_at_break_m=float(vals[j,2]-vals[j,0]),break_transects=edges)

def main(work,out):
    data,policy,store,meta,model=inputs()
    if work.parent.name.startswith('face'):
        from face import check
        return check(work,out,store,meta,model,save)
    if work.parent.name.startswith('northview'):
        from northgis import write
        return write(work,out,data,policy,store,save)
    if work.parent.name.startswith('verify'):
        doc=load_json(store/INDEX);manifest=load_json(store/'releases/r13-southeastern-shelf-edge-v1.json')
        for k,v in manifest['files'].items():assert file_identity(store/k)==v
        with rasterio.open(store/GRID) as ds:
            checks=verify(ds,model)
            assert ds.res==(250.,250.) and checks==doc['physical_readback']
            wetmap=marine_mask(data,store);count=0
            for _,win in ds.block_windows(1):
                b=ds.read(window=win);occupied=b[0]!=NODATA
                if not occupied.any():continue
                i,j=np.where(occupied)
                x=ds.transform.c+(win.col_off+j+.5)*250
                y=ds.transform.f-(win.row_off+i+.5)*250
                nat,_=model.chart(x,y);iy,ix=np.floor(nat+.5).astype(int).T
                assert np.all(wetmap[iy,ix]) and np.all(b[1,occupied]==0) and np.all(b[0,occupied]<0)
                count+=len(i)
            assert count==doc['wet_cell_count']
        with np.load(store/GUIDE) as f:
            np.testing.assert_array_equal(f['signed_face_bed_m'],model.seam[model.valid])
            np.testing.assert_array_equal(f['signed_face_across_m'],model.fixed)
        save(out/'VERIFIED.json',dict(status='PASS',cells=count,face_samples=len(model.fixed),**checks))
        return
    sea=marine_mask(data,store)
    old=load_json(EV/'nc29/present_r5/out/GIS.json')
    protected=load_json(store/old['release'])['summary']
    base=old['corrected_wet_mosaic']
    assert file_identity(store/base)==load_json(store/old['corrected_wet_index'])['canonical_vrt_identity']
    master=next(s for s in old['sources'] if 'R13-2' in s['file'])['file']
    with rasterio.open(store/master) as example:
        crs=example.crs
        testlat,testlon=inverse(*model.xy[0])
        from rasterio.warp import transform
        xx,yy=transform('+proj=longlat +R=10512070 +no_defs',crs,[testlon],[testlat])
        assert np.hypot(xx[0]-model.xy[0,0],yy[0]-model.xy[0,1])<.001
    other=[base]+[q['file'] for q in old['sources'] if 'R13-2-' not in q['file']]
    # Only open products that could intersect this chart.
    layers=[]
    xmin,ymin,xmax,ymax=model.bounds
    for fn in other:
        ds=rasterio.open(store/fn)
        if ds.bounds.right<xmin or ds.bounds.left>xmax or ds.bounds.top<ymin or ds.bounds.bottom>ymax:ds.close()
        else:layers.append(ds)
    left=np.floor(xmin/250)*250;top=np.ceil(ymax/250)*250
    h=int(np.ceil((top-ymin)/250));w=int(np.ceil((xmax-left)/250))
    affine=from_origin(left,top,250,250)
    profile=dict(driver='GTiff',width=w,height=h,count=3,crs=crs,transform=affine,nodata=NODATA,dtype='float32',
                 tiled=True,blockxsize=128,blockysize=128,compress='deflate',predictor=3,sparse_ok=True,BIGTIFF='IF_SAFER')
    occupied=0;masked=0
    with rasterio.open(work/'terrain.tif','w',**profile) as dst:
        for i,name in enumerate(('Terrain or bed elevation (m)','Water surface (m)','Regional shelf or slope before glacial incision (m)'),1):
            dst.set_band_description(i,name);dst.set_band_unit(i,'m')
        for _,win in dst.block_windows(1):
            nr,nc=int(win.height),int(win.width);r,c=int(win.row_off),int(win.col_off)
            xx=left+(c+np.arange(nc)+.5)*250;yy=top-(r+np.arange(nr)+.5)*250
            centre=np.array([xx.mean(),yy.mean()])
            if model.tree.query(centre)[0]>64000+np.hypot(nr,nc)*125:continue
            x,y=np.meshgrid(xx,yy)
            nat,ok,b,s,st,off,idx=model.evaluate(x,y)
            iy,ix=np.floor(nat+.5).astype(int).transpose(2,0,1)
            ok &= sea[iy,ix]
            if not ok.any():continue
            # Read the five-by-five reference cells at true 50 m resolution.
            for layer in layers:
                if xx[-1]+125<=layer.bounds.left or xx[0]-125>=layer.bounds.right or yy[0]+125<=layer.bounds.bottom or yy[-1]-125>=layer.bounds.top:continue
                r0=int(round((layer.transform.f-(yy[0]+125))/50));c0=int(round((xx[0]-125-layer.transform.c)/50))
                rs,cs=max(0,r0),max(0,c0);re,ce=min(layer.height,r0+nr*5),min(layer.width,c0+nc*5)
                if re<=rs or ce<=cs:continue
                prior=np.zeros((nr*5,nc*5),bool)
                v=layer.read(1,window=Window(cs,rs,ce-cs,re-rs))
                prior[rs-r0:re-r0,cs-c0:ce-c0]=np.isfinite(v)&(v!=layer.nodata)
                guard=prior.reshape(nr,5,nc,5).any(axis=(1,3))
                masked+=int((guard&ok).sum());ok &= ~guard
            if ok.any():
                tile=np.full((3,nr,nc),NODATA,'float32')
                tile[0,ok]=b[ok];tile[1,ok]=0;tile[2,ok]=s[ok]
                assert np.all(tile[0,ok]<0)
                dst.write(tile,window=win);occupied+=int(ok.sum())
    for layer in layers:layer.close()
    with rasterio.open(work/'terrain.tif') as ds:checks=verify(ds,model)
    guide=work/'control.npz'
    np.savez_compressed(guide,axis_projected_xy=model.xy,geodesic_station_m=model.arc,
                        marine_clearance_screen_m=model.clearance,halfwidth_m=model.width,
                        signed_face_across_m=model.fixed,signed_face_bed_m=model.seam[model.valid],
                        signed_face_previous_step_m=model.dz,outer_break_axis_station_m=model.br)
    doc=dict(terrain=GRID,restart=INDEX,controls=GUIDE,registry=declared.record()['registry_sha256'],
             wet_cell_count=occupied,protected_cells_left_to_existing_terrain=masked,original_sill_m=-170,
             original_chart=meta['products']['restart'],geodesic_length_beyond_original_face_km=float(model.arc[-1]/1000),
             physical_readback=checks,
             design='Modeled local shelf edge on the outer, broad-water approach. The regional front crosses both lateral flanks and the valley. Absolute depth, front shape and position are construction choices; parcel is available for joining to the regional ocean.',
             reference='Arndt et al. (2015), doi:10.1002/2015GC005931, and The Cryosphere (2020), doi:10.5194/tc-14-4475-2020. Reference for Arctic cross-shelf form and order of relief. No imported marine heights.')
    save(work/'index.json',doc)
    items={GRID:work/'terrain.tif',GUIDE:guide,INDEX:work/'index.json'}
    rec=publish(store,'r13-southeastern-shelf-edge-v1',{k:(p,file_identity(p)) for k,p in items.items()},doc,policy,work)
    save(out/'BUILT.json',dict(status='PASS',release=rec,**doc))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('work','out'):p.add_argument('--'+k,type=Path,required=True)
    a,_=p.parse_known_args();a.out.mkdir(parents=True,exist_ok=True);a.work.mkdir(parents=True,exist_ok=True)
    try:main(a.work,a.out)
    except Exception:
        import traceback
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
