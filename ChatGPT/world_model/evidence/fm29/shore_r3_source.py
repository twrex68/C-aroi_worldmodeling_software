"""Bind previously unlanded source strokes to their source-named fjord family or the signed marine shore."""
import argparse
from collections import Counter
import gzip
from functools import lru_cache
from pathlib import Path
import re
import tempfile
import traceback

import numpy as np

from plan import HERE, inputs, load_json, save, POLICY, file_identity
from build import ship

DEST='drainage/fjords/s13/shore-extensions-v1.json'
CLEAR_SEA=((926,1765.5,979.5,1813),(260,6337,366,6432.5))


def grid_delta(a,b,tf):
    sy,sx=tf.step_km(tf.latlon(*a)[0])
    return np.linalg.norm((np.asarray(b)-a)*[sy,sx],axis=-1)


def fixed_segment(q,geometry,tf,atol=1e-8):
    q=np.array(q);a=geometry[:-1];v=np.diff(geometry,axis=0)
    sy,sx=tf.step_km(tf.latlon(*q)[0]);step=np.array([sy,sx])
    den=np.sum((v*step)**2,axis=1)
    frac=np.clip(np.sum((q-a)*v*step**2,axis=1)/np.maximum(den,1e-20),0.,1.)
    projected=a+frac[:,None]*v
    error=np.linalg.norm(projected-q,axis=1);i=int(np.argmin(error))
    if error[i]>atol:raise ValueError(f'Receiver not on original source: {q}, {error[i]}')
    return i,float(frac[i])


