"""Small source-level counterexamples for the district-transition audit.

Executes selected unchanged engine function bodies with NumPy, no JIT/import
claim. The bundled Python lacks numba/scipy; no dependency was installed.
"""
from pathlib import Path
import argparse
import json
import sys
from types import SimpleNamespace
import numpy as np

from audit_district_transitions_20260920_v1 import (
    ROOT, RF, SCRIPTS, BLOCK, source_definitions, dump, sha)


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--audit',required=True);a=ap.parse_args()
    out=Path(a.audit)/'execution_probes_v1';out.mkdir(exist_ok=False)
    env=dict(np=np, D8_DY=np.array([-1,-1,-1,0,0,1,1,1]),
             D8_DX=np.array([-1,0,1,-1,1,-1,0,1]))
    source_definitions(SCRIPTS/'cearoi_erosion_v3.py',
                       ['steepest_receivers','incise_implicit','diffuse_volume','derive_diff_substeps'],env)
    geom=dict(np=np,json=json,Path=Path,
              M=SimpleNamespace(WORLD_LAT_MAX=84.375,KM_PER_DEG=2*np.pi*10509.0/360))
    source_definitions(SCRIPTS/'cearoi_native_geom_v1.py',['NativeTransform'],geom)
    nt=geom['NativeTransform'].from_json(RF/'c1/refit_drymatched_20260918/sironia/candidate_transform.json')
    with np.load(Path(a.audit)/'sironia_audit_fields.npz') as f:
        d=f['district'];lat=f['latitude']
    J=nt.jacobian();ns,ew=nt.world_px_km(lat);dy,dx=nt.step_km(lat)
    lens=[np.hypot(ns*(J[0,0]*oy+J[0,1]*ox),ew*(J[1,0]*oy+J[1,1]*ox))
          for oy,ox in zip(env['D8_DY'],env['D8_DX'])]
    exact=np.stack(lens)
    approx=np.stack([np.hypot(dy,dx) if oy and ox else dy if oy else dx
                     for oy,ox in zip(env['D8_DY'],env['D8_DX'])])
    errors=np.where((d>0)[None],abs(approx/exact-1),-1)
    direction,by,bx=np.unravel_index(np.argmax(errors),errors.shape)
    Lshort=float(exact[direction,by,bx]);Lassume=float(approx[direction,by,bx]);Lc=float(dx[by,bx])
    drop=float(np.sqrt(Lshort*Lassume)/Lc)
    z=np.full((3,3),1001.);z[1,1]=1000.;z[1,2]=999.
    oy,ox=int(env['D8_DY'][direction]),int(env['D8_DX'][direction])
    z[1+oy,1+ox]=1000.-drop
    receiver,_=env['steepest_receivers'](z.ravel(),np.zeros((3,3),bool),
                                       np.full(3,dy[by,bx]),np.full(3,dx[by,bx]),
                                       np.full(3,np.hypot(dy[by,bx],dx[by,bx])),False)
    slopes=np.array([(1000-z[1+oy,1+ox])/exact[k,by,bx]
                     for k,(oy,ox) in enumerate(zip(env['D8_DY'],env['D8_DX']))])
    best=int(slopes.argmax());expected=(1+int(env['D8_DY'][best]))*3+1+int(env['D8_DX'][best])
    got=int(receiver[4]);assert got!=expected
    diagonal=dict(sheet='sironia',block_rc=[int(by),int(bx)],latitude=float(lat[by,bx]),
                  exact_diagonal_km=Lshort,engine_diagonal_km=Lassume,
                  length_error_percent=float(errors[direction,by,bx]*100),
                  test_surface=z.tolist(),expected_receiver_rc=list(divmod(expected,3)),
                  actual_receiver_rc=list(divmod(got,3)),reproduced=True,
                  explanation='Local physical metric from existing affine transform; opposing diagonals are unequal. '
                              'Probe grants the engine correct local cardinal lengths to isolate its hypot error.')
    # Same source incision routine: scalar control works; district-shaped K fails.
    order=np.array([2,1,0],np.int32);recv=np.array([1,2,-1],np.int32)
    zz=np.array([30.,20.,0.]);base=zz.copy()
    env['incise_implicit'](order,recv,zz,np.ones(3),np.ones(3)*1000,
                          np.zeros(3,bool),1e-4,.5,20000)
    assert np.all(zz<=base) and zz[0]>zz[1]>zz[2]
    try:
        env['incise_implicit'](order,recv,base.copy(),np.ones(3),np.ones(3)*1000,
                              np.zeros(3,bool),np.array([1e-4,2e-4,3e-4]),.5,20000)
        spatial=dict(reproduced=False)
    except (ValueError,TypeError) as e:
        spatial=dict(reproduced=True,error_type=type(e).__name__,message=str(e))
    assert spatial['reproduced']
    # A monotone flow link can invert during the later diffusion substep.
    zz=np.array([[1000.,1000.,1000.],[30.,29.9999,0.],[1000.,1000.,1000.]])
    prot=np.zeros(9,bool);prot[3]=True
    pre=zz.copy();nsub=env['derive_diff_substeps'](.008,1.,20000.,1.)
    env['diffuse_volume'](zz,prot,np.ones(3),np.ones(3),np.ones(3),.008,1.,20000.,nsub,False)
    assert zz[1,1]>zz[1,0] and zz[1,0]==pre[1,0]
    diffusion=dict(reproduced=True,before=pre.tolist(),after=zz.tolist(),
                   explanation='Illustrative protected upstream cell with high lateral banks; source diffusion '
                               'runs after donor-capped deposition. A deposition-only connectivity check is insufficient.')
    # Targeted current instance evidence, computed from already persisted audit arrays.
    rows=[]
    for slug in ['kethara','karas_guran','lp','arisca_ulthwain']:
        rep=json.loads((RF/f'districts_20260920_v6/{slug}_districts.json').read_text())
        with np.load(Path(a.audit)/f'{slug}_audit_fields.npz') as f:
            ii=f['instance'];lat=f['latitude'];area=f['area_km2_approx'];lake=f['lake_pixels']
            for rec in rep['instances']:
                if not (rec['note'] or rec['class_id'] in ['D04','D06','D07','D14']):continue
                n=int(rec['district_instance_id'].split('-E')[-1]);m=ii==n
                rows.append(dict(id=rec['district_instance_id'],class_id=rec['class_id'],note=rec['note'],
                                 latitude_range=[float(lat[m].min()),float(lat[m].max())],
                                 approximate_footprint_km2=float(area[m].sum()),
                                 lake_pixels=int(lake[m].sum())))
    res=dict(_meta='Algorithm-level source probes, NOT a rerun of the numba fixture suite or production terrain.',
             python=sys.version,numpy=np.__version__,engine_sha256=sha(SCRIPTS/'cearoi_erosion_v3.py'),
             diagonal=diagonal,spatial_K=spatial,diffusion=diffusion,notable_instances=rows)
    dump(out/'probe_results.json',res)
    (out/Path(__file__).name).write_bytes(Path(__file__).read_bytes())
    print(json.dumps({k:v for k,v in res.items() if k!='notable_instances'},indent=2))


if __name__=='__main__':main()
