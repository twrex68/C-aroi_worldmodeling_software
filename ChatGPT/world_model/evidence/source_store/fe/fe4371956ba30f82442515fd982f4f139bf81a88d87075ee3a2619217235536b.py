"""Illustrative depth sensitivity; preserve already selected northern beds."""
from pathlib import Path
import numpy as np
import inventory_carrand_v4 as inv
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_falls_sensitivity_v1.json'

def sample(a,p,origin,step):
    q=(p-origin)/step;i=np.floor(q).astype(int);f=q-i;y,x=i.T;fy,fx=f.T
    if np.any(y<0) or np.any(x<0) or np.any(y>=a.shape[0]-1) or np.any(x>=a.shape[1]-1):raise ValueError('Sample outside fine-grid interpolation support')
    return np.where(fx>=fy,(1-fx)*a[y,x]+(fx-fy)*a[y,x+1]+fy*a[y+1,x+1],(1-fy)*a[y,x]+fx*a[y+1,x+1]+(fy-fx)*a[y+1,x])

def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError(k)
    design=load_json(paths['design']);pp=ROOT/design['payload']['path']
    if file_identity(pp)['sha256']!=design['payload']['sha256']:raise ValueError('Design payload')
    with np.load(pp,allow_pickle=False) as f:a={k:f[k] for k in f.files}
    wet=a['wet'];u=a['potential'];known=a['known_northern_overlap'];base=a['depth_m'];water=a['water_surface_m']
    start=float(u[known].max());end=design['fronts'][0]['layout_scalar']*design['design_parameters']['join_end_fraction_of_first_front']
    taper=np.clip((u-start)/(end-start),0,1);taper=taper*taper*(3-2*taper);taper[known]=0
    out=dict(sensitivity_weight=taper);rows=[];checks={}
    for name,scale in cfg['depth_factors'].items():
        d=base+(scale-1)*(base-design['design_parameters']['bank_minimum_depth_m'])*taper
        d[known]=base[known];out[name+'_depth_m']=d
        checks[name+'_selected_northern_depths_exact']=np.array_equal(d[known],base[known])
        checks[name+'_all_wet_positive']=np.all(d[wet]>0)
        pools=[]
        coord=np.interp(u[wet],[0,*[r['layout_scalar'] for r in design['fronts']],1],[0,*[r['chainage_km'] for r in design['fronts']],design['layout_coordinate_end_km']])
        for r in design['fronts']:
            mask=(coord>=r['chainage_km'])&(coord<=r['chainage_km']+r['pool_length_km'])
            pools.append(dict(id=r['id'],maximum_raster_depth_m=float(d[wet][mask].max())))
        rows.append(dict(id=name,depth_factor=scale,maximum_depth_m=float(d[wet].max()),pool_maxima=pools))
    # A guide section with actual spherical stationing, exact front crossings
    # included explicitly, and analytic vertical faces rather than pixel ramps.
    falls=load_json(paths['falls']);p=np.array(falls['falls']['course_native_yx'],float)
    origin=a['fine_origin_native_yx'];step=a['fine_step_native_yx']
    last=p[-1];endx=origin[1]+(wet.shape[1]-1.01)*step[1]
    p=np.vstack([p,[last[0],endx]])
    world,frame=inv.geometry(load_json(paths['geometry']));t=frame.transform
    def arcs(p):
        lat=np.radians(t[3]+t[4]*p[:,1]+t[5]*p[:,0]);lon=np.radians(t[0]+t[1]*p[:,1]+t[2]*p[:,0]);h=np.sin(np.diff(lat)/2)**2+np.cos(lat[:-1])*np.cos(lat[1:])*np.sin(np.diff(lon)/2)**2
        return np.r_[0,np.cumsum(2*world.planet.radius_m*np.arcsin(np.sqrt(np.clip(h,0,1)))/1000)]
    arc=arcs(p);sg=np.unique(np.r_[np.linspace(arc[0],arc[-1],12001),[r['chainage_km'] for r in design['fronts']]])
    pg=np.c_[np.interp(sg,arc,p[:,0]),np.interp(sg,arc,p[:,1])];q=sample(u,pg,origin,step)
    # Near the 351-vertex guide, front positions differ by only interpolation
    # tolerance. Actual intersections are located from the saved scalar.
    if np.any(np.diff(q)<-1e-7):raise ValueError('Guide is not downstream ordered')
    crossings=[float(np.interp(r['layout_scalar'],q,sg)) for r in design['fronts']]
    sg=np.unique(np.r_[sg,crossings,np.nextafter(crossings,-np.inf)])
    pg=np.c_[np.interp(sg,arc,p[:,0]),np.interp(sg,arc,p[:,1])];q=sample(u,pg,origin,step)
    for cross,row in zip(crossings,design['fronts']):
        q[sg==cross]=row['layout_scalar'];q[sg==np.nextafter(cross,-np.inf)]=np.nextafter(row['layout_scalar'],-np.inf)
    sw=np.interp(q,a['profile_scalar'],a['profile_water_surface_m']);sd=np.interp(q,a['profile_scalar'],a['profile_axis_depth_m']);clear=sample(a['bank_clearance_km'],pg,origin,step)
    base_depth=2+(sd-2)*(1-np.exp(-clear/design['design_parameters']['bank_depth_scale_km']))
    join=q<end;sw[join]=sample(water,pg[join],origin,step);base_depth[join]=sample(base,pg[join],origin,step)
    tw=np.clip((q-start)/(end-start),0,1);tw=tw*tw*(3-2*tw)
    out.update(section_native_yx=pg,section_chainage_km=sg,section_water_surface_m=sw,section_scalar=q)
    for name,scale in cfg['depth_factors'].items():out['section_'+name+'_bed_m']=sw-(base_depth+(scale-1)*(base_depth-2)*tw)
    checks['all_section_samples_finite']=all(np.isfinite(out[k]).all() for k in out if k.startswith('section_'))
    checks['families_ordered']=np.all(out['shallower_depth_m'][wet]<=out['middle_depth_m'][wet]) and np.all(out['middle_depth_m'][wet]<=out['deeper_depth_m'][wet])
    checks['middle_identical_to_design']=np.array_equal(out['middle_depth_m'][wet],base[wet])
    checks['approved_front_intersections_retained']=max(abs(c-r['chainage_km']) for c,r in zip(crossings,design['fronts']))<.01
    payload=report.with_name('CARRAND_FALLS_DEPTH_SENSITIVITY_v1.npz')
    with payload.open('xb') as f:np.savez_compressed(f,**out)
    dest=report.with_name('CARRAND_FALLS_DEPTH_SENSITIVITY_v1.json')
    write_new_json(dest,dict(schema='carrand-falls-depth-sensitivity-v1',inputs=cfg['inputs'],families=rows,payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),checks={k:bool(v) for k,v in checks.items()},guide_front_crossings_km=crossings,scope='Illustrative sensitivity, not a probability or measured range: 0.7 / 1.0 / 1.3 of the new depth excess above the 2 m bank minimum, smoothly disabled at the already selected northern overlap. All water levels, front widths and locations identical across families. New Falls depths remain unselected; the northern middle selection is unchanged.',selected_family=None,terrain_adopted=False))
    write_new_json(report,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),families=rows))

if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),)))
