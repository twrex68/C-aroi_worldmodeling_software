"""Search beyond the block crops for actual water stages and intervening physical terrain."""
import os
from pathlib import Path

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from cearoi_native_geom_v1 import NativeTransform

from world_model.evidence.ro28.region import sphere,km,RANGES,ROUGH
from world_model.evidence.wa33.common import POLICY,NET,prior,dispatch,write
from world_model.lp_district_window import INPUTS,rift_window
from world_model.lp_mega_rivers import REFERENCE,fitting_edge,_segment_cells
from world_model.lp_river_meanders import TRANSFORM,TRANSFORM_SHA
from world_model.lp_terrain_bindings import LPGeologyMap,checked_sha
from world_model.obligations import declared
from world_model.safe_io import load_json

HERE=Path(__file__).resolve().parent
EV=HERE.parent


def leaves(loc):
    if loc is None:return
    if loc['type']=='any_of':
        for v in loc['locators']:yield from leaves(v)
    else:yield loc


def main(args):
    root=Path(os.environ['CEAROI_ROOT']);whole=[0,0,7572,8192]
    declared.require_inside('lp',whole,root=root)
    checked_sha(root/TRANSFORM,TRANSFORM_SHA)
    tr=NativeTransform.from_json(root/TRANSFORM)
    source=root/INPUTS['partition'][0];checked_sha(source,INPUTS['partition'][1])
    with np.load(source) as f: cls=f['cls'];lake=f['lake_id']
    labels,_=ndimage.label((cls<=1)&(lake==0))
    marine=labels==1+np.bincount(labels.ravel())[1:].argmax()
    del labels,lake
    valid=cls==12;del cls
    with np.load(root/RANGES) as f:valid&=f['range_id']==0
    with np.load(root/ROUGH) as f:valid&=f['region_id']==0
    geology=LPGeologyMap.load()
    for y in range(0,valid.shape[0],95):
        yy,xx=np.ogrid[y:min(y+95,valid.shape[0]),0:valid.shape[1]]
        valid[y:y+len(yy)]&=geology.sample(yy,xx)==0
    # Keep the signed historic P9/P1 and other catchment controls associated with
    # these source masks out of surrounding constructed plain.
    entries={}
    for r in load_json(EV.parent/'obligations/REGISTRY.json')['obligations']:
        if r['status']!='CURRENT' or not r['obligation_id'].startswith(('OBL-R127-1-P','OBL-R127-1-L','OBL-R128-1-L')):
            continue
        for loc in leaves(r['locator']):
            if loc['type']=='bbox':
                a,b,c,d=loc['yxyx'];valid[a:c,b:d]=False
            if loc['type']=='npz_label':
                entries.setdefault((loc['path'],loc['key']),set()).update(loc['values'])
    for (p,k),values in entries.items():
        with np.load(root/p) as f: valid[np.isin(f[k],list(values))]=False
    old=load_json(EV/'co28/plan_r1/out/TILES.json')
    boxes=[r['box'] for r in old['existing']]+[r['native_bbox'] for r in old['tiles']]
    for cohort in ('cj30/survey_r2','nj30/survey_r1','la33/survey_r1'):
        contacts=load_json(EV/cohort/'out/CONTACTS.json')['contacts']
        boxes.extend(r.get('owner_box',r.get('owner')) for r in contacts)
    boxes.extend(r['native_bbox'] for r in load_json(EV/'dl29/census_r1/out/TILES.json')['tiles'])
    for a,b,c,d in boxes:valid[a:c,b:d]=False
    checked_sha(HERE.parents[3]/REFERENCE['path'],REFERENCE['sha256'])
    edgepoints=[]
    for edge in load_json(HERE.parents[3]/REFERENCE['path'])['edges']:
        fit,_=fitting_edge(HERE.parents[3],edge)
        line=np.asarray(fit['native_yx'])
        c=np.unique(np.concatenate([_segment_cells(a,b)[0] for a,b in zip(line,line[1:])]),axis=0)
        edgepoints.append(c)
    river=np.unique(np.concatenate(edgepoints),axis=0);valid[tuple(river.T)]=False
    # Adding the whole signed mask to its surrounding available classes models
    # exits at any real boundary. Edge contacts remain physically four-sided.
    sites={};rift_edges={}
    rift_path=root/INPUTS['rift_floor'][0];checked_sha(rift_path,INPUTS['rift_floor'][1])
    for row in load_json(HERE/'survey_r1/out/SITES.json')['rows']:
        k=row['block']
        with np.load(HERE/f'survey_r1/out/{k.replace("/","-")}.npz') as f:
            patch=f['patch'];p=np.argwhere(patch)+f['bbox'][:2];sites[k]=p
            rift=rift_window(rift_path,f['bbox'].tolist())
            rift_edges[k]=sum(int((patch&np.roll(rift,(dy,dx),(0,1))).sum()) for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)))
            assert not (f['previous']&f['patch']).any() and not (f['protected_basin']&f['patch']).any()
            valid[tuple(p.T)]=True
    labels,n=ndimage.label(valid);del valid
    bounds=(ndimage.binary_dilation(marine)&~marine)
    oceans=np.unique(labels[bounds]);oceans=oceans[oceans>0]
    shores=np.argwhere(ndimage.binary_dilation(~marine)&marine)
    del marine,bounds
    controls={'marine':shores,'authored river (guide only)':river}
    records=load_json(EV/'bn26/probe_r2/out/GEOMETRY.json')['source_records']
    for name in ('wuran','osul','carrand','saral'):
        a=records[name];path=root/a['path'];checked_sha(path,a['sha256'])
        with np.load(path) as q: y,x=q['cell_y'],q['cell_x']
        wet=np.zeros(a['shape'],bool);wet[y,x]=True
        controls[name]=np.argwhere(wet&~ndimage.binary_erosion(wet))+a['origin_yx']
    store=Path(load_json(POLICY)['destination'])
    with np.load(prior(store,'24-74-absolute-water-001',NET)) as q:controls['graded NE river']=q['native_yx']
    trees={k:cKDTree(sphere(tr,*p.T)) for k,p in controls.items()}
    touch={}
    for name,q in controls.items():
        if name=='marine':
            touch[name]=oceans
            continue
        support=[labels[q[:,0]+dy,q[:,1]+dx] for dy,dx in ((1,0),(-1,0),(0,1),(0,-1))]
        found=np.unique(support);touch[name]=found[found>0]
    out=[]
    for key,site in sites.items():
        declared.require_inside('lp',[*site.min(axis=0).tolist(),*(site.max(axis=0)+1).tolist()],root=root)
        anchors=sphere(tr,*site.T);near={}
        ids,ct=np.unique(labels[tuple(site.T)],return_counts=True);assert ids.min()>0
        for name,q in controls.items():
            ds,ix=trees[name].query(anchors);i=np.argmin(ds)
            near[name]=dict(distance_km=float(km(ds[i])),site_yx=site[i].tolist(),control_yx=q[ix[i]].tolist(),
                            reachable_signed_native=int(ct[np.isin(ids,touch[name])].sum()))
        out.append(dict(block=key,owned=int(len(site)),eligible_land_components=len(ids),adjacent_rift_floor_faces=rift_edges[key],contact=near))
    write(args.out/'INLAND.json',dict(status='PASS',sheet_native_yx=whole,scope='whole-sheet four-neighbour path potential via normal land, excluding specific competing terrain and known owner masks. Connectivity screens are prospective and retain no new heights.',rows=out,registry=declared.record()['registry_sha256']))


if __name__=='__main__':
    dispatch(main)
