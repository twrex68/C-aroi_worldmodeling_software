"""Independent acceptance-bound geometry audit of a held tributary proposal."""
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
import inventory_carrand_v4 as inv

PROFILE=PKG/'profiles/saral_tributaries_verify_v1.json'


def worker(report):
    p=load_json(PROFILE);row=p['control']
    assert file_identity(ROOT/row['path'])['sha256']==row['sha256']
    c=load_json(ROOT/row['path']);route=load_json(ROOT/c['inputs']['route']['path'])
    main=load_json(ROOT/c['inputs']['main_sections']['path'])
    world,frame=inv.geometry(load_json(ROOT/c['inputs']['geometry']['path']))
    assert file_identity(ROOT/c['payload']['path'])['sha256']==c['payload']['sha256']
    assert file_identity(ROOT/main['payload']['path'])['sha256']==main['payload']['sha256']
    checks={};ties=[];length_error=0.;max_gap=0.;points_above=0
    with np.load(ROOT/main['payload']['path'],allow_pickle=False) as a:
        data={'saral.main':{k:a[k] for k in a.files}}
    with np.load(ROOT/c['payload']['path'],allow_pickle=False) as a:
        for branch in c['branches']:
            prefix=branch['payload_prefix']+'_'
            data[branch['id']]={k[len(prefix):]:a[k] for k in a.files if k.startswith(prefix)}
    checks['all_77_ids_once']=bool(len(c['branches'])==77 and len(data)==78 and set(data)=={f['id'] for f in route['features']})
    checks['exact_11_22_44_hierarchy']=c['counts']=={'1':11,'2':22,'3':44}
    rows={b['id']:b for b in c['branches']}
    for f in route['features'][1:]:
        ident=f['id'];a=data[ident];b=rows[ident];parent=data[f['parent']];j=f['junction_parent_vertex']
        checks[ident+'_approved_path_exact']=bool(np.array_equal(a['native_yx'],np.asarray(f['course_native_yx'])))
        checks[ident+'_finite_geometry']=bool(all(np.isfinite(v).all() for v in a.values()))
        checks[ident+'_water_and_bed_descend']=bool(np.all(np.diff(a['water_m'])<0) and np.all(np.diff(a['bed_m'])<0))
        checks[ident+'_submerged_positive_width']=bool(np.all(a['width_km']>0) and np.all(a['water_m']>a['bed_m']) and np.allclose(a['water_m']-a['bed_m'],a['depth_m'],atol=1e-10,rtol=0))
        checks[ident+'_parent_geometry_and_datums']=bool(np.array_equal(a['native_yx'][-1],parent['native_yx'][j]) and a['water_m'][-1]==parent['water_m'][j] and a['bed_m'][-1]==parent['bed_m'][j] and a['width_km'][-1]<parent['width_km'][j])
        ties.append(dict(id=ident,water_error_m=float(a['water_m'][-1]-parent['water_m'][j]),bed_error_m=float(a['bed_m'][-1]-parent['bed_m'][j])))
        t=frame.transform;line=a['native_yx'];lat=np.radians(t[3]+t[5]*line[:,0]);lon=np.radians(t[0]+t[1]*line[:,1])
        h=np.sin(np.diff(lat)/2)**2+np.cos(lat[:-1])*np.cos(lat[1:])*np.sin(np.diff(lon)/2)**2
        s=np.r_[0,np.cumsum(2*world.planet.radius_m/1000*np.arcsin(np.sqrt(np.clip(h,0,1))))]
        length_error=max(length_error,float(np.max(abs(a['chainage_km']-s))))
        gap=a['water_m']-a['regional_support_m'];max_gap=max(max_gap,float(gap.max()));points_above+=int(np.count_nonzero(gap>0))
    checks['independent_haversine_lengths']=length_error<1e-7
    checks['support_deficit_reported']=abs(max_gap-c['maximum_water_above_coarse_support_m'])<1e-9
    checks['approval_and_flow_not_assumed']=bool(c['approved'] is False and c['terrain_adopted'] is False and c['hydrology_computed'] is False and c['flow_permanence'] is None and c['discharge'] is None)
    for sec in c['sections']:
        a=data[sec['feature_id']];i=sec['vertex'];x=np.array(sec['offset_km']);z=np.array(sec['height_above_water_m'])
        checks[sec['id']+'_section_matches_payload']=bool(np.all(np.diff(x)>0) and abs((x[5]-x[2])*1000-sec['width_m'])<1e-8 and sec['depth_m']==a['depth_m'][i] and z[3]==-a['depth_m'][i] and z[0]==a['left_rim_above_water_m'][i] and z[-1]==a['right_rim_above_water_m'][i])
    write_new_json(report,dict(passed=bool(all(checks.values())),checks=checks,check_count=len(checks),junctions=ties,maximum_chainage_error_km=length_error,maximum_water_above_coarse_support_m=max_gap,branch_stations_water_above_coarse_support=points_above,scope='All accepted branch vertices, explicit centreline geometry, cross-section samples and zero-step centreline ties. Does not certify swept-bank topology, actual confluence surfaces, headwater land joins, protected terrain, flow permanence or hydraulics.'))


if __name__=='__main__':
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(inv.__file__)]))
