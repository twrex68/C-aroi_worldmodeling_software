"""Independently check link locality, untouched controls and all family profiles."""
from pathlib import Path
import numpy as np
import inventory_carrand_v4 as inv
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_valley_links_verify_v1.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    if not all(file_identity(p)['sha256']==cfg['inputs'][k]['sha256'] for k,p in paths.items()):raise ValueError('Inputs')
    old,new=load_json(paths['original']),load_json(paths['repaired'])
    def pack(r):
        p=ROOT/r['payload']['path']
        if file_identity(p)['sha256']!=r['payload']['sha256']:raise ValueError('Payload')
        with np.load(p,allow_pickle=False) as f:return {k:f[k] for k in f.files}
    a,b=pack(old),pack(new);before={r['id']:r for r in old['features']};rows={r['id']:r for r in new['features']};ix={r['id']:i for i,r in enumerate(new['features'])}
    world,frame=inv.geometry(load_json(paths['geometry']));t=frame.transform;R=world.planet.radius_m/1000
    def arc(p):
        lat=np.radians(t[3]+t[4]*p[:,1]+t[5]*p[:,0]);lon=np.radians(t[0]+t[1]*p[:,1]+t[2]*p[:,0]);h=np.sin(np.diff(lat)/2)**2+np.cos(lat[:-1])*np.cos(lat[1:])*np.sin(np.diff(lon)/2)**2
        return np.r_[0,np.cumsum(2*R*np.arcsin(np.sqrt(np.clip(h,0,1))))]
    def curve(data,i):
        lo,hi=data['geometry_offset'][i:i+2];s,e=data['station_offset'][i:i+2]
        return data['geometry_native_yx'][lo:hi],data['station_frac'][s:e],data['station_width_km'][s:e],data['station_depth_m'][s:e]
    p,_,_,_=curve(a,0);mean_step=old['features'][0]['legacy_length_km']/np.linalg.norm(np.diff(p,axis=0),axis=1).sum()
    checks={k:True for k in ['all_original_vertices_exact','only_148_gap_children_extended','all_primary_geometry_depths_receivers_exact','all_parent_ids_roots_anchors_exact','all_widths_preserved_at_original_positions','all_new_profiles_follow_spherical_backgrade','all_3907_parent_bed_joins_continuous','all_generated_profiles_monotone','all_appended_links_end_at_exact_parent_point','all_links_local_and_well_sampled','all_parent_width_overlaps_recomputed','all_parent_anchors_on_original_parent_geometry','all_profile_mouths_exact']}
    gaps={r['id'] for r in old['junction_geometry']['outside_width_overlap']};changed=0;worst=0.;largest_depth_change=0.;joins=[]
    for i,r in enumerate(new['features']):
        prev=before[r['id']];op,of,ow,od=curve(a,i);p,sf,sw,sd=curve(b,i);count=len(op);added=len(p)>count
        checks['all_original_vertices_exact'] &= np.array_equal(p[:count],op)
        checks['only_148_gap_children_extended'] &= added==(r['id'] in gaps)
        checks['all_parent_ids_roots_anchors_exact'] &= r['parent']==prev['parent'] and r['root']==prev['root'] and r['preserved_junction_arc_km']==prev['preserved_junction_arc_km']
        physical=arc(p);legacy=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1)*mean_step)]
        positions=of*prev['legacy_length_km']/legacy[-1]
        checks['all_widths_preserved_at_original_positions'] &= np.allclose(np.interp(positions,sf,sw),ow,atol=1e-10,rtol=0)
        distance=np.interp(sf*legacy[-1],legacy,physical)
        if r['kind']!='trunk_valley':distance=physical[-1]-distance
        expected=np.maximum(10.,r['mouth_depth_m']-r['backgrade_m_per_km']*distance)
        checks['all_new_profiles_follow_spherical_backgrade'] &= np.allclose(sd,expected,atol=1e-8,rtol=0)
        slope=np.diff(r['receiver_level_m']-sd)
        checks['all_generated_profiles_monotone'] &= np.all(slope>=-1e-9) if r['kind']=='trunk_valley' else np.all(slope<=1e-9)
        outlet=0 if r['kind']=='trunk_valley' else -1
        checks['all_profile_mouths_exact'] &= abs(sd[outlet]-r['mouth_depth_m'])<1e-9
        largest_depth_change=max(largest_depth_change,abs(r['mouth_depth_m']-prev['mouth_depth_m']))
        if not r['parent']:
            checks['all_primary_geometry_depths_receivers_exact'] &= np.array_equal(p,op) and r['mouth_depth_m']==prev['mouth_depth_m'] and r['receiver_level_m']==prev['receiver_level_m']
            continue
        parent=rows[r['parent']];pp,pf,pw,pd=curve(b,ix[r['parent']]);j=r['junction'];original_j=prev['junction'];parent_old,_,_,_=curve(a,ix[r['parent']])
        pl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(parent_old,axis=0),axis=1)*mean_step)]
        oldstation=original_j['source_fraction']*before[r['parent']]['legacy_length_km']
        target=np.array([np.interp(oldstation,pl,parent_old[:,k]) for k in range(2)])
        checks['all_parent_anchors_on_original_parent_geometry'] &= np.allclose(target,j['parent_point_native_yx'],atol=1e-9,rtol=0)
        checks['all_parent_ids_roots_anchors_exact'] &= np.array_equal(j['parent_point_native_yx'],original_j['parent_point_native_yx'])
        discrepancy=abs(float(np.interp(j['source_fraction'],pf,pd))-r['mouth_depth_m']);worst=max(worst,discrepancy)
        checks['all_3907_parent_bed_joins_continuous'] &= discrepancy<1e-8 and r['receiver_level_m']==parent['receiver_level_m'] and ix[r['parent']]<i
        gap=arc(np.array([p[-1],target]))[-1]
        checks['all_parent_width_overlaps_recomputed'] &= gap<=(j['parent_width_km']+j['child_width_km'])/2+1e-8
        if added:
            changed+=1;link=p[count-1:];length=arc(link)
            checks['all_appended_links_end_at_exact_parent_point'] &= np.array_equal(link[-1],original_j['parent_point_native_yx'])
            # Maximum connector length and distance from its start bound the
            # local repair without pretending to certify protected terrain.
            radii=np.array([arc(np.array([link[0],q]))[-1] for q in link])
            checks['all_links_local_and_well_sampled'] &= length[-1]<original_j['gap_km']*1.15 and radii.max()<original_j['gap_km']*1.10 and np.diff(length).max()<=.2625
            joins.append(dict(id=r['id'],added_length_km=float(length[-1]),remaining_gap_km=float(gap)))
    checks['all_3941_features_same_order']=list(before)==list(rows)
    checks['exactly_148_generated_repairs']=changed==148
    checks['original_source_files_unchanged']=all(file_identity(p)['sha256']==cfg['inputs'][k]['sha256'] for k,p in paths.items())
    checks['physical_carve_not_overclaimed']=not new['physical_raster_junctions_proven'] and not new['terrain_adopted'] and not new['original_control_modified']
    write_new_json(report,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},check_count=len(checks),features=len(rows),repaired=changed,maximum_bed_join_error_m=worst,maximum_generated_mouth_depth_change_m=largest_depth_change,links=joins,scope='Independent geometric and longitudinal-profile verification. All primary controls and original geometry prefixes preserved; 148 local links close geometric gaps. Full protected-terrain and actual glacial/raster joins remain to be demonstrated.'))


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),)))