def run(args):
    data,store,index,base,cls,lake,marine,dry,wet,tf=inputs()
    policy=load_json(POLICY)
    source=load_json(HERE/'plan_r2/out/ROOTS.json')['roots']
    candidates=load_json(HERE/'receivers_r2/out/RECEIVERS.json')['roots']
    compared={r['feature_index']:r for r in candidates}

    @lru_cache(maxsize=4)
    def shard(i):
        path=store/f'drainage/fjords/s13/chunks/{i:06d}'
        with gzip.open(path/'attributes.json.gz','rt') as f:
            import json
            attrs=json.load(f)
        with np.load(path/'geometry.npz') as z:
            return attrs,z['native_yx'],z['feature_offsets']

    def feature(i):
        first=next(c['first'] for c in base['chunks'] if c['first']<=i<c['stop'])
        attrs,raw,offset=shard(first)
        return attrs[i-first],raw[offset[i-first]:offset[i-first+1]]

    preview=load_json(store/'restart/fjords/s13/carve-profiles-preview-v2.json')
    assert file_identity(store/preview['profiles'])==preview['identity']
    with np.load(store/preview['profiles']) as z:
        off,raw,bed=z['feature_offsets'],z['native_yx'],z['floor_m']
    held=[];rows=[]
    for r in source:
        if r['id']=='LP_trunk_795':
            revised=load_json(HERE/'north_r1/out/NORTHERN.json')
            assert not revised['wet_at_source'] and revised['source_centerline_wet_samples']==0
            held.append(dict(id=r['id'],feature_index=r['feature_index'],receiving_stage_m=0.,reason='Original red center lies on the D120 redrawn bank within clear-sea box B. Preserve revised water occupancy and the earlier signed marine stage.',**revised))
            continue
        i=r['feature_index'];diag=compared[i];ends=diag['ends'];go_to_coast=r['status']=='0m_signed'
        ctrl=r['source_metadata']['r136_2c'];q=r['first_native_yx']
        if r['id']=='LP_branch_o817':
            # Both native coast gaps lie inside its retained waterline half-width. The original
            # mouth end is closer to salt than to any signed stroke on either end.
            assert max(e['salt_shore']['distance_km'] for e in ends)<ctrl['mouth_width_km']/2
            assert min(p['water_edge_gap_km'] for e in ends for p in e['signed_drawn_neighbors'])>ctrl['mouth_width_km']/2
            go_to_coast=True
        row=dict(feature_index=i,id=r['id'],original_stage_status=r['status'],
                 plate=diag['plate'],component=diag['component'],family_members=r['family_members'])
        if go_to_coast:
            # A previously signed orange primary was staged with an inland-first source;
            # its other end is already on the marine shore. Retain all the source vertices.
            e=ends[1] if r['id']=='LP_branch_o2667' else ends[0]
            shore=e['salt_shore'];face=np.array(shore['crossing_native_yx']);water=np.array(shore['marine_yx'])
            receiver=face+(water-face)*min(1,.075/max(1e-10,grid_delta(face,water,tf)))
            assert marine[tuple(np.floor(receiver+.5).astype(int))]
            p=np.array(e['current_point_yx']);path=[receiver,face,p]
            row.update(receiving_stage_m=0.,kind='exterior_marine',registered_face=shore,
                       proof='Nearest D120 dry/wet face with exterior-connected saltwater.')
        else:
            named=re.search(r'nearest trunk (\w+)',r['source_metadata']['provenance']).group(1)
            all_options=[(p['water_edge_gap_km'],end_pos,p) for end_pos,e in enumerate(ends) for p in e['signed_drawn_neighbors']]
            gap,end_pos,p=min(all_options,key=lambda v:(v[0],v[1],v[2]['fid']))
            e=ends[end_pos];root,_=feature(p['root_index'])
            if root['id']!=named:raise ValueError(f"Source-named family {named} differs from independently nearest family {root['id']} for {r['id']}")
            assert gap<25 and np.isfinite(p['stage_m'])
            receiver=np.array(p['nearest_yx']);q=np.array(e['current_point_yx']);path=[receiver,q]
            _,geom=feature(p['fid']);idx,frac=fixed_segment(receiver,geom,tf)
            sub=slice(off[p['fid']],off[p['fid']+1]);edges=raw[sub];floors=bed[sub]
            segment,unit=fixed_segment(receiver,edges,tf,atol=.005)
            z=float(floors[segment]+unit*(floors[segment+1]-floors[segment]))
            if z >= p['stage_m']:raise ValueError(f'Dry receiver {p} for {i} at {z}')
            row['verified_receiving_floor_m']=z
            row.update(kind='authored_fjord',receiving_stage_m=p['stage_m'],receiver_feature_index=p['fid'],
                       receiver_feature_id=p['id'],receiver_point_yx=receiver.tolist(),receiver_source_segment_index=idx,
                       receiver_source_segment_fraction=frac,source_named_family_id=root['id'],source_named_family_index=p['root_index'],
                       center_distance_km=p['distance_to_center_km'],receiving_water_edge_gap_km=gap,
                       proof='Closest signed drawn waterline at either end is in the same red-primary family identified by the stroke source.')
        row['source_mouth_end']=e['end']
        line=[path[0]]
        for pt in path[1:]:
            if not np.array_equal(pt,line[-1]):line.append(pt)
        line=np.asarray(line);length=sum(grid_delta(a,b,tf) for a,b in zip(line,line[1:]))
        walked=np.concatenate([np.linspace(a,b,max(2,int(np.ceil(grid_delta(a,b,tf)/.025))+1)) for a,b in zip(line,line[1:])])
        y,x=np.floor(walked+.5).astype(int).T
        if np.any((lake[y,x]>0)|np.isin(cls[y,x],[2,3])):raise ValueError(f"Other water on {r['id']}")
        for ymin,xmin,ymax,xmax in CLEAR_SEA:
            if np.any((y>=ymin)&(y<=ymax)&(x>=xmin)&(x<=xmax)):raise ValueError(f'Route through R135 box: {r["id"]}')
        row.update(seaward_to_source_native_yx=line.tolist(),centerline_length_km=float(length),
                   verification_spacing_max_m=25,verified_centerline_samples=len(walked))
        rows.append(row)
    result=dict(schema='lp-fjord-shore-extensions-v1',roots=rows,retained_d120_contact=held,active_registry_sha256=index['active_registry_sha256'],
          source_index_sha256=file_identity(store/'restart/fjords/s13/network-production-v3.json')['sha256'],
          source_receiving_sha256=file_identity(store/index['receiving_datum'])['sha256'],
          basis='R133 red primary / orange branch roles and R136 receiving-bank termination, local bends and subordinate placement.',
          profile_rule='At fjord junctions inherit the floor of the exact signed receiver source station, then backgrade inland. At a direct marine mouth preserve the source drainage-ranked depth.',
          summary=dict(total=len(rows),kinds=dict(Counter(r['kind'] for r in rows)),
            newly_bound_families=sum(r['original_stage_status']=='open_stage' for r in rows),
            newly_bound_members=sum(r['family_members'] for r in rows if r['original_stage_status']=='open_stage')))
    assert result['summary']['newly_bound_members']==250 and len(rows)==29 and len(held)==1
    save(args.out/'ROOT_OVERRIDES.json',result)
    receipt=ship('lp-fjord-shore-extensions-v1',{DEST:args.out/'ROOT_OVERRIDES.json'},result['summary'],policy,args.work)
    save(args.out/'BUILD.json',dict(status='PASS',**result['summary'],**receipt))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True);a.work.mkdir(parents=True,exist_ok=True)
    try:run(a)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf8');raise
