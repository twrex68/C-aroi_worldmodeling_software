"""Independent bed support, authored constraints and finite-area volume checks."""
from pathlib import Path
import math
import numpy as np
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
import inventory_carrand_v4 as inv
PROFILE=PKG/'profiles/carrand_channel_bed_review_v1.json'
def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()};checks={}
    checks['pinned_inputs']=all(file_identity(p)['sha256']==cfg['inputs'][k]['sha256'] for k,p in paths.items())
    bed=load_json(paths['beds']);levels=load_json(paths['levels']);part=load_json(paths['partition'])
    def data(r):
        p=ROOT/r['payload']['path']
        if file_identity(p)['sha256']!=r['payload']['sha256']:raise ValueError('Payload hash')
        with np.load(p,allow_pickle=False) as a:return {k:a[k] for k in a.files}
    pack=data(bed);z=data(levels)['water_surface_m'];features=data(part)['feature_code'];domain=features>0;origin=pack['native_origin_yx'];y,x=np.nonzero(domain);world,frame=inv.geometry(load_json(paths['geometry']));t=frame.transform
    if t[2]!=0 or t[4]!=0:raise ValueError('Independent exact rectangular-cell area check requires unrotated geographic frame')
    # Exact spherical strip integration, rather than producer's sinc formula.
    north=np.radians(t[3]+t[5]*(y+origin[0]-.5));south=np.radians(t[3]+t[5]*(y+origin[0]+.5))
    area=world.planet.radius_m**2*abs(math.radians(t[1]))*abs(np.sin(north)-np.sin(south))/1e6
    for family in bed['scenarios']:
        name=family['name'];d=pack[name+'_depth_m'];depth=d[domain]
        checks[name+'_only_connected_water']=np.array_equal(np.isfinite(d),domain) and np.min(depth)>0
        checks[name+'_all_beds_submerged']=np.all(z[domain]-depth<z[domain])
        checks[name+'_finite_volume']=abs(np.dot(depth,area)/1000-family['total_corridor_volume_km3'])<1e-7
        for basin in family['basins']:
            inside=features[domain]==basin['code'];values=depth[inside];weights=area[inside]
            checks[name+'_'+basin['label']+'_saved_statistics']=abs(float(values.max())-basin['maximum_depth_m'])<1e-8 and abs(float(np.dot(values,weights)/weights.sum())-basin['area_weighted_mean_depth_m'])<1e-8 and abs(float(np.dot(values,weights)/1000)-basin['volume_km3'])<1e-7
        for row in levels['receivers']:
            py,px=np.array(row['support_cell_yx'])-origin
            checks[name+'_'+row['id']+'_authored_depth_exact']=d[py,px]==row['depth_below_receiving_m'] and z[py,px]-d[py,px]==row['design_mouth_bed_m']
    checks['all_cells_scenario_order']=np.all(pack['shallower_depth_m'][domain]<=pack['middle_depth_m'][domain]+1e-9) and np.all(pack['middle_depth_m'][domain]<=pack['deeper_depth_m'][domain]+1e-9)
    checks['scenario_not_auto_selected']=bed['selected_family'] is None and not any(v['selected'] for v in bed['scenarios']) and not bed['physical_beds_approved'] and not bed['terrain_adopted']
    checks['unchanged_inputs']=all(file_identity(p)['sha256']==cfg['inputs'][k]['sha256'] for k,p in paths.items())
    write_new_json(report,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},scope='Artifact, topology, submerged bed, finite spherical storage and exact authored-mouth constraints. No bathymetric or hydraulic validation.'))
if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),)))
