"""Parent-first receiving profiles with unchanged primary depths and geometry.

Generated legacy branch depths used the wrong inland sign and ignored the
parent's stored direction. They remain baseline metadata, never author controls.
Current branches inherit the actual parent's rising-inland bed at their saved
junction station. Original mouth points, polylines and width stations are retained.
"""
from pathlib import Path
from collections import deque,Counter
import math
import numpy as np
import inventory_carrand_v4 as inv
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
import build_carrand_families_v1 as families
PROFILE=PKG/'profiles/carrand_receiving_profiles_v1.json'

def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError(k)
    approval=load_json(paths['bed_selection'])
    if not approval['approved'] or approval['selected_family']!='middle':raise ValueError('Middle family selection required')
    bound=load_json(paths['bindings']);bindings={v['id']:v for v in bound['features']};source={};mean_step=None
    with paths['control'].open(encoding='utf-8') as f:
        for key,v in inv.JsonStream(f).events():
            if key=='mean_step_km':mean_step=(v['dy']+v['dx'])/2
            if key=='features' and v['id'] in bindings:source[v['id']]=v
    if len(source)!=3941 or mean_step is None:raise ValueError('Incomplete control stream')
    levels=load_json(paths['levels']);receivers={v['id']:v for v in levels['receivers']};selection=load_json(paths['lake_selection'])
    world,frame=inv.geometry(load_json(paths['geometry']));t=frame.transform;R=world.planet.radius_m
    def cumulative(p):
        lat=np.radians(t[3]+t[4]*p[:,1]+t[5]*p[:,0]);lon=np.radians(t[0]+t[1]*p[:,1]+t[2]*p[:,0]);a=np.sin(np.diff(lat)/2)**2+np.cos(lat[:-1])*np.cos(lat[1:])*np.sin(np.diff(lon)/2)**2
        return np.r_[0,np.cumsum(2*R*np.arcsin(np.sqrt(np.clip(a,0,1)))/1000)]
    profiles={};children={k:[] for k in source};geometry={};junctions={};warnings=[]
    for fid,f in source.items():
        b=bindings[fid];rc=f['r136_2c'];p=np.array([[q['y'],q['x']] for q in f['centreline_native']],float);cum=cumulative(p);legacy=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1)*mean_step)]
        if cum[-1]<=0 or np.any(np.diff(cum)<=0):raise ValueError('Degenerate geometry '+fid)
        if abs(float(legacy[-1])-rc['total_length_km'])>.011:raise ValueError('Legacy station metric drift '+fid)
        geometry[fid]=(p,cum,legacy)
        if b['parent']:
            if b['parent']!=f.get('joins') or rc['parent_id']!=b['parent']:raise ValueError('Parent identity drift')
            children[b['parent']].append(fid)
    queue=deque(sorted(bound['primary_bindings']));order=[];geo=[];g_off=[0];st_f=[];st_w=[];st_d=[];st_off=[0];rows=[]
    while queue:
        fid=queue.popleft();f=source[fid];b=bindings[fid];rc=f['r136_2c'];p,cum,legacy=geometry[fid];parent=b['parent'];root=b['root'];rate=float(rc['backgrade_rate_m_per_km'])
        if not 5/15<=rate<=5/8:raise ValueError('Backgrade outside author band')
        if parent is None:
            owner=bound['primary_bindings'][fid];code=owner['receiving_code'];level=float(selection['lakes']['osul']['design_surface_m']) if code==3 else receivers[fid]['design_local_surface_m'];mouth_depth=rc['mouth_depth_below_receiving_m'];mouth_abs=level-mouth_depth
            if code not in (3,5):raise ValueError('Unexpected primary receiver')
            junction=None
        else:
            parent_profile=profiles[parent];pp,pc,pl=geometry[parent];oldarc=rc['junction_arc_km'];station=float(np.clip(oldarc,0,pl[-1]))
            if abs(station-oldarc)>.0051:raise ValueError('Parent station outside source geometry '+fid)
            fraction=station/pl[-1];arc=float(np.interp(station,pl,pc));distance=arc if source[parent]['kind']=='trunk_valley' else pc[-1]-arc
            level=parent_profile['level'];mouth_depth=max(cfg['residual_depth_m'],parent_profile['mouth_depth']-parent_profile['rate']*distance);mouth_abs=level-mouth_depth
            point=[float(np.interp(station,pl,pp[:,i])) for i in range(2)];gap=float(cumulative(np.array([p[-1],point]))[-1]);pw=float(np.interp(fraction,[s['frac'] for s in source[parent]['stations']],[s['width_km'] for s in source[parent]['stations']]));cw=float(f['stations'][-1]['width_km'])
            junction=dict(parent=parent,preserved_legacy_arc_km=oldarc,source_fraction=fraction,physical_arc_from_parent_first_km=arc,physical_distance_from_parent_outlet_km=float(distance),parent_point_native_yx=point,child_endpoint_native_yx=p[-1].tolist(),gap_km=gap,parent_width_km=pw,child_width_km=cw,within_full_width_overlap=gap<=(pw+cw)/2,bed_m=mouth_abs)
            junctions[fid]=junction
            if not junction['within_full_width_overlap']:warnings.append(dict(id=fid,parent=parent,gap_km=gap,combined_half_width_km=(pw+cw)/2))
        profiles[fid]=dict(level=level,mouth_depth=float(mouth_depth),mouth_abs=mouth_abs,rate=rate)
        # Preserve original station locations on the stored polyline metric,
        # while applying the ruled m/km grade to physical spherical distance.
        frac=set((legacy/legacy[-1]).tolist());frac.update(float(s['frac']) for s in f['stations'])
        for child in children[fid]:frac.add(float(np.clip(source[child]['r136_2c']['junction_arc_km']/legacy[-1],0,1)))
        cap_distance=(mouth_depth-cfg['residual_depth_m'])/rate
        if 0<cap_distance<cum[-1]:
            cap_arc=cap_distance if f['kind']=='trunk_valley' else cum[-1]-cap_distance
            frac.add(float(np.interp(cap_arc,cum,legacy)/legacy[-1]))
        frac=np.array(sorted(frac));arc=np.interp(frac*legacy[-1],legacy,cum);distance=arc if f['kind']=='trunk_valley' else cum[-1]-arc
        depths=np.maximum(cfg['residual_depth_m'],mouth_depth-rate*distance)
        widths=np.interp(frac,[s['frac'] for s in f['stations']],[s['width_km'] for s in f['stations']])
        geo.extend(p);g_off.append(len(geo));st_f.extend(frac);st_w.extend(widths);st_d.extend(depths);st_off.append(len(st_f))
        rows.append(dict(id=fid,kind=f['kind'],root=root,parent=parent,receiver_level_m=level,mouth_depth_m=float(mouth_depth),mouth_bed_m=mouth_abs,backgrade_m_per_km=rate,physical_length_km=float(cum[-1]),legacy_length_km=float(legacy[-1]),legacy_generated_mouth_depth_m=rc['mouth_depth_below_receiving_m'],preserved_junction_arc_km=rc.get('junction_arc_km'),junction=junction))
        order.append(fid);queue.extend(sorted(children[fid]))
    if set(order)!=set(source):raise ValueError('Unresolved or cyclic parent graph')
    payload=report.with_name('CARRAND_RECEIVING_PROFILES_v1.npz')
    with payload.open('xb') as f:np.savez_compressed(f,geometry_native_yx=np.array(geo,np.float64),geometry_offset=np.array(g_off,np.int64),station_frac=np.array(st_f,np.float64),station_width_km=np.array(st_w,np.float64),station_depth_m=np.array(st_d,np.float64),station_offset=np.array(st_off,np.int64))
    differences=[r['mouth_depth_m']-r['legacy_generated_mouth_depth_m'] for r in rows if r['parent'] is not None]
    result=dict(schema='carrand-receiving-profiles-v1',inputs=cfg['inputs'],features=rows,feature_count=len(rows),primary_count=34,descendant_count=3907,residual_depth_m=cfg['residual_depth_m'],
                legacy_sign_error=dict(source='Historical R136 propagation adds inland distance to parent depth; v9 controls subtract it. Generated child values also ignore parent orientation.',corrected_generated_children=int(np.count_nonzero(np.abs(differences)>1e-9)),depth_change_range_m=[float(min(differences)),float(max(differences))],primary_authored_depths_changed=0),
                junction_geometry=dict(maximum_gap_km=max(v['gap_km'] for v in junctions.values()),outside_width_overlap_count=len(warnings),outside_width_overlap=warnings,physical_junctions_all_proven=not warnings),
                payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),geometry_modified=False,original_control_modified=False,terrain_adopted=False,
                scope='Parent-first absolute profile controls. Primary mouths/depths, all polylines, parent identities and source width stations unchanged. Generated branch depths repaired to actual parent beds. Geometric attachment gaps remain explicit; no raster carve or full-stage proof claimed.')
    dest=report.with_name('CARRAND_RECEIVING_PROFILES_v1.json');write_new_json(dest,result)
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Input changed '+k)
    write_new_json(report,dict(passed=True,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),feature_count=len(rows),legacy_sign_error=result['legacy_sign_error'],junction_geometry=result['junction_geometry'],scope=result['scope']))
if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),Path(families.__file__))))
