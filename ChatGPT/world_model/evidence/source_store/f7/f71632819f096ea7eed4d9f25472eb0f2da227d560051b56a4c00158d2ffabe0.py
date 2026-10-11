"""Independent whole-family identity, primary-depth and parent-profile checks."""
from pathlib import Path
import numpy as np
import inventory_carrand_v4 as inv
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_receiving_profiles_verify_v1.json'
def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()};checks={}
    checks['input_hashes']=all(file_identity(p)['sha256']==cfg['inputs'][k]['sha256'] for k,p in paths.items())
    r=load_json(paths['profiles']);rows={v['id']:v for v in r['features']};order={v['id']:i for i,v in enumerate(r['features'])};bound=load_json(paths['bindings']);bindings={v['id']:v for v in bound['features']}
    p=ROOT/r['payload']['path'];checks['payload_hash']=file_identity(p)['sha256']==r['payload']['sha256']
    with np.load(p,allow_pickle=False) as a:data={k:a[k] for k in a.files}
    world,frame=inv.geometry(load_json(paths['geometry']));t=frame.transform;R=world.planet.radius_m
    def lengths(p):
        lat=np.radians(t[3]+t[4]*p[:,1]+t[5]*p[:,0]);lon=np.radians(t[0]+t[1]*p[:,1]+t[2]*p[:,0]);v=np.sin(np.diff(lat)/2)**2+np.cos(lat[:-1])*np.cos(lat[1:])*np.sin(np.diff(lon)/2)**2
        return 2*R*np.arctan2(np.sqrt(v),np.sqrt(np.maximum(0,1-v)))/1000
    def curve(fid):
        i=order[fid];a,b=data['station_offset'][i:i+2];return data['station_frac'][a:b],data['station_width_km'][a:b],data['station_depth_m'][a:b]
    seen=set();source_ok=True;primary_ok=True;profile_ok=True;width_ok=True;geometry_ok=True;metric_ok=True;parent_ok=True;continuity_ok=True;roundtrip_ok=True;worst=0.;old_diffs=[];mean_step=None
    levels={v['id']:v['design_local_surface_m'] for v in load_json(paths['levels'])['receivers']};osul=load_json(paths['lake_selection'])['lakes']['osul']['design_surface_m']
    with paths['control'].open(encoding='utf-8') as stream:
        for key,f in inv.JsonStream(stream).events():
            if key=='mean_step_km':mean_step=(f['dy']+f['dx'])/2
            if key!='features' or f['id'] not in rows:continue
            fid=f['id'];seen.add(fid);row=rows[fid];b=bindings[fid];rc=f['r136_2c'];i=order[fid];a,z=data['geometry_offset'][i:i+2];poly=data['geometry_native_yx'][a:z];original=np.array([[v['y'],v['x']] for v in f['centreline_native']]);geometry_ok &= np.array_equal(poly,original)
            source_ok &= row['root']==b['root'] and row['parent']==f.get('joins') and row['preserved_junction_arc_km']==rc.get('junction_arc_km') and row['legacy_generated_mouth_depth_m']==rc['mouth_depth_below_receiving_m']
            sf,sw,sd=curve(fid);sph=np.r_[0,np.cumsum(lengths(poly))];legacy=np.r_[0,np.cumsum(np.linalg.norm(np.diff(poly,axis=0),axis=1)*mean_step)];arc=np.interp(sf*legacy[-1],legacy,sph);distance=arc if f['kind']=='trunk_valley' else sph[-1]-arc
            metric_ok &= abs(sph[-1]-row['physical_length_km'])<1e-8 and abs(legacy[-1]-row['legacy_length_km'])<1e-8
            width_ok &= all(np.interp(st['frac'],sf,sw)==st['width_km'] for st in f['stations'])
            expected=np.maximum(10.,row['mouth_depth_m']-rc['backgrade_rate_m_per_km']*distance);profile_ok &= np.allclose(sd,expected,atol=1e-9,rtol=0)
            downstream=np.diff(row['receiver_level_m']-sd)
            profile_ok &= np.all(downstream>=-1e-9) if f['kind']=='trunk_valley' else np.all(downstream<=1e-9)
            endpoint=0 if f['kind']=='trunk_valley' else -1;roundtrip_ok &= sd[endpoint]==row['mouth_depth_m'] and row['receiver_level_m']-sd[endpoint]==row['mouth_bed_m']
            if row['parent'] is None:
                expected_level=osul if b['root_receiving_code']==3 else levels[fid]
                primary_ok &= row['receiver_level_m']==expected_level and row['mouth_depth_m']==rc['mouth_depth_below_receiving_m'] and row['mouth_bed_m']==expected_level-rc['mouth_depth_below_receiving_m']
            else:
                par=rows[row['parent']];pf,pw,pd=curve(row['parent']);junction=row['junction'];parent_depth=float(np.interp(junction['source_fraction'],pf,pd));difference=abs(parent_depth-row['mouth_depth_m']);worst=max(worst,difference)
                continuity_ok &= difference<1e-9 and row['receiver_level_m']==par['receiver_level_m'];parent_ok &= order[row['parent']]<i
                old_diffs.append(row['mouth_depth_m']-rc['mouth_depth_below_receiving_m'])
    checks.update(all_3941_source_features_exact=seen==set(bindings)==set(rows),all_geometry_vertices_bit_exact=geometry_ok,all_original_width_stations_exact=width_ok,parents_roots_and_saved_junctions_unchanged=source_ok,all_34_primary_depths_and_receivers_exact=primary_ok,parent_first_acyclic=parent_ok,all_3907_profile_junctions_continuous=continuity_ok,all_profiles_rise_inland_with_10m_residual=profile_ok,physical_spherical_lengths=metric_ok,all_saved_mouth_beds_roundtrip_exact=roundtrip_ok,legacy_generated_depth_repairs_count=np.count_nonzero(np.abs(old_diffs)>1e-9)==3905,geometric_gaps_not_hidden=r['junction_geometry']['outside_width_overlap_count']==148 and not r['junction_geometry']['physical_junctions_all_proven'],no_raster_or_terrain_adoption=not r['terrain_adopted'] and not r['geometry_modified'])
    write_new_json(report,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},maximum_profile_junction_discrepancy_m=worst,feature_count=len(rows),scope='Full family source preservation and parent-first vertical profile continuity. The 148 geometric gaps remain unproven physical joins; no raster carve or finished terrain claim.'))
if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),)))
