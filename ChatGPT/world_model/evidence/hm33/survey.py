"""Recover the eight reviewed geologies, their actual summit ink, water contacts and destination rulings."""
import os
from pathlib import Path
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from cearoi_native_geom_v1 import NativeTransform
from cearoi_metric_v1 import plains_height_m
from world_model.lp_district_window import INPUTS, RF
from world_model.lp_river_meanders import TRANSFORM,TRANSFORM_SHA
from world_model.lp_ruled_terrain import RuledTerrainPatches
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.evidence.ro28.region import sphere,km,source_summits,RANGES,ROUGH

HERE=Path(__file__).resolve().parent
EV=HERE.parent
WHOLE=[0,0,7572,8192]


def global_coast(ocean):
    rr=[];cc=[]
    for dy,dx in ((-1,0),(1,0),(0,-1),(0,1)):
        y,x=np.where(ocean[1:-1,1:-1]&~ocean[1+dy:ocean.shape[0]-1+dy,1+dx:ocean.shape[1]-1+dx])
        rr.extend(y+1+dy/2);cc.extend(x+1+dx/2)
    return np.column_stack((rr,cc))


def main(args):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',WHOLE,root=data)
    controls=EV/'xp27/patches_r1/out/PATCHES.json';doc=load_json(controls)
    patches=RuledTerrainPatches(doc)
    part=data/INPUTS['partition'][0];checked_sha(part,INPUTS['partition'][1])
    tr=NativeTransform.from_json(data/TRANSFORM);checked_sha(data/TRANSFORM,TRANSFORM_SHA)
    old=load_json(EV/'co28/plan_r1/out/TILES.json')
    boxes=[r['box'] for r in old['existing']]+[r['native_bbox'] for r in old['tiles']]
    for cohort in ('cj30/survey_r2','nj30/survey_r1','la33/survey_r1'):
        records=load_json(EV/cohort/'out/CONTACTS.json')['contacts']
        boxes += [r.get('owner_box',r.get('owner')) for r in records]
    boxes += [r['native_bbox'] for r in load_json(EV/'dl29/census_r1/out/TILES.json')['tiles']]
    with np.load(part) as f:
        cls=f['cls'];lid=f['lake_id']
    marine_labels,_=ndimage.label(np.isin(cls,[0,1])&(lid==0))
    ocean=marine_labels==np.bincount(marine_labels.ravel())[1:].argmax()+1
    del marine_labels
    perimeter=global_coast(ocean);coast=cKDTree(sphere(tr,*perimeter.T))
    with np.load(data/RANGES) as f:
        rid=f['range_id'];lone=f['lone_mnt']|f['amb_mnt']
    labels,_=ndimage.label(lone,structure=np.ones((3,3)));del lone
    areas=np.bincount(labels.ravel())
    with np.load(data/ROUGH) as f:rough=f['region_id']
    registry=load_json(EV.parent/'obligations/REGISTRY.json')['obligations']
    def consts():
        for r in registry:
            if r['status']=='CURRENT' and r['obligation_id'].startswith(('OBL-R127-1-P','OBL-R127-1-L','OBL-R128-1-L')):
                yield r
    def leaves(loc):
        if loc and loc['type']=='any_of':
            for sub in loc['locators']:yield from leaves(sub)
        elif loc:yield loc
    catch=np.zeros(cls.shape,bool);labels_required={}
    for r in consts():
        for loc in leaves(r['locator']):
            if loc['type']=='bbox':
                y,x,h,w=loc['yxyx'];catch[y:h,x:w]=1
            elif loc['type']=='npz_label':
                labels_required.setdefault((loc['path'],loc['key']),set()).update(loc['values'])
    for (path,key),values in labels_required.items():
        with np.load(data/path) as f:
            catch |=np.isin(f[key],list(values))
    rows=[]
    for (by,bx),(code,mask) in sorted(patches.blocks.items()):
        top,left=96*by,96*bx
        pad=40
        a,b=top-pad,left-pad;c,d=top+mask.shape[0]+pad,left+mask.shape[1]+pad
        box=[a,b,c,d];declared.require_inside('lp',box,root=data)
        yy,xx=np.indices((c-a,d-b)); yy+=a;xx+=b
        yx=np.s_[a:c,b:d]; sl=np.s_[pad:pad+96,pad:pad+96]
        land=(cls[yx]>=4)&(lid[yx]==0)
        patch=np.zeros_like(land);patch[sl]=mask
        assert np.all(land[patch]) and not np.any(rid[yx][patch])
        occupied=np.zeros_like(land)
        for y,x,h,w in boxes:
            if y<c and a<h and x<d and b<w:
                occupied[max(a,y)-a:min(c,h)-a,max(b,x)-b:min(d,w)-b]=True
        coastal=km(coast.query(sphere(tr,yy,xx))[0])
        base=plains_height_m(coastal)*np.clip(coastal/90.,0,1)
        step=tr.mean_step_km(float(tr.latlon(top+48,left+48)[0]))
        lead,_=source_summits(data,tr,box,labels[yx],areas,cls[yx],base,rid[yx],step)
        lakes=lid[yx]>0
        bounds=ndimage.binary_dilation(patch,structure=np.ones((3,3)))&~patch
        named_locs=np.argwhere(lakes&bounds)
        sea_faces=int(np.sum(ndimage.binary_dilation(patch)&ocean[yx]))
        fresh_faces=int(np.sum(ndimage.binary_dilation(patch)&~land&~ocean[yx]))
        nearest=ndimage.distance_transform_edt(~np.isin(cls[yx],[4,5,6]),sampling=step)[patch]
        components,count=ndimage.label(patch)
        local_peak=np.unique(labels[yx][np.isin(cls[yx],[5]) & (labels[yx]>0)])
        stores=args.out/f'{by}-{bx}.npz'
        np.savez_compressed(stores,bbox=box,patch=patch,form=np.uint8(code),land=land,classes=cls[yx],lake=lid[yx],rough=rough[yx],
                protected_basin=catch[yx],previous=occupied,marine=ocean[yx],base=base,coast_km=coastal,
                source_summit_m=lead,stamp_id=labels[yx],range_id=rid[yx],step_km=step)
        rows.append(dict(block=f'{by}/{bx}',form=doc['codes'][str(code)],cells=int(patch.sum()),components=count,
               historical_terrain_overlap=int((patch&occupied).sum()),specific_catchment=int((patch&catch[yx]).sum()),
               marine_edge_cells=sea_faces,fresh_edge_cells=fresh_faces,adjacent_lake_ids=np.unique(lid[yx][lakes&bounds]).tolist(),
               source_stream_edge_cells=int(np.sum(bounds&(cls[yx]==3))),neighbour_class=dict(zip(map(str,np.unique(cls[yx][bounds]).tolist()),
                           np.unique(cls[yx][bounds],return_counts=True)[1].tolist())),
               min_marine_km=float(coastal[patch].min()),max_marine_km=float(coastal[patch].max()),
               closest_mapped_relief_km=[float(nearest.min()),float(nearest.max())],
               summit_components_in_frame=local_peak.tolist(),rough_region_at_patch=np.unique(rough[yx][patch]).tolist(),
               sources=file_identity(stores)))
    write(args.out/'SITES.json',dict(rows=rows,ruled_native=sum(i['cells'] for i in rows),
          authoritative_patch=file_identity(controls),registry=declared.record()['registry_sha256']))


if __name__=='__main__':
    dispatch(main)
