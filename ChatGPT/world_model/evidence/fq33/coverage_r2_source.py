"""Identify the actual native owner of every unfilled cell and audit the D-110 geological outline."""
import os
from pathlib import Path
from collections import Counter
import numpy as np
import rasterio
from scipy import ndimage as nd
from cearoi_native_geom_v1 import NativeTransform
from chart import inverse
from sites import STORE,HERE,FRAME,MASTER,APPROVED,dispatch,save
from build import previous,NO
from regional_support import shelf
from batches import verified_installation
from world_model.lp_terrain_bindings import LPGeologyMap,UPLIFT,FJORD,checked_sha
from world_model.safe_io import load_json
from world_model.obligations import declared

FJORD='v3_new_world/modeling/intermediates/rf1/fjord_districts_20261002_v1/fjord_districts.npz'
PART='v3_new_world/modeling/intermediates/rf1/partition_20260924_v17d_lp/lp_partition.npz'
def run(a):
    base=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=base)
    reg=declared.record()['registry_sha256']
    note,queue=verified_installation(STORE,reg)
    tf=NativeTransform.from_json(base/FRAME)
    origin=np.array(tf.latlon(0,0));step=np.array(tf.latlon(1,1))-origin
    checked_sha(base/FJORD,'8e5e2e3a5721a8027445e8001c1f74bd37f4af9b7bf14a46a55d5e0e7da91736')
    with np.load(base/FJORD) as z:district=z['lp']
    with np.load(base/PART) as z:cl=z['cls'];lake=z['lake_id']
    atlas=LPGeologyMap.load()
    rows=[]
    ref=load_json(APPROVED)["terrain"]
    for rec in queue['completed']:
        with rasterio.open(STORE/rec['terrain']) as ds:
            v=ds.read();rr,cc=np.indices(v.shape[1:])
            x=ds.transform.c+50*(cc+.5);y=ds.transform.f-50*(rr+.5)
            lat,lon=inverse(-y/50.,x/50.)
            iy=np.floor((lat-origin[0])/step[0]+.5).astype(int)
            ix=np.floor((lon-origin[1])/step[1]+.5).astype(int)
            source=cl[iy,ix];land=(source>=4)&(lake[iy,ix]==0)
            detailed=district[iy,ix]!=0
            bits=atlas.sample(iy,ix)
            dry=(v[0]!=-9999.)&(v[1]==-9999.);wet=v[1]!=-9999.;empty=v[0]==-9999.
            with rasterio.open(STORE/MASTER) as m,rasterio.open(ref) as accept:
                baseline=previous(m,ds.transform,source.shape);approved=previous(accept,ds.transform,source.shape)
            if rec["version"]>=4:
                receiving=shelf(STORE,ds.transform,source.shape,ds.crs);has=receiving[0]!=NO;baseline[:,has]=receiving[:,has]
            inherited=(np.all(v==baseline,axis=0)|np.all(v==approved,axis=0))
            by_owner={}
            for k,mask in [('detailed_fjord_land',land&detailed),('adjoining_native_land',land&~detailed),
                ('native_marine',source<=1),('native_fresh',(lake[iy,ix]>0)|np.isin(source,[2,3]))]:
                by_owner[k]=int(np.count_nonzero(empty&mask))
            if sum(by_owner.values())!=int(empty.sum()):raise ValueError(('Unknown or overlapping native owner',rec['tile']))
            unsupported=land & dry & ~detailed
            near=nd.distance_transform_edt(~wet)*50.
            outside_far=unsupported & (near>1500.)
            nclasses,counts=np.unique(source[outside_far],return_counts=True)
            prev_name=rec.get('prior_same_window')
            filled=(land&detailed)&False;slopes=[]
            if rec.get('d110_reviewed') and prev_name:
                with rasterio.open(STORE/prev_name) as parent:
                    prev_data=parent.read();filled=(prev_data[0]==NO)&land&detailed&(v[0]!=NO)
                for axis in (0,1):
                    left=[slice(None),slice(None)];right=left.copy()
                    left[axis]=slice(None,-1);right[axis]=slice(1,None)
                    left,right=tuple(left),tuple(right)
                    pair=(filled[left]!=filled[right])&dry[left]&dry[right]
                    if pair.any():slopes.extend(abs(v[0,left[0],left[1]][pair]-v[0,right[0],right[1]][pair]).tolist())
            rows.append(dict(new_detailed_ground=int(filled.sum()),crossing_dry_edges=len(slopes),
                grade_join_step_p50_p95_max_m=np.percentile(slopes,[50,95,100]).tolist() if slopes else [],
                repaired_bed_range_m=[float(v[0,filled].min()),float(v[0,filled].max())] if filled.any() else [],tile=rec['tile'],plate=rec['plate'],branch=rec['branch'],
                missing=int(empty.sum()),missing_by_owner=by_owner,
                present_native_land_outside_detailed_fjord=int(unsupported.sum()),
                changed_in_adjoining_native_ground=int((land&~detailed&~inherited).sum()),
                outside_native_land_over_1500m_from_wet=int(outside_far.sum()),
                native_classes_outside={str(int(k)):int(n) for k,n in zip(nclasses,counts)},
                all_native_land_inside_fjord=int((dry&land&detailed).sum()),
                drawn_uplift_overlap_dry=int((dry&land&detailed&((bits&UPLIFT)!=0)).sum())))
    result=dict(status='PASS',registry=reg,active=note['vrt'],charts=len(rows),
        total_missing=sum(r['missing'] for r in rows),missing_by_owner={k:sum(r['missing_by_owner'][k] for r in rows) for k in rows[0]['missing_by_owner']},
        changed_adjoining_ground=sum(r['changed_in_adjoining_native_ground'] for r in rows),
        qualified=all(r['missing_by_owner']['detailed_fjord_land']==0 and r['changed_in_adjoining_native_ground']==0 for r in rows),
        outside_native_land=sum(r['present_native_land_outside_detailed_fjord'] for r in rows),
        outside_native_land_far=sum(r['outside_native_land_over_1500m_from_wet'] for r in rows),
        uplift_overlap_dry=sum(r['drawn_uplift_overlap_dry'] for r in rows),rows=rows)
    save(a.out/'COVERAGE.json',result)
if __name__=='__main__':
    dispatch(run)
