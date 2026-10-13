"""Complete an omitted bay from fixed accepted bed and original dry shoreline.

This solves a local harmonic depth extension inside the six existing wet cells.
No existing accepted depth, lake mask, level or original array is changed.
"""
import math
import numpy as np
from scipy.sparse import diags,kron,eye
from scipy.sparse.linalg import spsolve
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from inspect_carrand_context_lake_gap_v2 import legacy_bound
from carrand_lake_reconstruction_v1 import lake_depth
import inventory_carrand_v4 as inv


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    evidence=load_json(bound(cfg['inputs']['pocket_support']));bed=load_json(bound(cfg['inputs']['accepted_bed']))
    cells=np.asarray(evidence['pocket'],dtype=np.int64)
    assert np.array_equal(cells,np.c_[np.full(6,2090),np.arange(4328,4334)])
    with np.load(bound(evidence['payload']),allow_pickle=False) as f:
        codes=f['original_code'];b=evidence['native_bbox'];cy=cells[:,0]-b[0];cx=cells[:,1]-b[2]
        assert np.all(codes[cy,cx]==5) and np.all(codes[cy+1,cx]==1) and np.all(codes[cy-1,cx]==0)
        assert codes[cy[0],cx[0]-1]==0 and codes[cy[-1],cx[-1]+1]==0
    with np.load(legacy_bound(bed['payload']),allow_pickle=False) as f:
        keys=f['cell_y'].astype(np.int64)*bed['shape'][1]+f['cell_x'];order=np.argsort(keys);keys=keys[order];depth=f['depth_m'][order]
    world,frame=inv.geometry(load_json(legacy_bound(bed['inputs']['geometry'])))
    t=frame.transform;R=world.planet.radius_m/1000
    assert t[2]==t[4]==0
    n=32;ny=n+1;nx=6*n+1
    gy=np.linspace(2089.5,2090.5,ny);gx=np.linspace(4327.5,4333.5,nx)
    # The original normalized same-lake interpolation at this open boundary
    # equals row 2091: the omitted row 2090 contributed no accepted samples.
    south=lake_depth(bed,keys,depth,np.full(nx,2091.),gx)
    assert np.isfinite(south).all() and np.all(south>0)
    dy=R*abs(math.radians(t[5]))/n
    dx=R*abs(math.radians(t[1]))*math.cos(math.radians(t[3]+t[5]*2090))/n
    wx=1/dx**2;wy=1/dy**2;ih=ny-2;iw=nx-2
    tx=diags((-np.ones(iw-1)*wx,np.full(iw,2*wx),-np.ones(iw-1)*wx),(-1,0,1),format='csr')
    ty=diags((-np.ones(ih-1)*wy,np.full(ih,2*wy),-np.ones(ih-1)*wy),(-1,0,1),format='csr')
    matrix=kron(eye(ih,format='csr'),tx,format='csr')+kron(ty,eye(iw,format='csr'),format='csr')
    rhs=np.zeros((ih,iw));rhs[-1]=wy*south[1:-1]
    grid=np.zeros((ny,nx));grid[-1]=south;grid[1:-1,1:-1]=spsolve(matrix,rhs.ravel()).reshape(ih,iw)
    result=grid[n//2, n//2+np.arange(6)*n]
    residual=(2*wx+2*wy)*grid[1:-1,1:-1]-wx*(grid[1:-1,:-2]+grid[1:-1,2:])-wy*(grid[:-2,1:-1]+grid[2:,1:-1])
    assert np.min(result)>0 and np.max(grid)<=np.max(south)+1e-10
    area=np.full(6,R*R*(math.pi/180)**2*abs(t[1]*t[5])*np.sinc(t[5]/360)*math.cos(math.radians(t[3]+t[5]*2090)))
    volume=float(np.dot(area,result)/1000);combined_area=bed['area_km2']+float(area.sum())
    combined_mean=(bed['volume_km3']*1000+volume*1000)/combined_area
    payload=report.parent/'CARRAND_POCKET_BED_v1.npz'
    with payload.open('xb') as f:np.savez_compressed(f,native_y=gy,native_x=gx,depth_m=grid,south_boundary_depth_m=south,
        pocket_native_yx=cells,native_depth_m=result,native_area_km2=area,metric_km=np.array([dy,dx]))
    checks=dict(original_six_water_cells=True,adjoins_only_carrand=True,zero_at_true_dry_edges=bool(np.all(grid[0]==0) and np.all(grid[:-1,0]==0) and np.all(grid[:-1,-1]==0)),
        exact_accepted_open_edge=np.array_equal(grid[-1],south),all_native_depths_positive=bool(np.all(result>0)),
        maximum_principle=bool(np.min(grid)>=0 and grid.max()<=south.max()+1e-10),harmonic_residual=bool(np.max(np.abs(residual))<1e-8),
        existing_bed_bytes_unchanged=file_identity(legacy_bound(bed['payload']))['sha256']==bed['payload']['sha256'])
    doc=report.parent/'CARRAND_POCKET_BED_v1.json'
    write_new_json(doc,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),
        lake='carrand',feature_code=1,surface_m=bed['surface_m'],pocket_native_yx=cells.tolist(),native_depth_m=result.tolist(),
        footprint_native_y0_y1_x0_x1=[2089.5,2090.5,4327.5,4333.5],subdivisions_per_native_cell=n,
        boundary_rule='North, west and east dry edges have zero depth. South open edge retains the accepted same-lake bed. Corner wet/dry limits differ at the two inherited raster coast corners; no existing cell is changed.',
        method='Five-point metric-weighted harmonic depth extension; no new depth target, seed or whole-lake refit.',
        maximum_discrete_residual=float(np.max(np.abs(residual))),area_km2=float(area.sum()),native_quadrature_volume_km3=volume,
        original_accepted_mean_depth_m=bed['mean_depth_m'],extended_native_mean_depth_m=combined_mean,
        mean_change_m=combined_mean-bed['mean_depth_m'],subcell_volume_is_separate=True,
        accepted_bed_refitted=False,water_footprint_changed=False,new_geography_approval=False,hydrology_computed=False,
        scope='Explicit completion of six already assigned Carrand bay cells. Existing approved native depths and all other reader results remain authoritative.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=doc.relative_to(ROOT).as_posix(),**file_identity(doc))))
