"""Locate R12-2 reconstruction cells and measure two independent dry coast bearings."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import sys
import traceback

import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from cearoi_native_geom_v1 import NativeTransform
from cearoi_metric_v1 import gc_km

from world_model import lp_mega_rivers
from world_model.lp_district_window import INPUTS, RF, grid_window, native_controls
from world_model.lp_level_plain_bindings import AcceptedPlains
from world_model.lp_plain_blends import PlainBlends
from world_model.lp_ruled_terrain import RuledTerrainPatches
from world_model.lp_terrain_bindings import LPGeologyMap, checked_sha
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE.parent
MODEL = EVIDENCE.parent
ROOT = MODEL.parents[1]
sys.path.extend([str(EVIDENCE/'hc27'), str(EVIDENCE/'bi27')])
from check import PROFILES, source
from blocks import hydro_surfaces, intersect, mountain_interior
RING = EVIDENCE/'lk28/ring_r1/out/RING.npz'
TABLE = EVIDENCE/'xp27/current_r1/out/BLOCK_BINDINGS.json'
SIG = 'c863699505f0aca038eddfc6137c2a61a2892376b1fade19095772eebc7f6d15'
OFFSETS = ((-1,0),(0,-1),(0,1),(1,0))


def distance(tr, y, x, v, w):
    p, l = tr.latlon(y,x)
    q, r = tr.latlon(v,w)
    return gc_km(p,l,q,r)


def shore_faces(cls, dry, mouth):
    """Keep only faces directly adjoining the signed marine cell."""
    y,x=mouth
    assert cls[y,x] in (0,1)
    return [(y+dy,x+dx) for dy,dx in OFFSETS if dry[y+dy,x+dx]]


def routes(part, tr, coords, mouths, pad, witnesses=False):
    top,left=np.minimum(coords.min(axis=0),np.min(mouths,axis=0))-pad
    bottom,right=np.maximum(coords.max(axis=0),np.max(mouths,axis=0))+pad+1
    box=list(map(int,[top,left,bottom,right]))
    cls=grid_window(part,'cls',box)
    lid=grid_window(part,'lake_id',box)
    dry=(cls>=4)&(lid==0)
    dry_y,dry_x=np.where(dry)
    count=len(dry_y)
    ids=np.full(dry.shape,-1,np.int32)
    ids[dry_y,dry_x]=np.arange(count,dtype=np.int32)
    rows,cols,weights=[],[],[]
    for dy,dx in ((0,1),(1,0)):
        y,x=np.where(dry[:dry.shape[0]-dy,:dry.shape[1]-dx]&dry[dy:,dx:])
        rows.append(ids[y,x])
        cols.append(ids[y+dy,x+dx])
        weights.append(distance(tr,y+top,x+left,y+top+dy,x+left+dx))
    a,b,d=map(np.concatenate,(rows,cols,weights))
    graph=coo_matrix((np.r_[d,d],(np.r_[a,b],np.r_[b,a])),shape=(count,count)).tocsr()
    ring_ids=ids[coords[:,0]-top,coords[:,1]-left]
    assert np.all(ring_ids>=0)
    results,aux,proof=[],[],{}
    for branch,(my,mx) in enumerate(mouths):
        faces=shore_faces(cls,dry,(my-top,mx-left))
        if not faces:
            raise ValueError(f'Signed coastal mouth {(my,mx)} has no adjoining dry face')
        face_ids=[ids[v,w] for v,w in faces]
        lengths,preds=dijkstra(graph,indices=face_ids,return_predecessors=True)
        # Actual dry bearings end on the coast face; use half a centre-to-centre step.
        coast_offsets=[float(distance(tr,my,mx,v+top,w+left)*.5) for v,w in faces]
        options=lengths[:,ring_ids]+np.array(coast_offsets)[:,None]
        winner=np.argmin(options,axis=0)
        ring_dist=options[winner,np.arange(len(coords))]
        results.append(ring_dist)
        aux.append(dict(mouth_yx=[my,mx],marine_stage_m=0.0,
                        dry_faces_yx=[[int(v+top),int(w+left)] for v,w in faces],
                        reachable_cells=int(np.isfinite(ring_dist).sum())))
        if witnesses and np.isfinite(ring_dist).any():
            # Verify the shortest and longest among all reachable cells in each crop.
            feasible=np.where(np.isfinite(ring_dist))[0]
            for kind,i in [('first',feasible[np.argmin(ring_dist[feasible])]),
                           ('last',feasible[np.argmax(ring_dist[feasible])])]:
                k=winner[i]
                current=ring_ids[i]
                path=[current]
                while current!=face_ids[k]:
                    current=preds[k,current]
                    assert current>=0
                    path.append(current)
                yy,xx=dry_y[path]+top,dry_x[path]+left
                assert dry[yy-top,xx-left].all()
                assert np.all(np.abs(np.diff(yy))+np.abs(np.diff(xx))==1)
                route_sum=float(np.sum(distance(tr,yy[1:],xx[1:],yy[:-1],xx[:-1]))+coast_offsets[k])
                assert np.isclose(route_sum,ring_dist[i],rtol=2e-12)
                proof[f'coast_{branch+1}_{kind}_yx']=np.stack((yy,xx),axis=1).astype(np.int32)
    return np.vstack(results),aux,proof


def work(out):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    checked_sha(RING,SIG)
    checked_sha(TABLE,load_json(EVIDENCE/'ls27/places_r1/out/PLACES.json')['table_sha256'])
    with np.load(RING,allow_pickle=False) as f:
        coords=f['native_yx']
        area=f['area_km2']
        box=list(map(int,f['lake_native_bbox_yx']))
    reg=Registry(str(data),str(MODEL/'obligations/REGISTRY.json'))
    ids=sorted(r['obligation_id'] for r in reg.check({'bbox':box})['hits'])
    assert 'OBL-R12-2' in ids
    meta=[source(ref)[0] for ref in PROFILES]
    mouths=[p['sea_shore_yx'] for p in meta[0]['native_shore_contacts']]
    assert all(m['native_shore_contacts']==meta[0]['native_shore_contacts']
               and m['water_stage_at_every_sea_mouth_m']==0 for m in meta)
    tf=meta[0]['transform']
    checked_sha(data/tf['path'],tf['sha256'])
    tr=NativeTransform.from_json(data/tf['path'])
    t=load_json(TABLE)
    rows={(r[0],r[1]):dict(zip(t['columns'],r,strict=True)) for r in t['rows']}
    atlas=LPGeologyMap.load()
    native,_=native_controls(data,box,atlas.controls['named_lakes']['lakes'])
    y,x=coords.T
    a,b,c,d=box
    sel=(y-a,x-b)
    fields=atlas.bind(np.arange(a,c)[:,None],np.arange(b,d)[None,:],land=native['land'],
                      rift_floor=native['rift_floor'],fjord_district=native['fjord_district'])
    blends=PlainBlends.load(ROOT,atlas.controls['adjoining_plain_blends']).window(box,native['land'],fields['bound_bits'])
    patches=RuledTerrainPatches.load(ROOT,atlas.controls['ruled_terrain_patches'])
    fields['ruled_form']=patches.window(box,native['land'],fields['bound_bits'],blends['adjoining_plain_blend'])
    fields['adjoining_blend']=blends['adjoining_plain_blend']
    fields.update(AcceptedPlains().window(box)[0])
    fields['river_guide']=lp_mega_rivers.native_window(ROOT,atlas.controls['mega_rivers'],box)[0]['mega_river_guide']
    aux={'rough_id':('uplift_field_20260927_v2_lp/lp_uplift_field.npz','region_id'),
         'range_id':('ranges_20260918_v3/lp_ranges.npz','range_id')}
    for name,(rel,key) in aux.items():
        path=data/(RF+rel)
        checked_sha(path,t['source_sha256'][RF+rel])
        fields[name]=grid_window(path,key,box)
    part=data/INPUTS['partition'][0]
    with np.load(part,allow_pickle=False) as f:
        cls=f['cls']
        ledger_land=f['land_final'][a:c,b:d].copy()
    fields['ledger_land']=ledger_land
    assert np.all(cls[y,x]==12) and np.all(native['named_lake_id'][sel]==0)
    selected={k:np.asarray(v[sel]) for k,v in fields.items()}
    mountain=np.zeros(len(y),bool)
    groups=[]
    for by,bx in sorted(set(zip(y//96,x//96))):
        selb=(y//96==by)&(x//96==bx)
        bounds=list(map(int,[by*96,bx*96,(by+1)*96,(bx+1)*96]))
        inside=mountain_interior(cls,bounds,tr)
        mountain[selb]=inside[y[selb]-bounds[0],x[selb]-bounds[1]]
        row=rows[by,bx]
        groups.append(dict(block=f'{by}/{bx}',district=row['instance'],district_class=row['class'],
                           historical_plain_description=row['plain_proposal'],ring_cells=int(selb.sum()),
                           area_km2=float(area[selb].sum())))
    selected['mountain_interior']=mountain
    hydro,hydro_refs=hydro_surfaces()
    for i,(_, (hbox,mask)) in enumerate(hydro.items()):
        selected['hydro_'+str(i)]=intersect(box,hbox,mask)[sel]
    del cls
    routes1,stats,proof=routes(part,tr,coords,mouths,32,True)
    routes2,stats2,proof2=routes(part,tr,coords,mouths,64,True)
    assert all(a['dry_faces_yx']==b['dry_faces_yx'] for a,b in zip(stats,stats2))
    assert np.all(routes2<=routes1+1e-7)
    exact=np.isclose(routes1,routes2,rtol=1e-11,atol=1e-8)
    independent=selected.get('accepted_level_plain')
    def counts(mask):
        return dict(cells=int(mask.sum()),area_km2=float(area[mask].sum()))
    strata={}
    for k,arr in selected.items():
        strata[k]={str(v):counts(arr==v) for v in np.unique(arr)}
    distances=[]
    for i,row in enumerate(stats2):
        finite=np.isfinite(routes2[i])
        values=routes2[i,finite]
        districts=dict(Counter(group['district_class'] for group in groups))
        distances.append(dict(**row,common_distance_cells=int((exact[i]&finite).sum()),crop_dependent_reachable_cells=int((~exact[i]&finite).sum()),
                              shortest_land_km=float(values.min()) if values.size else None,
                              longest_land_km=float(values.max()) if values.size else None,
                              reachable_area_km2=float(area[finite].sum())))
    np.savez_compressed(out/'RING_CONTROLS.npz',native_yx=coords,area_km2=area,coast_distance_km=routes2,
                        nested_distance_agrees=exact,**selected,**proof2)
    result=dict(status='PASS',ring_cells=len(y),ring_area_km2=float(area.sum()),fields=strata,
                blocks=groups,rough_codes=t['rough_regions'],hydro_codes=list(hydro),
                checked_geographic_obligations=ids,source_registry_sha256=file_identity(MODEL/'obligations/REGISTRY.json')['sha256'],
                registered_review_sha256=file_identity(TABLE)['sha256'],ring_sha256=SIG,
                hydrologic_control_refs=hydro_refs,fixed_coast_bearings=distances,
                at_least_one_bearing=counts(np.isfinite(routes2).any(axis=0)),
                both_bearings=counts(np.isfinite(routes2).all(axis=0)),
                benchmark='dry face-adjacent routes to signed 0 m marine faces, radial pads 32 and 64 native pixels, distances include half final edge',
                dry_route_gradients_m_per_km=None,absolute_ring_mean_m=None,absolute_lake_stage_m=None,
                packet=file_identity(out/'RING_CONTROLS.npz'))
    assert sum(r['ring_cells'] for r in groups)==17627
    assert abs(sum(r['area_km2'] for r in groups)-float(area.sum()))<1.e-7
    (out/'CHECK.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for key in ('root','work','out'):
        parser.add_argument('--'+key,required=True,type=Path)
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    try:
        work(args.out)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
