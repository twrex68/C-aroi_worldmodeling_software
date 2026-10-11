"""Independent Saral section accounting, joins and regional-context diagnostic."""
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import inventory_carrand_v4 as inv

PROFILE=PKG/'profiles/saral_sections_verify_v1.json'

def worker(report):
    p=load_json(PROFILE);checks={}
    for k,row in p['inputs'].items():checks[k+'_identity']=file_identity(ROOT/row['path'])['sha256']==row['sha256']
    c=load_json(ROOT/p['inputs']['candidate']['path']);route=load_json(ROOT/c['inputs']['route']['path'])
    checks['payload_identity']=file_identity(ROOT/c['payload']['path'])['sha256']==c['payload']['sha256']
    with np.load(ROOT/c['payload']['path'],allow_pickle=False) as a:d={k:a[k] for k in a.files}
    line=d['native_yx'];water=d['water_m'];bed=d['bed_m'];depth=d['depth_m'];s=d['chainage_km']
    checks['exact_approved_main_route']=np.array_equal(line,route['features'][0]['course_native_yx'])
    checks['all_finite']=all(np.isfinite(v).all() for v in d.values())
    checks['bed_water_depth_consistent']=np.array_equal(bed,water-depth)
    checks['water_monotone']=bool((np.diff(water)<=0).all());checks['bed_monotone']=bool((np.diff(bed)<=0).all())
    checks['positive_depth_and_width']=bool((depth>0).all() and (d['width_km']>0).all())
    for slug,index in [('saral',0),('carrand',-1)]:
        r=load_json(ROOT/c['inputs'][slug]['path'])
        with np.load(ROOT/r['payload']['path'],allow_pickle=False) as a:
            y,x=np.rint(line[index]).astype(int)-r['origin_native_yx'];hit=np.flatnonzero((a['cell_y']==y)&(a['cell_x']==x));dd=float(a['depth_m'][hit[0]])
        checks[slug+'_approved_level_and_bed']=bool(water[index]==r['surface_m'] and depth[index]==dd and bed[index]==r['surface_m']-dd)
    world,frame=inv.geometry(load_json(ROOT/c['inputs']['geometry']['path']))
    total=inv.length_km(line,world,frame)
    checks['spherical_length_agrees']=abs(total-s[-1])<1e-7
    for row in c['sections']:
        x=np.array(row['offset_km']);z=np.array(row['height_above_water_m']);i=row['vertex'];name=row['id']
        checks[name+'_matches_actual_profile']=bool(row['water_m']==water[i] and row['bed_m']==bed[i] and row['thalweg_depth_m']==depth[i] and row['water_width_km']==d['width_km'][i])
        checks[name+'_ordered_cross_section']=bool((np.diff(x)>0).all() and z.min()==-depth[i] and z[2]==z[5]==0.)
        checks[name+'_water_width_recomputed']=abs(x[5]-x[2]-row['water_width_km'])<1e-12
        angles=np.degrees(np.arctan([abs((z[1]-z[0])/(x[1]-x[0])/1000),abs((z[-1]-z[-2])/(x[-1]-x[-2])/1000)]))
        checks[name+'_wall_angles_recomputed']=bool(np.allclose(angles,[row['left_wall_angle_deg'],row['right_wall_angle_deg']],atol=1e-10,rtol=0))
    # Independent continuous-segment proximity check for nonlocal main-course
    # stations. Clearance report retains limited resolution; no swept polygon proof.
    t=frame.transform;lat=np.radians(t[3]+t[5]*line[:,0]);lon=np.radians(t[0]+t[1]*line[:,1]);rad=world.planet.radius_m/1000
    xyz=rad*np.c_[np.cos(lat)*np.cos(lon),np.cos(lat)*np.sin(lon),np.sin(lat)]
    pairs=cKDTree(xyz).query_pairs(float(d['width_km'].max()+2),output_type='ndarray')
    pairs=pairs[np.abs(s[pairs[:,1]]-s[pairs[:,0]])>2*d['width_km'].max()+3]
    clearance=np.linalg.norm(xyz[pairs[:,0]]-xyz[pairs[:,1]],axis=1)-(d['width_km'][pairs[:,0]]+d['width_km'][pairs[:,1]])/2
    checks['no_nonlocal_wet_overlap_at_stations']=bool(np.all(clearance>=0))
    # Diagnostic only: this support datum excludes final feature relief and fit.
    scaffold=load_json(ROOT/p['inputs']['scaffold']['path']);q=scaffold['parameters']['coarse_step_native_cells']
    with np.load(ROOT/p['inputs']['regional']['path'],allow_pickle=False) as a:
        origin=a['native_origin_yx'];base=map_coordinates(a['coarse_plain_datum_m'],[(line[:,0]-origin[0])/q,(line[:,1]-origin[1])/q],order=1,mode='nearest')
    deficit=np.maximum(water-base,0)
    artifact=report.parent/'SARAL_REGIONAL_DATUM_DIAGNOSTIC_v1.npz'
    with artifact.open('xb') as f:np.savez_compressed(f,chainage_km=s,regional_support_m=base,water_m=water,water_above_support_m=deficit)
    checks['no_approval_or_hydraulic_claim']=not c['approved'] and not c['hydraulics_computed'] and not c['terrain_adopted']
    checks={k:bool(v) for k,v in checks.items()}
    write_new_json(report,dict(passed=all(checks.values()),checks=checks,check_count=len(checks),regional_context={'path':artifact.relative_to(ROOT).as_posix(),**file_identity(artifact)},
        maximum_water_above_coarse_support_m=float(deficit.max()),stations_water_above_coarse_support=int(np.count_nonzero(deficit)),
        scope='Profile/section design consistency and exact accepted lake joins. Regional comparison is diagnostic; land/rim fitting, protected contacts, swept banks and hydraulic capacity remain unproven.'))

if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(inv.__file__)]))
