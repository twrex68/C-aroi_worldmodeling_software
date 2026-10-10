"""Stream the exact LP control into individual receiving-feature dependencies."""
from collections import Counter
from pathlib import Path
import math
import numpy as np
import inventory_carrand_v4 as inv
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_receiving_bindings_v1.json'


def worker(report):
    cfg=load_json(PROFILE); paths={k:ROOT/cfg[k] for k in ('control','mask','geometry_profile')}
    ids={k:{'path':str(p),**file_identity(p)} for k,p in paths.items()}
    for k in ('control','mask'):
        if ids[k]['sha256']!=cfg[k+'_sha256']: raise ValueError('Input identity '+k)
    with np.load(paths['mask'],allow_pickle=False) as a: mask=a['water_feature_id']
    world,frame=inv.geometry(load_json(paths['geometry_profile'])); t=frame.transform; oy,ox=cfg['mask_origin_yx']
    parents={}; primaries={}; lake_records={}
    with paths['control'].open(encoding='utf-8') as stream:
        for key,v in inv.JsonStream(stream).events():
            if key!='features': continue
            fid=v['id']; parent=v.get('joins'); rc=v.get('r136_2c',{})
            if fid in parents: raise ValueError('Duplicate feature')
            if rc.get('parent_id') is not None and rc['parent_id']!=parent: raise ValueError('Parent mismatch')
            parents[fid]=parent
            if rc.get('receiving_level_m')=='design >=500m, resolve actual at chain time (R138)':
                lake_records[fid]=dict(parent=parent,junction_arc_km=rc.get('junction_arc_km'),
                    baseline_mouth_abs_m=rc.get('mouth_abs_elevation_m'),mouth_depth_below_receiving_m=rc.get('mouth_depth_below_receiving_m'))
            if parent is None and (v.get('lake_draining') or 'LAKE' in str(rc.get('receiving_kind','')).upper()):
                p=v['centreline_native'][0]
                primaries[fid]=dict(mouth_native_yx=[p['y'],p['x']],depth_below_receiving_m=rc.get('mouth_depth_below_receiving_m'))
    roots={}
    for fid in parents:
        cur=fid; chain=[]; seen=set()
        while cur not in roots:
            if cur in seen or cur not in parents: raise ValueError('Cycle or unresolved parent')
            seen.add(cur); chain.append(cur); parent=parents[cur]
            if parent is None: roots[cur]=cur; break
            cur=parent
        for child in chain: roots[child]=roots[cur]
    expected={fid for fid in parents if roots[fid] in primaries}
    if len(parents)!=cfg['expected_features'] or len(primaries)!=cfg['expected_lake_roots'] or len(expected)!=cfg['expected_descendants_including_roots']: raise ValueError('Control topology count drift')
    if expected!=set(lake_records): raise ValueError('Lake marker does not match whole root families')
    primary_bindings={}; unresolved=[]
    for fid,rec in sorted(primaries.items()):
        y,x=rec['mouth_native_yx']; iy,ix=int(math.floor(y+.5))-oy,int(math.floor(x+.5))-ox
        if not (0<=iy<mask.shape[0] and 0<=ix<mask.shape[1]): raise ValueError('Mouth outside mask crop')
        code=int(mask[iy,ix]); nearest=[iy+oy,ix+ox]; gap=0.; method='native half-open pixel ownership'
        if code==0:
            rad=cfg['off_mask_search_radius_cells']; ya,yb=max(0,iy-rad),min(mask.shape[0],iy+rad+1); xa,xb=max(0,ix-rad),min(mask.shape[1],ix+rad+1)
            yy,xx=np.nonzero(mask[ya:yb,xa:xb]>0)
            candidates=[]
            for ry,rx in zip(yy,xx):
                gy,gx=int(ry+ya+oy),int(rx+xa+ox); candidates.append((inv.length_km([[y,x],[gy,gx]],world,frame),gy,gx,int(mask[gy-oy,gx-ox])))
            candidates.sort()
            if not candidates or candidates[0][0]>cfg['maximum_off_mask_centre_gap_km']:
                unresolved.append(fid); primary_bindings[fid]={**rec,'status':'unresolved mouth support'}; continue
            gap,gy,gx,code=candidates[0]; nearest=[gy,gx]; method='nearest actual water centre, <=3 km inherited R136 shore tolerance'
            second=next((a for a in candidates if a[3]!=code),None)
            if second is not None and abs(second[0]-gap)<1e-9: raise ValueError('Tied different receiving features')
        primary_bindings[fid]={**rec,'status':'identity bound; level unresolved','receiving_feature':cfg['code_to_feature'][str(code)],
            'receiving_code':code,'native_support_cell_yx':nearest,'off_mask_gap_km':gap,'method':method,
            'receiving_surface_m':None,'surface_lookup':'individual lake level' if code<=4 else 'local reach level at this mouth; internal reach division pending',
            'resolved_mouth_abs_m':None,'minimum_500m_applies_to_this_receiver':code<=4}
    if unresolved: raise ValueError('Unresolved receiving mouths '+str(unresolved))
    binding_rows=[]
    for fid in sorted(expected):
        root=roots[fid]; rec=lake_records[fid]; owner=primary_bindings[root]
        binding_rows.append(dict(id=fid,root=root,parent=rec['parent'],root_receiving_feature=owner['receiving_feature'],
            root_receiving_code=owner['receiving_code'],receiving_surface_m=None,resolved_mouth_abs_m=None,
            dependency='own receiver minus preserved depth' if rec['parent'] is None else 'parent bed at preserved junction station',
            junction_arc_km=rec['junction_arc_km'],preserved_depth_below_receiving_m=rec['mouth_depth_below_receiving_m'],baseline_mouth_abs_m=rec['baseline_mouth_abs_m']))
    counts=Counter(v['receiving_feature'] for v in primary_bindings.values()); descendants=Counter(v['root_receiving_feature'] for v in binding_rows)
    out=report.with_name('CARRAND_RECEIVING_BINDINGS_v1.json')
    write_new_json(out,dict(schema='carrand-receiving-bindings-v1',_meta=cfg['scope'],source_control_sha256=ids['control']['sha256'],source_mask_sha256=ids['mask']['sha256'],
        primary_bindings=primary_bindings,features=binding_rows,physical_levels_resolved=False,source_control_modified=False))
    for k,p in paths.items():
        if file_identity(p)['sha256']!=ids[k]['sha256']: raise ValueError('Input changed')
    write_new_json(report,dict(passed=True,solve_ready=False,identities=ids,control_features=len(parents),primaries=len(primaries),bound_features=len(binding_rows),
        root_counts=dict(counts),family_counts=dict(descendants),unresolved_mouths=unresolved,acyclic_all_control_parents=True,
        maximum_off_mask_gap_km=max(v['off_mask_gap_km'] for v in primary_bindings.values()),
        example_LP_trunk_771=primary_bindings['LP_trunk_771'],artifacts={out.name:file_identity(out)},
        next='Bind northern mouths to individual internal reaches, solve levels, then propagate parent beds; do not copy the >=500 lake marker onto the lower outlet.'))


if __name__=='__main__': raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),)))
