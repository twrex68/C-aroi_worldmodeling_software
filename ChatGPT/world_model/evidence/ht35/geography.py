"""Intersect the new terrestrial drainage with exact northern fjord grids and all directed fjord profiles."""
import os
from pathlib import Path
from xml.etree import ElementTree
import numpy as np
import rasterio
from rasterio.windows import Window
from pyproj import Transformer
from scipy import ndimage
from scipy.spatial import cKDTree
from cearoi_native_geom_v1 import NativeTransform
from world_model.evidence.nr34.export import SR
from world_model.evidence.wa33.common import POLICY,dispatch,write
FJORD_SOURCE='v3_new_world/modeling/intermediates/rf1/fjord_districts_20261002_v1/fjord_districts.npz'
FJORD_SHA='8e5e2e3a5721a8027445e8001c1f74bd37f4af9b7bf14a46a55d5e0e7da91736'
TRANSFORM='v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json'
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
def counts(values):
    return {str(int(k)):int(v) for k,v in zip(*np.unique(values,return_counts=True))}

def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination'])
    src=HERE/'north_r1/out/NORTH.npz'
    with np.load(src) as f: data={k:f[k] for k in f}
    b=data['bbox'];declared.require_inside('lp',b.tolist(),root=root)
    rid=data['ranges'];cl=data['classes'];dry=data['dry'];sea=data['marine'];signed=data['signed']
    source=HERE.parent/'hm33/survey_r1/out/22-53.npz'
    with np.load(source) as f: site_box=f['bbox'];stamp=f['stamp_id'];lone=stamp==153
    native_fj=root/FJORD_SOURCE;assert file_identity(native_fj)['sha256']==FJORD_SHA
    with np.load(native_fj) as f:old_fjord=f['lp'][b[0]:b[2],b[1]:b[3]].copy()
    candidates=dry&(cl==12)&(rid==0)
    start=frozenset(map(tuple,np.argwhere(lone)+site_box[:2]))
    for y,x in start:
        if (np.array([y,x])>=b[:2]).all() and (np.array([y,x])<b[2:]).all():candidates[y-b[0],x-b[1]]=False
    lab,n=ndimage.label(candidates);ids=np.unique(lab[signed]);assert len(ids)==1 and ids[0]
    keep=lab==ids[0];assert not np.any(signed&~keep)
    sea&=ndimage.binary_dilation(keep)
    assert sea.any()
    active=keep|sea;pts=np.argwhere(active)+b[:2]
    tr=NativeTransform.from_json(root/TRANSFORM)
    lat0,lon0=np.array(tr.latlon(0,0));lat1,lon1=np.array(tr.latlon(1,1));sy=lat1-lat0;sx=lon1-lon0
    def ll(y,x):return lon0+sx*x,lat0+sy*y
    master=store/load_json(HERE.parent/'fc35/arcgis_r2/out/ARCGIS.json')['source']
    with rasterio.open(master) as ds:
        tf=Transformer.from_crs(SR,ds.crs,always_xy=True);rev=Transformer.from_crs(ds.crs,SR,always_xy=True)
    xx=pts[:,1];yy=pts[:,0]
    borders=[]
    for s in np.linspace(-.5,.5,5):
        for x,y in ((xx+s,yy-.5),(xx+s,yy+.5),(xx-.5,yy+s),(xx+.5,yy+s)):
            borders.append(tf.transform(*ll(y,x)))
    borders=np.asarray(borders);mn=borders.min(axis=0)-120.;mx=borders.max(axis=0)+120.
    stack=[master];visited=set();sources=set()
    while stack:
        p=stack.pop().resolve()
        if p in visited:continue
        visited.add(p)
        if p.suffix.lower()!='.vrt':sources.add(p);continue
        for el in ElementTree.parse(p).findall('.//VRTRasterBand[1]/*/SourceFilename'):
            stack.append((p.parent/Path(el.text)) if int(el.get('relativeToVRT',0)) else Path(el.text))
    min_gap=np.inf;valid_hits={};projected_contacts=[]
    hit_native=np.zeros_like(active)
    for p in sorted(sources):
        with rasterio.open(p) as ds:
            left,bottom,right,top=ds.bounds
            gap=np.hypot(np.maximum(0,np.maximum(mn[0]-right,left-mx[0])),np.maximum(0,np.maximum(mn[1]-top,bottom-mx[1])))
            min_gap=min(min_gap,float(gap.min()))
            if gap.min()>0:continue
            ix=np.flatnonzero(gap==0);a=ds.transform
            assert a.e<0 and a.a>0 and a.b==a.d==0
            hits=0
            for iy in range(0,ds.height,256):
                for jx in range(0,ds.width,256):
                    h=min(256,ds.height-iy);w=min(256,ds.width-jx)
                    west=a.c+a.a*jx;north=a.f+a.e*iy
                    sel=(mn[0,ix]<=west+a.a*w)&(mx[0,ix]>=west)&(mn[1,ix]<=north)&(mx[1,ix]>=north+a.e*h)
                    if not np.any(sel):continue
                    z=ds.read(window=Window(jx,iy,w,h),masked=True);finite=np.any(~np.ma.getmaskarray(z)&np.isfinite(z.data),axis=0)
                    r,c=np.nonzero(finite);px=west+a.a*(c+.5);py=north+a.e*(r+.5)
                    X,Y=rev.transform(px,py)
                    rows=np.floor((Y-lat0)/sy+.5).astype(int)-b[0];cols=np.floor((X-lon0)/sx+.5).astype(int)-b[1]
                    inside=(rows>=0)&(rows<keep.shape[0])&(cols>=0)&(cols<keep.shape[1]);r0=rows[inside];c0=cols[inside]
                    take=active[r0,c0];hit_native[r0[take],c0[take]]=True
                    hits+=int(take.sum())
            projected_contacts.append(str(p.relative_to(store.resolve())))
            if hits:valid_hits[str(p.relative_to(store.resolve()))]=hits
    route=data['course'];basegeo=data['geology'];step=data['step_km']
    profile=store/'drainage/fjords/s13/carve-profiles-v1.npz'
    with np.load(profile) as f:
        line=f['native_yx'];bounds=f['feature_offsets'];names=f['feature_id'];widths=f['width_m']
    ij=np.isfinite(line).all(axis=1);kdt=cKDTree(line[ij]*step)
    d,i=kdt.query(pts*step);index=np.flatnonzero(ij)[i];parent=np.searchsorted(bounds,index,side='right')-1
    margin=d-np.linalg.norm(step)*.5-widths[index]/2000.
    near=margin<1.;native_near=np.zeros_like(active);native_near[tuple((pts[near]-b[:2]).T)]=True
    records=[dict(feature=str(names[k]),nearest_km=float(d[parent==k].min()),throat_native_overlap=int(np.sum(near&(parent==k)))) for k in np.unique(parent[near])]
    wetlatlon=[tr.latlon(*p) for p in np.argwhere(sea)+b[:2]]
    np.savez_compressed(args.out/'CONTACT.npz',**{**data,'dry':keep,'marine':sea},source_fjord=old_fjord,existing_fine_contact=hit_native,fjord_throat_guard=native_near)
    write(args.out/'GEOGRAPHY.json',dict(status='PASS',dry=int(keep.sum()),marine=int(sea.sum()),signed=int(signed.sum()),excluded_native=int((dry&~keep).sum()),
        source_classes=counts(cl[dry]),dry_geology=counts(basegeo[keep]),rough=counts(data['rough'][keep]),historical_fjord_district=counts(old_fjord[keep]),
        polar_master=str(master.relative_to(store)),sources=len(sources),minimum_enlarged_rectangle_gap_m=float(min_gap),
        overlapping_source_filenames=projected_contacts,finite_file_samples=valid_hits,old_assigned_native=int(hit_native.sum()),
        proximity_to_curated_throats=records,proximity_screen_native=int(native_near.sum()),minimum_to_directed_profile_km=float(d.min()),
        terminal_wgs_like_cearoi=np.asarray(wetlatlon).tolist(),payload=file_identity(args.out/'CONTACT.npz')))
if __name__=='__main__':dispatch(main)
