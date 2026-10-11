"""Independent same-native-cell donor checks and full coarse-grid regression."""
from pathlib import Path
import ast
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from carrand_saral_terrain_reader_v13 import SaralSystemTerrain
from carrand_falls_edge_reader_v1 import sample as edge_sample
PROFILE=PKG/'profiles/carrand_falls_edge_v1.json'


def worker(report):
    p=load_json(PROFILE)
    for r in p['inputs'].values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    model=SaralSystemTerrain(ROOT/p['inputs']['manifest']['path']);f=model.base.falls;a=model.estuary.data
    earlier=load_json(ROOT/p['inputs']['grid_before']['path'])['result'];payload=earlier['payload']
    assert file_identity(ROOT/payload['path'])['sha256']==payload['sha256']
    with np.load(ROOT/payload['path'],allow_pickle=False) as z:old={k:z[k] for k in z.files}
    ee,nn=np.meshgrid(a['east_km'],a['north_km']);yy,xx=f._native(ee,nn)
    checks={};same=True;new_rows=[];claimed=0
    for start in range(0,ee.size,2048):
        indices=np.arange(start,min(start+2048,ee.size));y=yy.ravel()[indices];x=xx.ravel()[indices];q=model.sample_native(y,x);new=q['falls_edge_extended'];claimed+=int(new.sum())
        for current,previous in [('kind','kind'),('feature_id','feature_id'),('solid_m','bed_m'),('water_m','water_m'),('estuary_applied','estuary_applied')]:same&=np.array_equal(q[current][~new],old[previous][indices[~new]],equal_nan=True)
        for j in np.flatnonzero(new):new_rows.append(dict(index=int(indices[j]),east_km=float(ee.ravel()[indices[j]]),north_km=float(nn.ravel()[indices[j]]),water_m=float(q['water_m'][j]),bed_m=float(q['solid_m'][j]),feature_id=int(q['feature_id'][j])))
    checks['all_other_86411_grid_results_exact']=bool(same)
    checks['exactly_five_upstream_grid_points_resolved']=claimed==5 and {r['index'] for r in new_rows}==set(np.flatnonzero(a['unsupported_water']))
    checks['own_upstream_datums_retained']=all(399<r['water_m']<401 if r['east_km']<10 else 249<r['water_m']<251 for r in new_rows)
    # Probe all fine dry coastal centres near wet cells at four subcell corners.
    wet=f.base['wet'];edge=~wet&ndimage.binary_dilation(wet,np.ones((3,3),bool));iy,ix=np.nonzero(edge);fo=f.base['fine_origin_native_yx'];fs=f.base['fine_step_native_yx']
    py=np.concatenate([fo[0]+(iy+dy)*fs[0] for dy,dx in ((-.49,-.49),(-.49,.49),(.49,-.49),(.49,.49))]);px=np.concatenate([fo[1]+(ix+dx)*fs[1] for dy,dx in ((-.49,-.49),(-.49,.49),(.49,-.49),(.49,.49))])
    donor_ok=True;exact=True;native_ok=True;other_old=True;n_applied=0;max_distance=0.;remaining=0
    for start in range(0,len(py),2048):
        y=py[start:start+2048];x=px[start:start+2048]
        q=model.sample_native(y,x);used=q['falls_edge_extended'];z=edge_sample(f,y,x,used)
        v=np.flatnonzero(used);n_applied+=len(v)
        if len(v):
            dy=z['donor_fine_y'][v];dx=z['donor_fine_x'][v];sy=fo[0]+dy*fs[0];sx=fo[1]+dx*fs[1]
            donor_ok&=np.all(np.floor(sy+.5)==np.rint(y[v])) and np.all(np.floor(sx+.5)==np.rint(x[v])) and np.all(wet[dy,dx])
            exact&=np.array_equal(q['water_m'][v],f.base['water_surface_m'][dy,dx]) and np.array_equal(q['solid_m'][v],f.base['bed_elevation_m'][dy,dx])
            origin=f.levels['native_origin_yx'];native_ok&=np.all(f.original_wet[np.rint(y[v]).astype(int)-origin[0],np.rint(x[v]).astype(int)-origin[1]])
            other_old&=np.all(q['feature_id'][v]==5) and not q['water_is_mean_sea_reference'][v].any()
            max_distance=max(max_distance,float(z['donor_distance_km'][v].max()))
        native=model.estuary.sample_native(y,x)['native_wet'];remaining+=int(np.count_nonzero(native&(q['kind']==0)))
    checks.update(every_donor_same_original_native_cell=bool(donor_ok),all_donor_water_and_bed_values_exact=bool(exact),no_original_dry_native_cell_flooded=bool(native_ok),upstream_water_not_relabelled_estuary=bool(other_old),fine_coast_probes_exercised=n_applied>0)
    write_new_json(report,dict(passed=all(checks.values()),checks=checks,inputs=p['inputs'],resolved_grid_points=new_rows,measurements=dict(coarse_grid_points=ee.size,fine_coast_corner_probes=len(py),fine_corner_extensions=n_applied,maximum_donor_distance_km=max_distance,remaining_native_wet_unsupported_probe_points=remaining),scope='Coast sampling repair only inside the same original wet native cell and saved fine grid. Exact accepted values retained; all other coarse queries replayed. Remaining unsupported probes, if any, are not silently extrapolated.'))


if __name__=='__main__':
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        source=queue.pop()
        for node in ast.walk(ast.parse(source.read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
