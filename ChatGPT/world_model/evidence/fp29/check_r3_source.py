"""Read every issued fjord profile and reconstruct the geometry, fork elevations and width stations independently."""
import argparse
import gzip
import json
import os
from pathlib import Path
import traceback
import numpy as np
from cearoi_metric_v1 import RADIUS_KM
from cearoi_native_geom_v1 import NativeTransform
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent

def check(out):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    store=Path('F:/LP-terrain')
    stem='preview-v2' if (store/'releases/lp-fjord-carve-profiles-preview-v2.json').exists() else 'preview-v1'
    if (store/'releases/lp-fjord-carve-profiles-v1.json').exists():
        stem='v1'
    if (store/'releases/lp-fjord-carve-profiles-v2.json').exists():
        stem='v2'
    receipt=load_json(store/f'releases/lp-fjord-carve-profiles-{stem}.json')
    for name,ref in receipt['files'].items():
        assert file_identity(store/name)==ref
    desc=load_json(store/f'restart/fjords/s13/carve-profiles-{stem}.json')
    source=load_json(store/'restart/fjords/s13/network.json')
    geometry=NativeTransform.from_json(data/'v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json')
    with np.load(store/desc['profiles']) as z:
        a={k:z[k] for k in z.files}
    off=a['feature_offsets'];points=a['native_yx'];s=a['chainage_m'];floors=a['floor_m'];rel=a['floor_relative_to_stage_m']
    frac=a['width_m'];parents=a['parent_index'];n=len(parents)
    slots=np.repeat(np.arange(n),np.diff(off))
    assert n==118580 and off[-1]==len(s)==len(points) and len(np.unique(a['feature_id']))==n and np.all(s[off[:-1]]==0)
    assert np.all(frac>=400-1.e-6) and frac.max()==15000.
    np.testing.assert_allclose(floors,rel+a['stage_m'][slots],atol=1.e-9,rtol=0)
    assert np.isfinite(floors).all()==np.all(a['status']==0)
    lat,lon=geometry.latlon(*points.T)
    phi,lam=np.radians(lat),np.radians(lon)
    v=np.column_stack((np.cos(phi)*np.cos(lam),np.cos(phi)*np.sin(lam),np.sin(phi)))
    within=slots[:-1]==slots[1:]
    # Chord length on a sphere is an independent reconstruction of each model arc.
    measure=2000*RADIUS_KM*np.arcsin(np.minimum(1,np.linalg.norm(np.diff(v,axis=0),axis=1)/2))
    ds=np.diff(s)
    dl=np.abs(ds-measure)
    chain_stats=np.percentile(dl[within],[50,95,99.9,100])
    grade=1000*np.diff(rel)[within]/ds[within]
    assert np.all(ds[within]>0) and np.all((grade>5/15-1.e-6)&(grade<5/8+1.e-6))
    shoal=(rel[off[1:]-1]-rel[off[:-1]])
    assert np.all(shoal>0)
    max_stage=0.;max_fork=0.;max_x=0.;max_w=0.;diff_root=0.;source_n=0;all_stations=0;source_pts=0
    source_rev=a.get('source_root_reversed',np.zeros(n,bool))
    for chunk in source['chunks']:
        folder=store/f"drainage/fjords/s13/chunks/{chunk['first']:06d}"
        with np.load(folder/'geometry.npz') as z: old=z['native_yx']; offsets=z['feature_offsets'];source_parents=z['parent_index']
        with gzip.open(folder/'attributes.json.gz','rt',encoding='utf8') as stream: records=json.load(stream)
        for j,row in enumerate(records):
            i=j+chunk['first'];p=int(parents[i]);start,stop=off[i:i+2]
            assert a['feature_id'][i]==row['id']
            source_pts+=offsets[j+1]-offsets[j]
            mid=a['source_start_m'][i]+.5*a['source_length_m'][i]
            probe=np.array([a['source_start_m'][i],mid,s[stop-1]])
            w=np.interp(probe,s[start:stop],frac[start:stop])
            expect=np.array([e['width_km']*1000 for e in row['stations']])
            if source_parents[j]>=0: expect=expect[::-1]
            max_w=max(max_w,float(np.max(abs(w-expect))))
            all_stations+=3
            # Check the presence and order of every individual original position. Width midpoints
            # and extensions are permitted; rounding merely accelerates index lookup.
            original=old[offsets[j]:offsets[j+1]]
            if source_parents[j]>=0 or source_rev[i]:original=original[::-1]
            on_source=s[start:stop]>=a['source_start_m'][i]-.000001
            assigned=points[start:stop][on_source]
            k=0
            for xy in original:
                if k and np.array_equal(assigned[k-1],xy):continue
                while k<len(assigned) and not np.array_equal(assigned[k],xy):
                    k+=1
                if k==len(assigned):
                    raise ValueError(('Original vertex missing',row['id'],xy.tolist(),len(assigned)))
                k+=1
            source_n+=1
            if p<0:
                depth=float(row['r136_2c']['mouth_depth_below_receiving_m'])
                diff_root=max(diff_root,abs(rel[start]+depth))
            else:
                t=a['parent_station_m'][i];u,vv=off[p:p+2]
                if not np.isnan(a['stage_m'][i]):
                    max_stage=max(max_stage,abs(a['stage_m'][i]-a['stage_m'][p]))
                expected=np.interp(t,s[u:vv],rel[u:vv])
                max_fork=max(max_fork,abs(expected-rel[start]))
                y=np.interp(t,s[u:vv],points[u:vv,0]);x=np.interp(t,s[u:vv],points[u:vv,1])
                max_x=max(max_x,float(np.linalg.norm(np.array([y,x])-points[start])))
    summary=dict(status='MEASURED',profile=stem,verified_features=source_n,verified_original_vertices=int(source_pts),verified_width_anchors=all_stations,
        independent_arc_error_m_p50_p95_p999_max=chain_stats.tolist(),root_depth_residual_m=float(diff_root),parent_fork_residual_m=float(max_fork),
        parent_native_yx_residual=float(max_x),parent_stage_residual_m=float(max_stage),max_width_residual_m=max_w,
        physical_parent_to_head_grade_m_per_km=[float(grade.min()),float(grade.max())],root_receiving_status=dict(zip(*[[str(int(x)) for x in np.unique(a['status'])], [int((a['status']==x).sum()) for x in np.unique(a['status'])]])),
        sha256=file_identity(store/desc['profiles'])['sha256'])
    (out/'MEASURED.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
    assert max_stage<1.e-8 and max_fork<1.e-6 and max_x<1.e-6 and max_w<1.e-5 and diff_root<1.e-8
    assert chain_stats[-1]<.25,chain_stats
    summary['status']='PASS'
    (out/'CHECK.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True)
    args,_=p.parse_known_args();args.out.mkdir(exist_ok=True,parents=True)
    try:check(args.out)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf8')
        raise
