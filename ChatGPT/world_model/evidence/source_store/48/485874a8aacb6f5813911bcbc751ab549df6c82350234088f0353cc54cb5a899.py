"""Measure existing northern controls at the approved Falls fine-grid boundary."""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
import build_carrand_families_v1 as families
PROFILE=PKG/'profiles/carrand_falls_interface_v1.json'

def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError(k)
    levels=families.payload(load_json(paths['levels']));beds=families.payload(load_json(paths['beds']));fronts=families.payload(load_json(paths['fronts']))
    with np.load(paths['patch'],allow_pickle=False) as a:wet=a['wet_after']
    origin=levels['native_origin_yx'];cy,cx=fronts['fine_origin_native_yx'];dy,dx=fronts['fine_step_native_yx']
    surface=levels['water_surface_m'];depth=beds['middle_depth_m'];domain=np.isfinite(surface)
    rows=[]
    for key in ['incoming_port','outgoing_port']:
        y,x=np.nonzero(fronts[key]);ny=np.floor(cy+y*dy+.5).astype(int)-origin[0];nx=np.floor(cx+x*dx+.5).astype(int)-origin[1]
        v=surface[ny,nx];d=depth[ny,nx];finite=np.isfinite(v)
        rows.append(dict(port=key,fine_cells=len(y),native_known_cells=int(finite.sum()),native_bbox=[int(ny.min()+origin[0]),int(ny.max()+origin[0]),int(nx.min()+origin[1]),int(nx.max()+origin[1])],level_range_m=[float(v[finite].min()),float(v[finite].max())] if finite.any() else None,depth_range_m=[float(d[finite].min()),float(d[finite].max())] if finite.any() else None))
    y,x=np.nonzero(levels['control_kind']==4);points=np.c_[y+origin[0],x+origin[1]]
    rows.append(dict(port='northern_full_head',cells=len(y),native_bbox=[int(points[:,0].min()),int(points[:,0].max()),int(points[:,1].min()),int(points[:,1].max())],points_native_yx=points.tolist(),depth_m=depth[y,x].tolist(),level_m=surface[y,x].tolist()))
    # Record the narrow transition context without loading full-sheet terrain.
    ys=slice(1530-origin[0],1600-origin[0]);xs=slice(4540-origin[1],4595-origin[1]);lab,n=ndi.label(wet&~domain,np.ones((3,3),bool))
    out=report.with_name('CARRAND_FALLS_INTERFACE_v1.npz')
    with out.open('xb') as f:np.savez_compressed(f,wet=wet[ys,xs],known_water=domain[ys,xs],level_m=surface[ys,xs],depth_m=depth[ys,xs],outside_component=lab[ys,xs],native_origin_yx=np.array([1530,4540]))
    write_new_json(report,dict(passed=True,inputs=cfg['inputs'],ports=rows,context=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))

if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(families.__file__),)))
