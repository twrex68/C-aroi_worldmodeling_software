"""Bind inherited current lake stages and the orientation and station of each archived fjord junction."""
import argparse
from collections import Counter
import gzip
import json
import os
from pathlib import Path
import tempfile
import traceback

import numpy as np

from build import FRAME, HERE, MODEL, POLICY, save, ship
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_named_lake_controls import LAKE_IDS
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json, resolve_asset


def read_verified(root, ref):
    path=resolve_asset(root,ref['path'])
    assert file_identity(path)['sha256']==ref['sha256']
    return path


def run(args):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    policy=load_json(POLICY)
    store=Path(policy['destination'])
    coast_path='restart/fjords/s13/network-d120.json'
    active_coast=load_json(store/coast_path)
    index=load_json(store/active_coast['active_geometry_index'])
    ledger=load_json(MODEL/'obligations/records/out/LEDGER.json')['inputs']['partition']
    assert ledger['sha256']==index['partition_sha256']
    with np.load(read_verified(data,ledger)) as z:
        cls,lake=z['cls'],z['lake_id']
    wet=cls<=1
    for block in active_coast['native_patch_sources']:
        with np.load(store/block['source']) as z:
            y,x=z['origin_yx']; h,w=z['wet'].shape
            wet[y:y+h,x:x+w]=z['wet']
    profile=MODEL/'profiles/lp_d109_water_and_high_plains_v1.json'
    hydro=load_json(profile); named=np.zeros(cls.shape,np.uint8)
    proof=load_json(MODEL/'evidence/bn26/probe_r2/out/GEOMETRY.json')['source_records']
    approval=load_json(read_verified(MODEL.parents[1],hydro['approved_relative_beds']))
    for record in approval['accepted_lakes']:
        name=record['lake'];ref=record['payload']
        assert hydro['lakes'][name]['bed_payload']==ref
        y,x=proof[name]['origin_yx']
        with np.load(read_verified(data,ref)) as z:
            coords=y+z['cell_y'].astype(int),x+z['cell_x'].astype(int)
            assert not named[coords].any() and (lake[coords]>0).all()
            named[coords]=LAKE_IDS[name]
    by_code={v:k for k,v in LAKE_IDS.items()}
    with gzip.open(store/'restart/fjords/s13/source-attributes.json.gz','rt') as f:
        geo=json.load(f)['mean_step_km']
    native_arc_step=(geo['dy']+geo['dx'])/2
    with np.load(store/'drainage/fjords/s13/parent-roots.npz') as z:
        parent=z['parent_index'];root=z['root_index']
    n=len(root)
    paths=[]; metadata=[]
    for chunk in index['chunks']:
        folder=store/f"drainage/fjords/s13/chunks/{chunk['first']:06d}"
        with gzip.open(folder/'attributes.json.gz','rt',encoding='utf-8') as f:
            rows=json.load(f)
        with np.load(folder/'geometry.npz') as z:
            g=z['native_yx'];o=z['feature_offsets']
        for j,row in enumerate(rows):
            paths.append(g[o[j]:o[j+1]])
            metadata.append((row['id'],row['tier'],row['order'],row['r136_2c']))
    tr=NativeTransform.from_json(data/FRAME)
    indices=np.flatnonzero(parent>=0)
    directed_gap=np.empty(len(indices));directed_km=np.empty(len(indices))
    targets=np.full((len(indices),2),np.nan);child=np.empty_like(targets)
    arc_src=np.full(len(indices),np.nan);target_gap=np.full(len(indices),np.nan)
    last_by_role=Counter();status=Counter();stations={}
    mark=np.full(len(indices),255,np.uint8)
    direct_tier=np.zeros(len(indices),np.uint8)
    role_codes={'branch':1,'gensec':2,'gentert':3}
    for j,i in enumerate(indices):
        pid=int(parent[i]);p=paths[pid];pt=paths[i][-1]
        child[j]=pt
        direct_tier[j]=role_codes[metadata[i][2]]
        if pid not in stations:
            v=np.diff(p,axis=0)
            stations[pid]=(v,np.einsum('ij,ij->i',v,v),np.r_[0.,np.cumsum(np.linalg.norm(v,axis=1))*native_arc_step])
        vec,length2,chain=stations[pid]
        if len(p)>1:
            offset=pt-p[:-1]
            along=np.divide(np.einsum('ij,ij->i',offset,vec),length2,out=np.zeros_like(length2),where=length2!=0).clip(0.,1.)
            delta=offset-along[:,None]*vec
            best=np.argmin(np.einsum('ij,ij->i',delta,delta))
            d=delta[best]
        else:
            d=pt-p[0]
        directed_gap[j]=np.linalg.norm(d)
        sy,sx=tr.step_km(tr.latlon(*(pt-d/2))[0])
        directed_km[j]=np.linalg.norm(d*np.array([sy,sx]))
        if directed_gap[j]>1:
            last_by_role[metadata[i][2]]+=1
        info=metadata[i][3]
        arc=info.get('junction_arc_km')
        if arc is None:
            mark[j]=1
            status['no_arc_in_source']+=1
            continue
        arc_src[j]=arc
        if arc < -.006 or arc > chain[-1]+.006:
            mark[j]=2
            status['arc_outside_final_parent']+=1
            continue
        mark[j]=0
        # The archived arc has two decimal places in km. Recover exact original sample if uniquely identifiable.
        k=np.argmin(abs(chain-arc))
        if abs(chain[k]-arc)<=.0050001:
            target=p[k]
            status['original_parent_vertex']+=1
        else:
            target=np.array([np.interp(arc,chain,p[:,axis]) for axis in range(2)])
            status['between_parent_vertices']+=1
        targets[j]=target
        sy,sx=tr.step_km(tr.latlon(*((pt+target)/2))[0])
        target_gap[j]=np.linalg.norm((pt-target)*[sy,sx])
    root_stage=np.full(n,np.nan)
    resolved_name=np.zeros(n,np.uint8)
    source_marker=np.zeros(n,bool)
    root_results=[];all_roots=Counter();labels=Counter()
    unresolved=[]
    for i in np.flatnonzero(parent<0):
        key,tier,order,info=metadata[i]
        pt=paths[i][0];y,x=np.floor(pt+.5).astype(int)
        lookup=info.get('receiving_level_m')
        freshwater='LAKE' in info.get('receiving_kind','') or isinstance(lookup,str)
        marine_neighbor=wet[y-1:y+2,x-1:x+2].any()
        if freshwater:
            source_marker[i]=True
            code=int(named[y,x]); name=by_code.get(code)
            if code:
                root_stage[i]=hydro['lakes'][name]['design_surface_m']
                resolved_name[i]=code
                kind='signed_lake'
            else:
                kind='needs_reach_or_stage'
                unresolved.append((int(i),[int(y),int(x)]))
            labels[name or kind]+=1
            root_results.append(dict(id=key,index=int(i),native_yx=pt.tolist(),signed_partition_body=int(lake[y,x]),
                named_lake=name,named_lake_code=code,datum_m=float(root_stage[i]) if code else None,
                source_receiving_kind=info.get('receiving_kind'),source_marker=lookup,
                archive_absolute_floor=info.get('mouth_abs_elevation_m'),resolved_absolute_floor_m=(
                float(root_stage[i]-info['mouth_depth_below_receiving_m']) if code else None)))
        elif marine_neighbor:
            kind='mapped_marine' if wet[y,x] else 'adjacent_marine'
            root_stage[i]=0.
        else:
            kind='source_sea_requires_shore_connection'
        all_roots[kind]+=1
    # When the composite body does not coincide with a named lake, require local depth support in the
    # actual constructed inland connector and stay within the retained +/- 4 km section geometry.
    if unresolved:
        from world_model.lp_north_waterway import load_north
        courses=load_north(data)
        reach=courses[0]
        for i,(y,x) in unresolved:
            best=float('inf')
            for course in courses:
                p=course.native_yx
                sy,sx=tr.step_km(tr.latlon(y,x)[0])
                local=(p-np.array([y,x]))*[sy,sx]
                a=local[:-1];v=np.diff(local,axis=0);den=np.einsum('ij,ij->i',v,v)
                t=np.divide(-np.einsum('ij,ij->i',a,v),den,out=np.zeros_like(den),where=den>0).clip(0.,1.)
                best=min(best,float(np.linalg.norm(a+t[:,None]*v,axis=1).min()))
            y0,x0=np.array([y,x])-reach.origin
            if 0<=y0<reach.depth_m.shape[0] and 0<=x0<reach.depth_m.shape[1] and best<4 and reach.source_wet[y0,x0] and np.isfinite(reach.depth_m[y0,x0]):
                stage=float(reach.common_stage.evaluate(float(y),float(x)))
                root_stage[i]=stage
                all_roots['needs_reach_or_stage']-=1
                all_roots['constructed_inland_reach']+=1
                labels['needs_reach_or_stage']-=1;labels['constructed_inland_reach']+=1
                entry=next(row for row in root_results if row['index']==i)
                entry.update(datum_m=stage,stage_owner='constructed_inland_reach',
                    resolved_absolute_floor_m=stage-metadata[i][3]['mouth_depth_below_receiving_m'])
    assert all_roots.total()==1269
    stage=root_stage[root];named_code=resolved_name[root]
    relative_depth=np.array([m[3]['mouth_depth_below_receiving_m'] for m in metadata])
    absolute_floor=stage-relative_depth
    current_index='restart/fjords/s13/network-production-v2.json'
    datum_path='drainage/fjords/s13/current-receiving-datum.npz'
    signed_roots='drainage/fjords/s13/lake-directed-roots.json'
    join_path='drainage/fjords/s13/directed-parent-stations.npz'
    desc=dict(schema='lp-fjord-network-active-v2',geometry_index=active_coast['active_geometry_index'],
        shoreline_index=coast_path,active_coast_faces=active_coast['active_coast_faces'],
        directed_parent_stations=join_path,receiving_datum=datum_path,lake_directed_root_details=signed_roots,
        source_registry_sha256=index['registry_sha256'],active_registry_sha256=declared.record()['registry_sha256'],
        d109_profile_sha256=file_identity(profile)['sha256'],named_lake_codes=LAKE_IDS,
        named_lake_provenance='Separate approved wet-cell footprints at their latest D109 fixed stages. The partition body 1 combines named lakes and their channels. Stage is recorded only for a source-supported receiving water.',
        discard_archived_values='The historical 84.5 m text and baseline absolute floor on lake-directed features are superseded. Use current-receiving-datum.npz. A NaN stage denotes pending receiver reconciliation; keep it unassigned.',
        directed_junction='Use each child last vertex, its archived parent ID, and the archived junction_arc_km. Reconstruct source stationing using its recorded mean native step. Prefer an original vertex within source rounding, else interpolate on the named parent. status 0 is supported, 1 is no stored arc, 2 is an arc outside the preserved parent. Source endpoints remain unchanged.',
        historical_symmetric_gap_lookup='drainage/fjords/s13/parent-gap-targets.json.gz',
        archived_symmetric_gaps=4440,resolved_directed_stations=int((mark==0).sum()),station_outcomes=dict(status),
        last_endpoint_over_one_pixel_by_order=dict(last_by_role),directed_links=len(indices),
        directed_gap_km_p50_p95_max=np.percentile(directed_km,[50,95,100]).tolist(),
        roots_by_stage=dict(all_roots),lake_roots_by_stage=dict(labels),lake_directed_roots=len(root_results),
        descendants_and_roots_of_lake_marked=int(source_marker[root].sum()),
        finite_stage_in_lake_marked_families=int(np.count_nonzero(source_marker[root]&np.isfinite(stage))),
        missing_receiver_stages=int(np.count_nonzero(~np.isfinite(stage))),
        complete_geometry_stage_policy='Archived widths, relative depths, course and parent identities remain available. Absolute bed derived here applies the inherited current receiving level to source depth; it is a construction control, not a measured final terrain elevation.')
    with tempfile.TemporaryDirectory(dir=args.work) as t:
        f=Path(t);sj=f/'parent.npz';rw=f/'datum.npz';lk=f/'lake.json';j=f/'active.json'
        np.savez_compressed(sj,feature_index=indices.astype(np.int32),parent_index=parent[indices],source_order=direct_tier,
            child_last_yx=child,target_native_yx=targets,source_junction_arc_km=arc_src,station_status=mark,
            distance_to_archived_station_km=target_gap,nearest_parent_distance_native_px=directed_gap,
            nearest_parent_distance_km=directed_km)
        np.savez_compressed(rw,root_index=root,named_lake_code=named_code,receiving_stage_m=stage,
            lake_directed_family=source_marker[root],source_depth_below_receiving_m=relative_depth,
            construction_mouth_or_junction_floor_m=absolute_floor)
        save(lk,root_results)
        desc['active_files']={path:file_identity(local) for path,local in ((datum_path,rw),(join_path,sj),(signed_roots,lk))}
        save(j,desc)
        rec=ship('lp-fjord-network-production-v2',{current_index:j,datum_path:rw,signed_roots:lk,join_path:sj},
            dict(roots=1269,current_index=current_index,source_order='source feature slots'),policy,args.work)
    assert load_json(store/current_index)==desc and load_json(store/signed_roots)==root_results
    for path,identity in desc['active_files'].items():
        assert file_identity(store/path)==identity
    with np.load(store/datum_path) as z:
        np.testing.assert_equal(z['receiving_stage_m'],root_stage[z['root_index']])
        np.testing.assert_equal(z['construction_mouth_or_junction_floor_m'],absolute_floor)
    with np.load(store/join_path) as z:
        np.testing.assert_equal(z['child_last_yx'],np.stack([paths[i][-1] for i in z['feature_index']]))
        np.testing.assert_equal(z['target_native_yx'],targets)
    save(args.out/'ACTIVE.json',dict(**desc,status='PASS',release=rec['release'],sha256=rec['release_sha256']))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('root','work','out'):
        p.add_argument('--'+k,type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    args.work.mkdir(parents=True,exist_ok=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
