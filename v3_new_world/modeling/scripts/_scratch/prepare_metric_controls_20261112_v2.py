"""Bind unchanged real controls and complete two-cell inflow stencils, no carving.

REUSE CHECK: unit1 support and verifier supply identity/coordinate conventions;
source v26 supplies bilinear interpolation, without extrapolation. The existing
carver adapter owns context and directed interface preparation.
"""
from pathlib import Path
import argparse
import hashlib
import json
import time
import numpy as np
from scipy import ndimage
import cearoi_s12_sheet_geom_v3 as G
from world_model.district_carver import prepare_metric_control_interface

R=Path(__file__).resolve().parents[4]; B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))


def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--out',type=Path,required=True); a=ap.parse_args()
    a.out.mkdir(exist_ok=False); start=time.perf_counter()
    regpath=B/'rur12/register_r1/out/REGISTRATION.json'; reg=read(regpath)
    verpath=B/'rur12/verify_r1/out/VERIFICATION.json'; ver=read(verpath)
    assert ver['verification_passed'] and ver['registration_sha256']==sha(regpath)
    support=R/reg['inputs']['support']['path']; assert sha(support)==reg['inputs']['support']['sha256']
    nativepath=B/'tributary_inventory_20261031_v3/native_support.npz'; sr=read(support.with_name('READBACK.json'))
    assert sha(nativepath)==sr['parent_native_payload_sha256']
    with np.load(support,allow_pickle=False) as d:
        z=d['baseline_m']; authored=d['authored_protected']|d['water']
    ay,ax=sr['frame']['anchor_yx']; assert float(z[ay,ax])==sr['retained_physical_anchor_height_m']
    authored[ay,ax]=True
    frame={k:sr['frame'][k] for k in ('H','W','lat_n','lon_w','dlat_deg','dlon_deg')}
    fine=G.sheet_geom('lp',frame=frame); coarse=G.sheet_geom('lp')
    halo=np.empty((z.shape[0]+4,z.shape[1]+4),np.float32); halo[2:-2,2:-2]=z
    border=np.ones(halo.shape,bool);border[2:-2,2:-2]=False
    hy,hx=np.nonzero(border); fy,fx=hy-2,hx-2
    lat,lon=fine.latlon(fy,fx); ny,nx=coarse.inverse(lat,lon)
    with np.load(nativepath,allow_pickle=False) as d:
        native={k:d[k] for k in d.files}
    oy,ox=native['origin_yx']; ny-=oy;nx-=ox
    iy,ix=np.floor(ny).astype(int),np.floor(nx).astype(int)
    assert iy.min()>=0 and ix.min()>=0 and iy.max()+1<native['height'].shape[0] and ix.max()+1<native['height'].shape[1]
    for dy,dx in ((0,0),(0,1),(1,0),(1,1)):
        assert np.all(native['source_cls'][iy+dy,ix+dx]==12) and np.all(native['district'][iy+dy,ix+dx]==6)
        assert not native['held'][iy+dy,ix+dx].any() and not native['water'][iy+dy,ix+dx].any()
    values=ndimage.map_coordinates(native['height'].astype(float),[ny,nx],order=1,mode='constant',cval=np.nan).astype(np.float32)
    assert np.isfinite(values).all();halo[hy,hx]=values
    masks,report=prepare_metric_control_interface(z,halo,frame,authored,context_width_m=1000.,halo_radius=2)
    prior=B/'mri12/prepare_r2/out/PROFILE.json';old=read(prior)
    assert sha(prior)=='3599509901cfff4f86b95ebe63683b6b6b676a6eb65a1ff7023b4a393d7c3037'
    assert sha(prior.with_name('CONTROLS.npz'))==old['controls_sha256']
    with np.load(prior.with_name('CONTROLS.npz'),allow_pickle=False) as d:
        for key in ('authored_fixed','context_fixed','editable_proposal','outlets','outgoing_yxyx','outgoing_drop_m','outgoing_length_m'):
            assert np.array_equal(masks[key],d[key]),key
        previous=set(map(tuple,d['incoming_yxyx'].tolist()));current=set(map(tuple,masks['incoming_yxyx'].tolist()))
    report.update(prior_profile_sha256=sha(prior),outgoing_and_edit_masks_unchanged=True,
        incoming_edges_removed=[list(x) for x in sorted(previous-current)],
        incoming_edges_added=[list(x) for x in sorted(current-previous)])
    assert report['incoming_stencil_complete'] and report['boundary_receiver_dependencies_fixed'] and report['raw_interface_complete']
    # Local interface evidence only; the raw graph is not a required course.
    payload=a.out/'CONTROLS.npz'
    np.savez_compressed(payload,**masks,halo_yx=np.column_stack((fy,fx)).astype(np.int32),halo_height_m=values)
    assert sha(support)==reg['inputs']['support']['sha256']
    identities={name:dict(path=p.relative_to(R).as_posix(),sha256=sha(p)) for name,p in
        dict(support=support,native=nativepath,registration=regpath,verification=verpath).items()}
    code=[R/'ChatGPT/world_model/district_carver.py',R/'v3_new_world/modeling/scripts/l3_plains_stage_v138.py',
        R/'v3_new_world/modeling/scripts/l3_drainage_integrity_v17.py',R/'v3_new_world/modeling/scripts/cearoi_s12_sheet_geom_v3.py',
        R/'v3_new_world/modeling/scripts/cearoi_metric_v1.py',R/'v3_new_world/modeling/scripts/cearoi_route_v3.py',
        R/'v3_new_world/modeling/scripts/cearoi_erosion_v4.py',Path(__file__).resolve()]
    report.update(inputs=identities,controls_sha256=sha(payload),anchor_yx=[ay,ax],
        anchor_height_m=float(z[ay,ax]),halo_samples=len(values),halo_extrapolated=False,
        code={p.relative_to(R).as_posix():sha(p) for p in code},
        source_role='coarse control interpolation, not fine terrain',
        unavailable_author_fields=reg['missing_native_fields'],
        terrain_attempts=0,layouts=0,worker_seconds=time.perf_counter()-start)
    (a.out/'PROFILE.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:report[k] for k in ('cells','editable_cells','editable_area_km2','context_cells',
        'outgoing_edges','incoming_edges','raw_unaccounted_terminals','raw_cells_reaching_witnessed_ports','execution_ready','worker_seconds')}))


if __name__=='__main__':main()
